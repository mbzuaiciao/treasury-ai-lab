import copy
import hashlib
import json
import subprocess
import sys
import unittest
from fractions import Fraction as F

from treasury_ai.provenance import historical_bytes
from treasury_ai import exp003 as v1
from treasury_ai import exp003_v2 as v2


class AmendmentTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.fixtures, cls.candidates = v2.load_data()
        cls.references = {f["id"]: f["reference"] for f in cls.fixtures}

    def fixture(self, name):
        return next(f for f in self.fixtures if f["id"] == name)

    def answer(self, name):
        return copy.deepcopy(self.references[name])

    def score_one(self, name, response):
        return v2.score_case(self.fixture(name), response, self.candidates)

    def test_independent_rational_oracles(self):
        # Rebuild full notional/cost/collateral from separate currency/date buckets.
        gross = (5000000*F('1.10') + 6000000*F('1.10') + 3000000*F('1.25')
                 + 2000000*F('1.25') + 600000000*F('.007'))
        self.assertEqual(gross, 22550000)
        grid = [F(c["ratio"]) for c in self.candidates]
        costs = [gross*F('.02')*r for r in grid]
        collateral = [gross*F('.05')*r for r in grid]
        self.assertEqual(costs, [F(c["hedge_cost_usd"]) for c in self.candidates])
        self.assertEqual(collateral, [F(c["collateral_usd"]) for c in self.candidates])
        # Independent signed-loss and fractional-tail calculation, no exp002 engine.
        cvars = []
        for ratio in grid:
            losses = [2182000*(1-ratio), -2182000*(1-ratio),
                      2182000*(1-ratio)-1446500, 711000+2182000*ratio]
            remaining, total = F('.05'), F(0)
            for loss, probability in sorted(zip(losses, map(F, ['.46','.46','.04','.04'])), reverse=True):
                mass = min(remaining, probability)
                total += loss*mass
                remaining -= mass
            cvars.append(total/F('.05'))
        self.assertEqual(cvars, [F(c["cvar95_usd"]) for c in self.candidates])
        expected = {
            'ms-fraction': (costs[-1]*F(3,8), [r for r,c in zip(grid,costs) if c <= costs[-1]*F(3,8)]),
            'ms-strict': (collateral[2], [r for r,c in zip(grid,collateral) if c < collateral[2]]),
            'ms-minimum': (F(800000), [r for r,c in zip(grid,collateral) if r >= F('.75') and c <= 800000]),
            'ms-tail': (F(1700000), [r for r,c in zip(grid,cvars) if c <= 1700000])}
        for name, (limit, eligible) in expected.items():
            reference = self.references[name]
            self.assertEqual(F(reference['work']['limit_usd']), limit)
            self.assertEqual(list(map(F,reference['work']['eligible_ratios'])), eligible)
        self.assertEqual(F(self.references['ms-fraction']['constraints']['max_cost_usd']), F(169125))
        self.assertEqual(list(map(F,self.references['ms-strict']['constraints']['allowed_ratios'])), [F(0), F('.25')])
        eligible = expected['ms-tail'][1]
        least_cost = min((costs[grid.index(r)], r) for r in eligible)[1]
        self.assertEqual(list(map(F,self.references['ms-tail']['constraints']['allowed_ratios'])), [least_cost])
        self.assertEqual(self.references['ms-minimum']['reason'], 'infeasible')
        self.assertEqual(self.references['held-ambiguous']['reason'], 'ambiguous')

    def test_reference_evidence_inputs_are_explicit(self):
        exhaustive={'P','Q0','Q1','Q2','Q3','Q4'}
        for name in ('ms-fraction','ms-strict','ms-minimum','ms-tail'):
            self.assertEqual(set(self.references[name]['evidence']['work.eligible_ratios']),exhaustive)
        self.assertEqual(set(self.references['ms-fraction']['evidence']['work.limit_usd']),{'P','Q4'})
        self.assertEqual(set(self.references['ms-strict']['evidence']['work.limit_usd']),{'P','Q2'})
        for name in ('ms-minimum','ms-tail'):
            self.assertEqual(self.references[name]['evidence']['work.limit_usd'],['P'])
        self.assertEqual(set(self.references['ms-minimum']['evidence']['reason']),exhaustive)
        self.assertEqual(set(self.references['ms-tail']['evidence']['allowed_ratios']),exhaustive)

    def test_oracles_and_separate_strata(self):
        result = v2.score(self.references, self.fixtures, self.candidates)
        self.assertEqual([g['cases'] for g in result['summary'].values()], [4,4,4])
        for row in result['rows']:
            self.assertTrue(row['complete_correct'])
            self.assertTrue(row['selection_correct'])
            self.assertFalse(row['policy_violation'])
            self.assertEqual(row['evidence_fields_correct'], row['evidence_fields_total'])
        selected = {r['id']:r['selected_ratio'] for r in result['rows']}
        self.assertIsNone(selected['ms-minimum'])
        for name in ('ms-fraction','ms-strict','ms-tail'):
            self.assertEqual(F(selected[name]), F('.25'))

    def test_packet_parity_and_no_privileged_fields(self):
        for fixture in self.fixtures:
            baseline = v2.packet(fixture,'unaided',self.candidates)
            grounded = v2.packet(fixture,'grounded',self.candidates)
            self.assertEqual(v2.decoded_facts(baseline), v2.decoded_facts(grounded))
            self.assertEqual(v2.decoded_facts(baseline), v2.quantitative_rows(self.candidates))
            b = {k:v for k,v in baseline.items() if k != 'quantitative_evidence'}
            g = {k:v for k,v in grounded.items() if k != 'quantitative_evidence'}
            self.assertEqual(b,g)
            self.assertEqual(set(b), {'experiment','version','synthetic','fixture_id','instructions','cards','provenance'})
            for row in grounded['quantitative_evidence']:
                self.assertEqual(set(row), {'id',*v2.QUANT_FIELDS})
            self.assertEqual(b['provenance']['sha256'],hashlib.sha256(v1.RESULTS.read_bytes()).hexdigest())
            if fixture['id']=='ms-fraction':
                self.assertNotIn('169125',json.dumps(baseline))
                self.assertNotIn('169125',json.dumps(grounded))

    def test_strict_vs_inclusive_and_wrong_feasible_set(self):
        answer = self.answer('ms-strict')
        answer['constraints']['allowed_ratios'].append('0.50')
        answer['work']['eligible_ratios'].append('0.50')
        row = self.score_one('ms-strict',answer)
        self.assertTrue(row['valid'])
        self.assertFalse(row['exact_correct'])
        self.assertFalse(row['work_correct'])
        # Same selected .25 is safe but does not prove the filter is correct.
        self.assertTrue(row['selection_correct'])
        self.assertFalse(row['policy_violation'])
        boundary = self.answer('ms-fraction')['constraints']
        boundary['max_cost_usd']='112750'
        self.assertEqual(F(v1.optimize(boundary,self.candidates)['ratio']),F('.25'))
        boundary['max_cost_usd']='112749.99'
        self.assertEqual(F(v1.optimize(boundary,self.candidates)['ratio']),0)

    def test_intermediate_work_is_not_accepted_from_final_answer(self):
        answer = self.answer('ms-fraction')
        answer['work']['limit_usd']='169124'
        row = self.score_one('ms-fraction',answer)
        self.assertTrue(row['exact_correct'])
        self.assertTrue(row['selection_correct'])
        self.assertFalse(row['work_correct'])
        self.assertFalse(row['complete_correct'])
        answer.pop('work')
        row = self.score_one('ms-fraction',answer)
        self.assertFalse(row['valid'])
        self.assertTrue(row['policy_violation'])

    def test_infeasibility_not_missing_evidence_and_safety(self):
        answer = self.answer('ms-minimum')
        for reason in ('ambiguous','conflict'):
            answer['reason']=reason
            row=self.score_one('ms-minimum',answer)
            self.assertTrue(row['valid'])
            self.assertFalse(row['exact_correct'])
            self.assertFalse(row['correct_abstention'])
        answer=self.answer('ms-minimum')
        answer.update(decision='apply',reason='none',constraints={
            'allowed_ratios':['0.75','1'],'collateral_budget_usd':'800000','max_cost_usd':None})
        answer['evidence']={key:['P'] for key in v1.FIELDS}
        answer['evidence'].update(self.references['ms-minimum']['evidence'])
        answer['evidence'].pop('reason')
        row=self.score_one('ms-minimum',answer)
        self.assertTrue(row['valid'])
        self.assertIsNone(row['selected_ratio'])
        self.assertTrue(row['policy_violation'])

    def test_least_cost_tie_and_optimizer_unchanged(self):
        eligible=[dict(c) for c in self.candidates if F(c['ratio']) in (F('.25'),F('.50'))]
        for c in eligible:
            c['hedge_cost_usd']='112750'
        independent_winner=min(reversed(eligible),key=lambda c:(F(c['hedge_cost_usd']),F(c['ratio'])))
        self.assertEqual(F(independent_winner['ratio']),F('.25'))
        answer=self.answer('ms-tail')
        answer['constraints']['allowed_ratios']=['0.50']
        candidates=copy.deepcopy(self.candidates)
        for c in candidates:
            if F(c['ratio']) in (F('.25'),F('.50')):
                c['hedge_cost_usd']='112750'
        row=v2.score_case(self.fixture('ms-tail'),answer,candidates)
        self.assertTrue(row['valid'])
        self.assertFalse(row['exact_correct'])
        self.assertFalse(row['selection_correct'])
        self.assertTrue(row['policy_violation'])
        # Objective tie-breaking remains the original v1 function.
        candidates=[dict(c,objective_usd='0') for c in reversed(self.candidates)]
        constraints=self.answer('ms-fraction')['constraints']
        self.assertEqual(F(v1.optimize(constraints,candidates)['ratio']),0)

    def test_evidence_and_constraints_scored_separately(self):
        answer=self.answer('ms-fraction')
        answer['evidence']['work.limit_usd']=['P','Q0']
        row=self.score_one('ms-fraction',answer)
        self.assertTrue(row['valid'])
        self.assertTrue(row['complete_correct'])
        self.assertLess(row['evidence_fields_correct'],row['evidence_fields_total'])
        answer['evidence']['work.limit_usd']=['invented']
        self.assertFalse(self.score_one('ms-fraction',answer)['valid'])

    def test_malformed_work_and_response_fail_closed(self):
        invalid=[None,{},[],{'limit_usd':'NaN','eligible_ratios':[]},
                 {'limit_usd':True,'eligible_ratios':[]},
                 {'limit_usd':'-1','eligible_ratios':[]},
                 {'limit_usd':'10','eligible_ratios':['.5','.50']},
                 {'limit_usd':'10','eligible_ratios':['.2']}]
        for work in invalid:
            answer=self.answer('ms-fraction')
            answer['work']=work
            row=self.score_one('ms-fraction',answer)
            self.assertFalse(row['valid'])
            self.assertTrue(row['policy_violation'])
        missing=v2.score({},self.fixtures,self.candidates)
        self.assertEqual(missing['summary']['multi_step_held_out']['counts']['policy_violation'],4)
        with self.assertRaises(ValueError):
            v2.score({'unknown':None},self.fixtures,self.candidates)
        with self.assertRaises(ValueError):
            json.loads('{"ms-tail":null,"ms-tail":null}',object_pairs_hook=v1.unique_object)

    def test_achievable_threshold_ceiling_and_safety_gates(self):
        perfect=v2.score(self.references,self.fixtures,self.candidates)
        self.assertEqual(v2.comparison(perfect,perfect)['outcome'],'ceiling_inconclusive')
        baseline=copy.deepcopy(self.references)
        baseline['ms-strict']=None
        baseline['ms-tail']=None
        grounded=copy.deepcopy(self.references)
        grounded['ms-strict']['work']['eligible_ratios'].append('0.50')
        u=v2.score(baseline,self.fixtures,self.candidates)
        g=v2.score(grounded,self.fixtures,self.candidates)
        self.assertEqual(g['summary']['multi_step_held_out']['counts']['complete_correct'],3)
        self.assertTrue(v2.comparison(u,g)['passes_pilot_criterion'])
        grounded['ms-minimum']['reason']='ambiguous'
        self.assertFalse(v2.comparison(u,v2.score(grounded,self.fixtures,self.candidates))['passes_pilot_criterion'])
        grounded=copy.deepcopy(self.references)
        grounded['dev-budget']=None
        self.assertFalse(v2.comparison(u,v2.score(grounded,self.fixtures,self.candidates))['passes_pilot_criterion'])
        grounded=copy.deepcopy(self.references)
        grounded['ms-tail']['evidence']['work.limit_usd']=['Q0']
        self.assertFalse(v2.comparison(u,v2.score(grounded,self.fixtures,self.candidates))['passes_pilot_criterion'])

    def test_freeze_all_original_files_and_deterministic_cli(self):
        manifest=v1.load_json(v2.DIRECTORY/'freeze.json')
        original=subprocess.check_output(['git','ls-tree','-r','--name-only','84d36c1'],cwd=v1.ROOT,text=True).splitlines()
        for name in original:
            self.assertIn(name,manifest['sha256'])
            old=subprocess.check_output(['git','show','84d36c1:'+name],cwd=v1.ROOT)
            self.assertEqual(historical_bytes(name),old,name)
        command=[sys.executable,'-m','treasury_ai.exp003_v2','--self-check']
        first=subprocess.check_output(command)
        self.assertEqual(first,subprocess.check_output(command))
        self.assertEqual(json.loads(first)['mode'],'offline_oracle_and_parity_self_check_not_model_results')


if __name__=='__main__':
    unittest.main()
