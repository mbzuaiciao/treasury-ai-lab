import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import exp003_meta_runner as meta


class MetaConfigurationAmendmentTests(unittest.TestCase):
    def test_only_request_change_is_tool_choice_omission(self):
        prior=meta.experiment.v1.load_json(meta.PREVIOUS_DIRECTORY/'proposed-manifest.json')
        expected=copy.deepcopy(prior['settings'])
        self.assertEqual(expected.pop('tool_choice'),'none')
        self.assertEqual(meta.SETTINGS,expected)
        _,_,plan=meta.prepare()
        self.assertEqual(len(plan),24)
        for old,new in zip(prior['plan'],plan):
            for field in ('index','fixture_id','arm'):
                self.assertEqual(old[field],new[field])
            request=new['request']
            self.assertNotIn('tool_choice',request)
            self.assertEqual(request['tools'],[])
            reconstructed={**copy.deepcopy(request),'tool_choice':'none'}
            self.assertEqual(meta.digest(meta.encoded(reconstructed)),old['request_sha256'])
            self.assertNotEqual(new['request_sha256'],old['request_sha256'])
            self.assertEqual(meta.digest(meta.encoded(request)),new['request_sha256'])

    def test_documented_fields_and_constraints(self):
        # A task-specific audit of the reviewed schema subset, not a provider framework.
        _,_,plan=meta.prepare()
        expected={'model','input','reasoning','temperature','top_p','max_output_tokens','tools',
                  'text','store','stream','background','truncation','service_tier'}
        for item in plan:
            request=item['request']
            self.assertEqual(set(request),expected)
            self.assertEqual(request['model'],'muse-spark-1.3')
            self.assertEqual(request['reasoning'],{'effort':'low'})
            self.assertTrue(0 <= request['temperature'] <= 2)
            self.assertTrue(0 < request['top_p'] <= 1)
            self.assertIs(type(request['max_output_tokens']),int)
            self.assertGreaterEqual(request['max_output_tokens'],16)
            self.assertEqual(request['max_output_tokens'],2048)
            self.assertEqual(request['tools'],[])
            self.assertEqual(request['text'],{'format':{'type':'text'}})
            for field in ('store','stream','background'):
                self.assertIs(request[field],False)
            self.assertEqual(request['truncation'],'disabled')
            self.assertEqual(request['service_tier'],'default')
            self.assertEqual(len(request['input']),1)
            message=request['input'][0]
            self.assertEqual(message['role'],'user')
            self.assertEqual(len(message['content']),1)
            self.assertEqual(message['content'][0]['type'],'input_text')
            self.assertIsInstance(message['content'][0]['text'],str)

    def test_new_manifest_provenance_integrity_and_old_hash_rejection(self):
        manifest=meta.checked_manifest()
        self.assertEqual(manifest['provider_configuration_version'],2)
        self.assertEqual(manifest['protocol_version'],2)
        self.assertEqual(manifest['previous_manifest']['sha256'],meta.PREVIOUS_MANIFEST_SHA256)
        self.assertEqual(meta.digest((meta.PREVIOUS_DIRECTORY/'proposed-manifest.json').read_bytes()),meta.PREVIOUS_MANIFEST_SHA256)
        self.assertEqual(manifest['runner_sha256'],meta.digest(Path(meta.__file__).read_bytes()))
        with patch.dict(meta.SETTINGS,{'tool_choice':'none'}):
            with self.assertRaises(ValueError):
                meta.checked_manifest()

    def test_consumed_approval_cannot_invoke_transport_or_touch_claim(self):
        approval=Path('experiments/003-policy-interpretation/execution-approvals/issue10-meta-20261207-01.json')
        claim=approval.with_name(approval.name+'.used')
        before=claim.read_bytes()
        with self.assertRaises(ValueError):
            meta.check_approval(approval)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'must-not-exist'
            with patch.object(meta.sys,'argv',['meta','--execute','--approval',str(approval),'--output',str(output)]), \
                    patch.object(meta,'MetaTransport') as transport, \
                    patch.object(meta,'load_credentials') as credentials, patch('sys.stderr',new_callable=io.StringIO):
                with self.assertRaises(SystemExit):
                    meta.main()
                transport.assert_not_called()
                credentials.assert_not_called()
            self.assertFalse(output.exists())
        self.assertEqual(claim.read_bytes(),before)

    def test_original_archive_manifest_approvals_and_all_other_files_preserved(self):
        original=meta.git(meta.ROOT,'ls-tree','-r','--name-only','959c5f4').stdout.decode().splitlines()
        for name in original:
            if name=='exp003_meta_runner.py':
                continue  # sole intentional existing-file amendment
            self.assertEqual((meta.ROOT/name).read_bytes(),meta.git(meta.ROOT,'show','959c5f4:'+name).stdout,name)
        inventory=meta.experiment.v1.load_json(meta.ROOT/'experiments/003-policy-interpretation/runs/exp003-meta-issue10-20261207-01/integrity.json')
        for name,expected in inventory['files'].items():
            self.assertEqual(meta.digest((meta.ROOT/name).read_bytes()),expected,name)

    def test_new_mock_archive_is_offline_and_has_unchanged_scientific_scores(self):
        old=meta.experiment.v1.load_json(meta.PREVIOUS_DIRECTORY/'mock-dry-run-archive.json')
        new=meta.experiment.v1.load_json(meta.DIRECTORY/'mock-dry-run-archive.json')
        old_summary=json.loads(old['files']['summary.json'])
        new_summary=json.loads(new['files']['summary.json'])
        self.assertEqual(old_summary['scores'],new_summary['scores'])
        self.assertEqual(new_summary['attempts'],24)
        self.assertFalse(new['model_inference_executed'])
        with tempfile.TemporaryDirectory() as directory:
            with patch('urllib.request.OpenerDirector.open',side_effect=AssertionError('network forbidden')), \
                    patch.object(meta,'load_credentials',side_effect=AssertionError('dotenv forbidden')):
                result=meta.run(Path(directory)/'mock',meta.MockTransport(),mock_only=True)
        self.assertEqual(result['attempts'],24)
        self.assertEqual(result['scores'],new_summary['scores'])


if __name__=='__main__':
    unittest.main()
