import copy
import unittest
from serienplanung import analyze,plan,estimate,budget,calibrate,digest
from serien_demo import sample_model
from fehlertraining import simulate,adaptive_priorities

class PlanTests(unittest.TestCase):
    def setUp(self): self.m=sample_model()
    def test_valid(self):
        r=analyze(self.m); self.assertTrue(r['ok'],r)
        self.assertEqual(len([s for s in r['coverage'] if s['mandatory']]),4)
        self.assertEqual(r['forms']['Runden'],['Tabelle','Zahlenstrahl'])
        self.assertGreater(r['days'][0]['estimated_total_min'],r['days'][0]['estimated_active_min'])
    def test_plan(self):
        for d in self.m['days']: d.pop('blocks'); d.pop('reserve')
        p,r=plan(self.m); self.assertTrue(r['ok'],r); self.assertEqual(len(p['days']),2)
        self.assertEqual(plan(self.m)[0],p)
    def test_missing_source_and_daily(self):
        self.m['days'][0]['blocks']=[['T1']]
        r=analyze(self.m); self.assertFalse(r['ok']); self.assertTrue(any('SYN-A1' in x for x in r['errors']))
        self.assertTrue(any('missing daily' in x for x in r['errors']))
    def test_reserve_not_coverage(self):
        self.m['days'][0]['blocks']=[['T1']]; self.m['days'][0]['reserve']=['T2']
        r=analyze(self.m); self.assertFalse(r['ok']); self.assertTrue(next(x for x in r['coverage'] if x['id']=='SYN-A1')['reserve'])
    def test_exclusion(self):
        self.m['tasks'][0]['source_ids']=['SYN-X']
        with self.assertRaises(ValueError): analyze(self.m)
    def test_form_floor(self):
        self.m['tasks'][2]['form']='Tabelle'; self.assertFalse(analyze(self.m)['ok'])
    def test_same_semantics(self):
        t=copy.deepcopy(self.m['tasks'][0]); t['id']='T5'; t['semantic_key']='fake-new-key'; self.m['tasks'].append(t); self.m['days'][1]['reserve']=['T5']
        self.assertFalse(analyze(self.m)['ok'])
    def test_intentional_repeat(self):
        self.m['tasks'][0]['repeat_reason']='Gezielt nach Fehler wiederholen'; self.m['days'][1]['reserve']=['T1']; self.assertTrue(analyze(self.m)['ok'])
    def test_duplicate_day_even_explained(self):
        self.m['tasks'][0]['repeat_reason']='repeat'; self.m['days'][0]['reserve']=['T1']; self.assertFalse(analyze(self.m)['ok'])
    def test_dates(self):
        self.m['days'][1]['date']=self.m['exam_date'];
        with self.assertRaises(ValueError): analyze(self.m)
    def test_active_total(self):
        d=dict(time_basis='total',target_minutes=120,break_minutes=10,review_minutes=10)
        self.assertEqual(budget(d),(6000,600,600)); d['time_basis']='active'; self.assertEqual(budget(d),(7200,600,600))
    def test_overbudget(self):
        self.m['days'][0]['target_minutes']=2; self.assertFalse(analyze(self.m)['ok'])
    def test_calibration(self):
        s=[dict(active_seconds=i,estimated_seconds=100,comparable=True,completed=True) for i in [90,100,130]]
        s.append(dict(active_seconds=10000,estimated_seconds=100,comparable=False,completed=True))
        self.assertEqual(calibrate(s)['pace'],1)
        with self.assertRaises(ValueError): calibrate(s[:2])
    def test_simulation(self):
        self.m['mode']='simulation'; self.m['days']=[dict(date='2026-01-01',target_minutes=20,time_basis='active',blocks=[['T1','T2','T3','T4']])]
        self.assertTrue(analyze(self.m)['ok']); self.m['tasks'][0]['hint']=True; self.assertFalse(analyze(self.m)['ok'])

class ErrorTests(unittest.TestCase):
    def test_four_mechanisms(self):
        for k,a,b in [('add_missing_carry',287,546),('subtract_no_borrow',604,289),('multiply_missing_carry',237,4),('division_omit_zero',8048,4)]:
            v=simulate(k,a,b); self.assertNotEqual(v['wrong'],v['correct']); self.assertTrue(v['synthetic_steps'])
    def test_no_actual_error(self):
        with self.assertRaises(ValueError): simulate('add_missing_carry',111,222)
        with self.assertRaises(ValueError): simulate('subtract_no_borrow',555,111)
        with self.assertRaises(ValueError): simulate('division_omit_zero',48,4)
    def test_observation(self):
        os=[dict(observation_id='1',family='Addition',status='incorrect'),dict(observation_id='2',family='Addition',status='not_attempted'),dict(observation_id='3',family='Addition',status='unclear')]
        r=adaptive_priorities(os,['Addition']); self.assertEqual(r['observations']['Addition']['observed_attempts'],1); self.assertEqual(r['focus_weights']['Addition'],2)
        self.assertEqual(r['observations']['Addition']['confirmed_mechanisms'],{})
        os[0]['confirmed_mechanism']='add_missing_carry'
        with self.assertRaises(ValueError): adaptive_priorities(os,['Addition'])
        os[0].update(evidence_kind='visible_steps',evidence='Übertrag in der Zehnerspalte fehlt.')
        self.assertEqual(adaptive_priorities(os,['Addition'])['observations']['Addition']['confirmed_mechanisms']['add_missing_carry'],1)

if __name__=='__main__': unittest.main()
