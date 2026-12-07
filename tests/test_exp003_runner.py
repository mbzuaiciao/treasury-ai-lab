import copy
import io
import json
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import urllib.error

import exp003_runner as runner


class RunnerTests(unittest.TestCase):
    def test_frozen_manifest_and_exact_plan_parity(self):
        manifest = runner.checked_manifest()
        _, _, plan = runner.prepare()
        self.assertEqual(len(plan), 24)
        self.assertEqual(manifest['plan'], [{k:p[k] for k in ('index','fixture_id','arm','request_sha256')} for p in plan])
        self.assertEqual(len({(p['fixture_id'],p['arm']) for p in plan}),24)
        for baseline, grounded in zip(plan[::2],plan[1::2]):
            self.assertEqual(baseline['fixture_id'],grounded['fixture_id'])
            for p in (baseline,grounded):
                request=p['request']
                self.assertEqual({k:v for k,v in request.items() if k!='input'},runner.SETTINGS)
                self.assertEqual(len(request['input']),1)
                self.assertEqual(request['input'][0]['role'],'user')
                packet=json.loads(request['input'][0]['content'][0]['text'])
                self.assertEqual(set(packet),{'experiment','version','synthetic','fixture_id','instructions','cards','provenance','quantitative_evidence'})
                for forbidden in ('reference','split','stratum','previous_response_id','conversation'):
                    self.assertNotIn(forbidden,request)
                    self.assertNotIn(forbidden,packet)
                self.assertLess(len(runner.encoded(request)),manifest['runner_limits']['max_request_utf8_bytes'])
        self.assertEqual(runner.proposed_manifest(),runner.proposed_manifest())

    def test_exactly_24_mock_only_calls_and_complete_failure_archive(self):
        class InspectingMock(runner.MockTransport):
            def __init__(self):
                super().__init__()
                self.seen=[]
            def __call__(self,request):
                self.seen.append(copy.deepcopy(request))
                return super().__call__(request)
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'dry-run'
            mock=InspectingMock()
            with patch('urllib.request.OpenerDirector.open',side_effect=AssertionError('network forbidden')):
                result=runner.run(output,mock,mock_only=True)
            self.assertEqual(mock.calls,24)
            self.assertEqual(result['attempts'],24)
            self.assertEqual(result['returned_http_responses'],24)
            self.assertEqual(result['mode'],'mock_dry_run_not_scientific_result')
            self.assertEqual(result['frozen_pilot_outcome']['outcome'],'negative_or_inconclusive')
            cases=sorted(p for p in output.iterdir() if p.is_dir())
            self.assertEqual(len(cases),24)
            for case in cases:
                self.assertTrue((case/'request.json').exists())
                request=json.loads((case/'request.json').read_text())
                self.assertEqual((case/'request.json').read_bytes(),runner.encoded(request))
                self.assertTrue((case/'response-1.txt').exists())
                self.assertTrue((case/'attempt-1-started.json').exists())
                self.assertTrue((case/'parsed.json').exists())
                attempt=json.loads((case/'attempt-1.json').read_text())
                self.assertIsNone(attempt['usage'])
                self.assertEqual(attempt['estimated_cost_usd'],'0')
                self.assertTrue(attempt['started_utc'])
                self.assertGreaterEqual(attempt['latency_seconds'],0)
            self.assertIsNone(json.loads((cases[0]/'parsed.json').read_text()))
            self.assertIn('synthetic malformed JSON',(cases[0]/'response-1.txt').read_text())
            self.assertIn('synthetic refusal',(cases[1]/'response-1.txt').read_text())
            self.assertEqual(list(result['scores']['grounded']['summary']),
                             ['diagnostic_development','diagnostic_held_out','multi_step_held_out'])
            with self.assertRaises(FileExistsError):
                runner.run(output,mock,mock_only=True)
            self.assertEqual(mock.calls,24)

    def test_retry_only_verified_no_completion(self):
        mock=runner.MockTransport()
        calls=[]
        def transient(request):
            calls.append(copy.deepcopy(request))
            if len(calls)==1:
                raise runner.NoCompletionTransportError()
            return mock(request)
        with tempfile.TemporaryDirectory() as directory:
            pauses=[]
            output=Path(directory)/'retry'
            result=runner.run(output,transient,mock_only=True,pause=pauses.append)
            self.assertEqual(result['attempts'],25)
            self.assertEqual(mock.calls,24)
            self.assertEqual(calls[0],calls[1])
            self.assertEqual(pauses,[1])
            first=sorted(p for p in output.iterdir() if p.is_dir())[0]
            self.assertTrue(json.loads((first/'attempt-1.json').read_text())['retry'])
        for failure in (TimeoutError,RuntimeError,runner.NoCompletionTransportError):
            with tempfile.TemporaryDirectory() as directory:
                count=[]
                def broken(request):
                    count.append(1)
                    raise failure('synthetic')
                result=runner.run(Path(directory)/'failure',broken,mock_only=True,pause=lambda _:None)
                self.assertEqual(len(count),2 if failure==runner.NoCompletionTransportError else 1)
                self.assertEqual(result['status'],'aborted_preserve_failures')

    def test_refusal_incomplete_invalid_json_never_retry(self):
        mock=runner.MockTransport()
        _,_,plan=runner.prepare()
        for _ in range(3):
            parsed,usage,error,abort=runner.parse_reply(mock(plan[0]['request']))
            self.assertIsNone(parsed)
            self.assertIsNone(usage)
            self.assertTrue(error)
            self.assertFalse(abort)
        raw={'model':runner.MODEL,'status':'completed','output':[{'type':'message','content':[
            {'type':'output_text','text':'{"decision":null,"decision":null}'}]}]}
        self.assertIsNone(runner.parse_reply({'http_status':200,'body':json.dumps(raw)})[0])
        raw['model']='unapproved-alias'
        self.assertTrue(runner.parse_reply({'http_status':200,'body':json.dumps(raw)})[-1])

    def test_http_error_and_model_mismatch_abort_archive_without_retry(self):
        for reply in ({'http_status':429,'body':'{"error":"synthetic rate limit"}'},
                      {'http_status':200,'body':'{"model":"wrong-snapshot"}'}):
            with tempfile.TemporaryDirectory() as directory:
                calls=[]
                def transport(request):
                    calls.append(request)
                    return reply
                output=Path(directory)/'abort'
                result=runner.run(output,transport,mock_only=True)
                self.assertEqual(len(calls),1)
                self.assertEqual(result['status'],'aborted_preserve_failures')
                self.assertEqual(next(output.glob('*/response-1.txt')).read_text(),reply['body'])

    def test_live_is_denied_without_approval_and_dry_cli_is_deterministic(self):
        with tempfile.TemporaryDirectory() as directory:
            output=Path(directory)/'denied'
            with patch.object(sys,'argv',['runner','--execute','--output',str(output)]), \
                    patch.object(runner,'OpenAITransport') as transport, \
                    patch('sys.stderr',new_callable=io.StringIO):
                with self.assertRaises(SystemExit):
                    runner.main()
                transport.assert_not_called()
            self.assertFalse(output.exists())
            path=Path(directory)/'approval.json'
            path.write_text('{}')
            with self.assertRaises(ValueError):
                runner.check_approval(path)
            with self.assertRaises(ValueError):
                runner.OpenAITransport(None)
        # Identical clocks produce byte-identical archives; no timestamps are fabricated in real dry runs.
        with tempfile.TemporaryDirectory() as directory:
            roots=[Path(directory)/name for name in ('one','two')]
            for root in roots:
                runner.run(root,runner.MockTransport(),mock_only=True,
                           clock=lambda:'synthetic-clock',timer=lambda:0)
            one={str(p.relative_to(roots[0])):p.read_bytes() for p in roots[0].rglob('*') if p.is_file()}
            two={str(p.relative_to(roots[1])):p.read_bytes() for p in roots[1].rglob('*') if p.is_file()}
            self.assertEqual(one,two)

    def test_manifest_tamper_is_rejected_before_transport(self):
        with patch.object(runner,'load_json',return_value={}):
            with self.assertRaises(ValueError):
                runner.checked_manifest()

    def test_recorded_mock_archive_replays_through_frozen_verifier(self):
        archive=json.loads((runner.DIRECTORY/'mock-dry-run-archive.json').read_text())
        self.assertIs(archive['model_inference_executed'],False)
        files=archive['files']
        self.assertEqual(json.loads(files['manifest.json']),runner.checked_manifest())
        self.assertTrue(json.loads(files['runtime.json'])['mock_only'])
        requests={name:text for name,text in files.items() if name.endswith('/request.json')}
        self.assertEqual(len(requests),24)
        plan=runner.checked_manifest()['plan']
        for (name,text),item in zip(sorted(requests.items()),plan):
            self.assertEqual(runner.digest(text.encode()),item['request_sha256'])
        fixtures,candidates,_=runner.prepare()
        summary=json.loads(files['summary.json'])
        for arm in ('unaided','grounded'):
            parsed=json.loads(files[arm+'-responses.json'])
            self.assertEqual(runner.experiment.score(parsed,fixtures,candidates),summary['scores'][arm])
        self.assertEqual(summary['attempts'],24)
        self.assertEqual(summary['frozen_pilot_outcome']['outcome'],'negative_or_inconclusive')

    def test_no_network_transport_unit_checks_and_usage_cost(self):
        with patch.dict('os.environ',{'OPENAI_API_KEY':'synthetic-test-token'}):
            transport=runner.OpenAITransport({'synthetic_unit_test_only':True})
            with patch.object(transport.opener,'open',side_effect=urllib.error.URLError(socket.gaierror())):
                with self.assertRaises(runner.NoCompletionTransportError):
                    transport({})
            with patch.object(transport.opener,'open',side_effect=urllib.error.URLError(TimeoutError())):
                with self.assertRaises(RuntimeError):
                    transport({})
        self.assertEqual(runner.usage_cost({'input_tokens':1000,'output_tokens':1000}),'0.00525')
        self.assertIsNone(runner.usage_cost(None))

    def test_all_merged_research_artifacts_preserved(self):
        root=runner.experiment.v1.ROOT
        files=subprocess.check_output(['git','ls-tree','-r','--name-only','be65db8'],cwd=root,text=True).splitlines()
        for name in files:
            self.assertEqual((root/name).read_bytes(),subprocess.check_output(['git','show','be65db8:'+name],cwd=root),name)


if __name__=='__main__':
    unittest.main()
