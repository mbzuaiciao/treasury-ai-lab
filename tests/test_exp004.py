import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import exp004 as e


class OutputBudgetTests(unittest.TestCase):
    def test_exact_request_delta_and_packet_order_identity(self):
        _,_,old=e.base.prepare()
        _,_,new=e.prepare()
        self.assertEqual(len(new),24)
        for before,after in zip(old,new):
            request=copy.deepcopy(after['request'])
            self.assertEqual(request['max_output_tokens'],4096)
            request['max_output_tokens']=2048
            self.assertEqual(request,before['request'])
            self.assertEqual(e.base.digest(e.base.encoded(request)),before['request_sha256'])
            self.assertEqual(after['request']['input'],before['request']['input'])
            self.assertEqual(after['request']['tools'],[])
            self.assertNotIn('tool_choice',after['request'])
            for key in ('index','fixture_id','arm'):
                self.assertEqual(after[key],before[key])
            self.assertEqual(after['request_sha256'],e.base.digest(e.base.encoded(after['request'])))

    def test_manifest_resources_and_source_provenance(self):
        manifest=e.checked_manifest()
        self.assertEqual(manifest['experiment'],'EXP-004')
        self.assertEqual(manifest['settings']['max_output_tokens'],4096)
        self.assertEqual(manifest['source_manifest']['sha256'],'7a0399d6594ee2ca9e70b59a1401ed1ef93744751ef0d75aeb59c7cc96ff2917')
        resources=manifest['resource_estimate']
        self.assertEqual(resources['maximum_output_tokens_including_reasoning'],98304)
        self.assertEqual(e.D(resources['approximate_usd_at_output_cap']),e.D('.44969825'))
        self.assertEqual(e.D(resources['conservative_usd_at_output_cap']),e.D('.5396545'))
        self.assertGreater(e.D(resources['conservative_usd_at_output_cap']),e.D('.50'))
        self.assertLess(e.D(resources['conservative_usd_at_output_cap']),e.PROPOSED_BUDGET)
        self.assertEqual(manifest['source_runner_sha256'],e.base.digest(Path(e.base.__file__).read_bytes()))
        with patch.object(e,'OUTPUT_TOKENS',8192):
            with self.assertRaises(ValueError):
                e.checked_manifest()

    def synthetic_scores(self, perfect=False):
        fixtures,candidates,_=e.prepare()
        responses={f['id']:f['reference'] for f in fixtures} if perfect else {}
        score=e.base.experiment.score(responses,fixtures,candidates)
        return {'unaided':copy.deepcopy(score),'grounded':copy.deepcopy(score)}

    def observations(self,truncations):
        _,_,plan=e.prepare()
        return [{'arm':p['arm'],'fixture_id':p['fixture_id'],'model':e.base.MODEL,
                 'http_status':200,'status':'incomplete' if i<truncations else 'completed',
                 'incomplete_details':{'reason':'max_output_tokens'} if i<truncations else None}
                for i,p in enumerate(plan)]

    def test_primary_improved_zero_unchanged_and_worse_are_distinct(self):
        scores=self.synthetic_scores()
        for n,label,zero in ((4,'reduced',False),(0,'reduced',True),(5,'unchanged',False),(6,'increased',False)):
            result=e.compare_followup(self.observations(n),scores,mock_only=False)
            self.assertTrue(result['primary']['evaluable'])
            self.assertEqual(result['primary']['outcome'],label)
            self.assertEqual(result['primary']['zero_truncations'],zero)
            self.assertEqual(result['primary']['change_vs_reference'],n-5)
            self.assertEqual(len(result['paired_transitions']),24)
            self.assertEqual(result['original_strict_pilot_outcome']['outcome'],'negative_or_inconclusive')

    def test_missing_aborted_or_mock_cannot_claim_primary_improvement(self):
        scores=self.synthetic_scores()
        for records,mock in ((self.observations(0)[:1],False),(self.observations(0),True)):
            result=e.compare_followup(records,scores,mock_only=mock)
            self.assertFalse(result['primary']['evaluable'])
            self.assertEqual(result['primary']['outcome'],'not_evaluable')
            self.assertIsNone(result['primary']['zero_truncations'])
            self.assertIsNone(result['primary']['change_vs_reference'])
            self.assertEqual(len(result['paired_transitions']),24)
        records=self.observations(0)
        records[0]['http_status']=400
        self.assertFalse(e.compare_followup(records,scores,mock_only=False)['primary']['evaluable'])
        with self.assertRaises(ValueError):
            e.compare_followup(records+[records[0]],scores,mock_only=False)

    def test_strict_criterion_and_ceiling_are_independent_of_primary(self):
        result=e.compare_followup(self.observations(0),self.synthetic_scores(perfect=True),mock_only=False)
        self.assertEqual(result['primary']['outcome'],'reduced')
        self.assertTrue(result['primary']['zero_truncations'])
        self.assertEqual(result['original_strict_pilot_outcome']['outcome'],'ceiling_inconclusive')
        self.assertFalse(result['original_strict_pilot_outcome']['passes_pilot_criterion'])

    def test_mock_is_24_fresh_requests_no_network_or_credentials(self):
        archive=e.base.experiment.v1.load_json(e.DIRECTORY/'mock-dry-run-archive.json')
        self.assertFalse(archive['model_inference_executed'])
        self.assertFalse(archive['credentials_loaded'])
        self.assertEqual(json.loads(archive['files']['manifest.json']),e.checked_manifest())
        _,_,plan=e.prepare()
        requests=sorted((name,text) for name,text in archive['files'].items() if name.endswith('/request.json'))
        self.assertEqual(len(requests),24)
        for (_,text),item in zip(requests,plan):
            self.assertEqual(e.base.digest(text.encode()),item['request_sha256'])
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)/'mock'
            transport=e.base.MockTransport()
            with patch.object(e.base,'load_credentials',side_effect=AssertionError('dotenv forbidden')), \
                    patch('urllib.request.OpenerDirector.open',side_effect=AssertionError('network forbidden')):
                result=e.run(root,transport,mock_only=True)
            self.assertEqual(transport.calls,24)
            self.assertEqual(result['attempts'],24)
            self.assertEqual(result['experiment'],'EXP-004')
            self.assertFalse(result['followup_comparison']['primary']['evaluable'])
            self.assertEqual(len(result['followup_comparison']['paired_transitions']),24)
            recorded=json.loads(archive['files']['summary.json'])
            self.assertEqual(result['scores'],recorded['scores'])
            fixtures,candidates,_=e.prepare()
            for arm in ('unaided','grounded'):
                parsed=json.loads((root/(arm+'-responses.json')).read_text())
                self.assertEqual(e.base.experiment.score(parsed,fixtures,candidates),result['scores'][arm])
            with self.assertRaises(FileExistsError):
                e.run(root,transport,mock_only=True)

    def test_exp003_approvals_rejected_and_no_live_mode_without_new_approval(self):
        for name in ('issue10-meta-20261207-01.json','issue14-meta-v2-20261207-01.json'):
            with self.assertRaises(ValueError):
                e.check_approval(e.ROOT/'experiments/003-policy-interpretation/execution-approvals'/name)
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(e.sys,'argv',['exp004','--execute','--output',str(Path(directory)/'denied')]), \
                    patch.object(e.base,'MetaTransport') as transport,patch('sys.stderr',new_callable=io.StringIO):
                with self.assertRaises(SystemExit):
                    e.main()
                transport.assert_not_called()
            approval=json.loads((e.DIRECTORY/'approval-template.json').read_text())
            approval.update(model_configuration_approved=True,paid_endpoint_approved=True,execution_approved=True,
                            snapshot_limitation_accepted=True,run_id='synthetic-only',
                            investigator_reference='https://github.com/mbzuaiciao/treasury-ai-lab/issues/16',budget_usd='0.50')
            path=Path(directory)/'synthetic-approval.json'
            path.write_text(json.dumps(approval))
            with self.assertRaises(ValueError):
                e.check_approval(path)

    def test_retries_only_before_possible_completion(self):
        mock=e.base.MockTransport()
        calls=[]
        def transient(request):
            calls.append(copy.deepcopy(request))
            if len(calls)==1:
                raise e.base.archived.NoCompletionTransportError()
            return mock(request)
        with tempfile.TemporaryDirectory() as directory:
            result=e.run(Path(directory)/'retry',transient,mock_only=True,pause=lambda _:None)
            self.assertEqual(result['attempts'],25)
            self.assertEqual(mock.calls,24)
            self.assertEqual(calls[0],calls[1])
        with tempfile.TemporaryDirectory() as directory:
            def unknown(request):
                raise TimeoutError('must-not-log-private-text')
            root=Path(directory)/'aborted'
            result=e.run(root,unknown,mock_only=True)
            self.assertEqual(result['attempts'],1)
            self.assertEqual(result['status'],'aborted_preserve_failures')
            self.assertFalse(result['followup_comparison']['primary']['evaluable'])
            self.assertNotIn('must-not-log-private-text',''.join(p.read_text() for p in root.rglob('*') if p.is_file()))

    def test_all_prior_files_and_baseline_integrity_preserved(self):
        original=e.base.git(e.ROOT,'ls-tree','-r','--name-only','8881d90').stdout.decode().splitlines()
        for name in original:
            self.assertEqual((e.ROOT/name).read_bytes(),e.base.git(e.ROOT,'show','8881d90:'+name).stdout,name)
        e.verify_reference()
        records=e.old_case_records()
        self.assertEqual(len(records),24)
        self.assertEqual(sum(row['status']=='incomplete' and
                            (row.get('incomplete_details') or {}).get('reason')=='max_output_tokens'
                            for row in records.values()),5)


if __name__=='__main__':
    unittest.main()
