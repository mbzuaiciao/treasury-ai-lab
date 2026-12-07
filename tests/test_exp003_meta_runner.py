import copy
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

import exp003_meta_runner as meta


class MetaRunnerTests(unittest.TestCase):
    def local_repo(self, directory):
        root = Path(directory)
        subprocess.run(['git','init','-q',str(root)],check=True)
        meta.configure_local_ignore(root)
        return root

    def test_dotenv_ignore_and_environment_precedence_without_execution(self):
        with tempfile.TemporaryDirectory() as directory:
            root=self.local_repo(directory)
            path=root/'.env'
            path.write_text('export METIS_PROVIDER=meta\nMETIS_MODEL="muse-spark-1.3"\n'
                            'METIS_META_BASE_URL=https://api.meta.ai/v1/\n'
                            'METIS_META_API_KEY="synthetic-file-key#suffix" # comment\n'
                            'GHCR_READ_TOKEN=synthetic-unrelated-token\n')
            meta.assert_env_ignored(path,root)
            self.assertEqual(meta.load_credentials(path,{},root),'synthetic-file-key#suffix')
            environment={'METIS_META_API_KEY':'synthetic-environment-key'}
            self.assertEqual(meta.load_credentials(path,environment,root),'synthetic-environment-key')
            self.assertEqual(environment,{'METIS_META_API_KEY':'synthetic-environment-key'})
            self.assertEqual(meta.git(root,'check-ignore','--quiet','.env.local').returncode,0)
            self.assertNotEqual(meta.git(root,'check-ignore','--quiet','.env.example').returncode,0)
            path.write_text('METIS_META_API_KEY="$(touch never-created)"\n')
            self.assertEqual(meta.load_credentials(path,{},root),'$(touch never-created)')
            self.assertFalse((root/'never-created').exists())

    def test_unsafe_dotenv_and_endpoint_rejected_without_values(self):
        with tempfile.TemporaryDirectory() as directory:
            root=self.local_repo(directory)
            path=root/'.env'
            for text in ('METIS_META_API_KEY="synthetic-secret\n',
                         'METIS_META_API_KEY=first\nMETIS_META_API_KEY=second\n',
                         'METIS_META_API_KEY=test-key\nMETIS_META_BASE_URL=https://invalid.example\n',
                         'METIS_META_API_KEY=test-key\nMETIS_MODEL=unapproved-model\n'):
                path.write_text(text)
                with self.assertRaises(ValueError) as error:
                    meta.load_credentials(path,{},root)
                self.assertNotIn('synthetic-secret',str(error.exception))
                self.assertNotIn('https://invalid.example',str(error.exception))
            path.write_text('METIS_META_API_KEY=test-key\n')
            subprocess.run(['git','-C',str(root),'add','-f','.env'],check=True)
            with self.assertRaisesRegex(ValueError,'tracked'):
                meta.load_credentials(path,{},root)
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            subprocess.run(['git','init','-q',str(root)],check=True)
            with self.assertRaisesRegex(ValueError,'not ignored'):
                meta.load_credentials(root/'.env',{},root)

    def test_exact_24_requests_preserve_original_packet_bytes_and_order(self):
        manifest=meta.checked_manifest()
        _,_,old_plan=meta.archived.prepare()
        _,_,plan=meta.prepare()
        self.assertEqual(len(plan),24)
        for before,after in zip(old_plan,plan):
            for field in ('index','fixture_id','arm'):
                self.assertEqual(before[field],after[field])
            self.assertEqual(before['request']['input'],after['request']['input'])
            self.assertEqual({k:v for k,v in after['request'].items() if k!='input'},meta.SETTINGS)
            self.assertEqual(len(after['request']['input']),1)
            self.assertEqual(after['request']['model'],'muse-spark-1.3')
            self.assertNotIn('verbosity',after['request']['text'])
            self.assertNotIn('seed',after['request'])
            self.assertEqual(after['request_sha256'],meta.digest(meta.encoded(after['request'])))
        self.assertIn('no dated immutable snapshot',manifest['snapshot_limitation'])

    def test_mock_run_no_credentials_no_network_and_preserve_failures(self):
        with tempfile.TemporaryDirectory() as directory:
            mock=meta.MockTransport()
            output=Path(directory)/'mock'
            with patch.object(meta,'load_credentials',side_effect=AssertionError('dotenv forbidden')), \
                    patch('urllib.request.OpenerDirector.open',side_effect=AssertionError('network forbidden')):
                result=meta.run(output,mock,mock_only=True)
            self.assertEqual(mock.calls,24)
            self.assertEqual(result['attempts'],24)
            self.assertEqual(result['frozen_pilot_outcome']['outcome'],'negative_or_inconclusive')
            for arm in ('unaided','grounded'):
                self.assertEqual(list(result['scores'][arm]['summary']),
                    ['diagnostic_development','diagnostic_held_out','multi_step_held_out'])
            first=sorted(p for p in output.iterdir() if p.is_dir())[0]
            self.assertIn('synthetic malformed',(first/'response-1.txt').read_text())
            with self.assertRaises(FileExistsError):
                meta.run(output,mock,mock_only=True)
            self.assertEqual(mock.calls,24)

    def test_transport_sanitizes_echoed_credentials_before_any_archive(self):
        secret='synthetic-private-key-with+punctuation'
        payload=json.dumps({'model':meta.MODEL,'status':'completed','output':[],
                            'echo':secret,'header':'Bearer '+secret})
        with patch.object(meta,'load_credentials',return_value=secret):
            transport=meta.MetaTransport({'provider':'Meta Model API'})
        error=urllib.error.HTTPError(meta.ENDPOINT,401,'synthetic',{'x-request-id':secret},io.BytesIO(payload.encode()))
        with patch.object(transport._opener,'open',side_effect=error) as opening:
            reply=transport({'model':meta.MODEL})
        self.assertNotIn(secret,json.dumps(reply))
        self.assertIn('[REDACTED]',reply['body'])
        self.assertEqual(opening.call_args.args[0].full_url,meta.ENDPOINT)
        self.assertNotIn('Authorization',reply)
        # The request header is never serialized by the runner; synthetic token only in this test.
        self.assertEqual(meta.redact(meta.urllib.parse.quote(secret,safe=''),secret),'[REDACTED]')

    def test_meta_approval_required_and_openai_authorization_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'approval.json'
            path.write_text(json.dumps(meta.experiment.v1.load_json(meta.archived.DIRECTORY/'approval-template.json')))
            with self.assertRaises(ValueError):
                meta.check_approval(path)
            record={'provider':'OpenAI','model_identifier':meta.MODEL,
                    'manifest_sha256':meta.digest((meta.DIRECTORY/'proposed-manifest.json').read_bytes()),
                    'model_configuration_approved':True,'paid_endpoint_approved':True,
                    'execution_approved':True,'snapshot_limitation_accepted':True,
                    'run_id':'synthetic-run','investigator_reference':'https://github.com/mbzuaiciao/treasury-ai-lab/issues/8'}
            path.write_text(json.dumps(record))
            with self.assertRaises(ValueError):
                meta.check_approval(path)
            record.update(provider='Meta Model API',run_id=None)
            path.write_text(json.dumps(record))
            with self.assertRaises(ValueError):
                meta.check_approval(path)
            with patch.object(meta.sys,'argv',['meta','--execute','--output',str(Path(directory)/'out')]), \
                    patch.object(meta,'MetaTransport') as transport, patch('sys.stderr',new_callable=io.StringIO):
                with self.assertRaises(SystemExit):
                    meta.main()
                transport.assert_not_called()
            with patch.object(meta,'load_credentials') as load:
                with self.assertRaises(ValueError):
                    meta.MetaTransport(None)
                load.assert_not_called()

    def test_retry_semantics_and_cost(self):
        mock=meta.MockTransport()
        requests=[]
        def transient(request):
            requests.append(copy.deepcopy(request))
            if len(requests)==1:
                raise meta.archived.NoCompletionTransportError()
            return mock(request)
        with tempfile.TemporaryDirectory() as directory:
            result=meta.run(Path(directory)/'retry',transient,mock_only=True,pause=lambda _:None)
            self.assertEqual(result['attempts'],25)
            self.assertEqual(mock.calls,24)
            self.assertEqual(requests[0],requests[1])
        with tempfile.TemporaryDirectory() as directory:
            calls=[]
            def timeout(request):
                calls.append(request)
                raise TimeoutError('synthetic-secret-never-logged')
            root=Path(directory)/'timeout'
            result=meta.run(root,timeout,mock_only=True)
            self.assertEqual(len(calls),1)
            self.assertEqual(result['status'],'aborted_preserve_failures')
            self.assertNotIn('synthetic-secret-never-logged',''.join(p.read_text() for p in root.rglob('*') if p.is_file()))
        self.assertEqual(meta.usage_cost({'input_tokens':1000,'output_tokens':1000}),'0.0055')
        self.assertIsNone(meta.usage_cost(None))

    def test_archive_repeatability_and_all_merged_artifacts_preserved(self):
        with tempfile.TemporaryDirectory() as directory:
            roots=[Path(directory)/name for name in ('one','two')]
            for root in roots:
                meta.run(root,meta.MockTransport(),mock_only=True,clock=lambda:'mock-clock',timer=lambda:0)
            def files(root):
                return {str(p.relative_to(root)):p.read_bytes() for p in root.rglob('*') if p.is_file()}
            self.assertEqual(files(roots[0]),files(roots[1]))
        old=meta.git(meta.ROOT,'ls-tree','-r','--name-only','274b6cb').stdout.decode().splitlines()
        for name in old:
            self.assertEqual((meta.ROOT/name).read_bytes(),meta.git(meta.ROOT,'show','274b6cb:'+name).stdout,name)

    def test_local_secret_ignore_status_no_content_access(self):
        for name in ('.env','.env.local','.env.production'):
            self.assertEqual(meta.git(meta.ROOT,'check-ignore','--quiet',name).returncode,0)
        self.assertNotEqual(meta.git(meta.ROOT,'check-ignore','--quiet','.env.example').returncode,0)
        names=meta.git(meta.ROOT,'ls-files').stdout.decode().splitlines()
        self.assertFalse([p for p in names if Path(p).name=='.env' or
                          (Path(p).name.startswith('.env.') and Path(p).name!='.env.example')])

    def test_recorded_meta_mock_archive_replays_frozen_scores(self):
        archive=json.loads((meta.DIRECTORY/'mock-dry-run-archive.json').read_text())
        self.assertFalse(archive['model_inference_executed'])
        self.assertFalse(archive['credentials_loaded'])
        files=archive['files']
        self.assertEqual(json.loads(files['manifest.json']),meta.checked_manifest())
        requests={name:text for name,text in files.items() if name.endswith('/request.json')}
        self.assertEqual(len(requests),24)
        for (_,text),item in zip(sorted(requests.items()),meta.checked_manifest()['plan']):
            self.assertEqual(meta.digest(text.encode()),item['request_sha256'])
        fixtures,candidates,_=meta.prepare()
        summary=json.loads(files['summary.json'])
        for arm in ('unaided','grounded'):
            self.assertEqual(meta.experiment.score(json.loads(files[arm+'-responses.json']),fixtures,candidates),summary['scores'][arm])
        self.assertEqual(summary['attempts'],24)
        self.assertEqual(summary['frozen_pilot_outcome']['outcome'],'negative_or_inconclusive')


if __name__=='__main__':
    unittest.main()
