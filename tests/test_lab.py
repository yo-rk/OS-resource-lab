"""GUI service correctness tests: known answers, invariants, validation and HTTP routes."""
import copy
import random
import unittest
from fastapi.testclient import TestClient
from backend.app import app
from oslab.lab import ALGORITHMS, simulate

CPU = {'quantum':2,'processes':[{'id':'A','arrival':0,'burst':7,'priority':3},{'id':'B','arrival':2,'burst':4,'priority':1},{'id':'C','arrival':4,'burst':1,'priority':2}]}
BANKER = {'available':[3,3,2],'allocation':[[0,1,0],[2,0,0],[3,0,2],[2,1,1],[0,0,2]],'maximum':[[7,5,3],[3,2,2],[9,0,2],[2,2,2],[4,3,3]]}
DISK = {'requests':[98,183,37,122,14,124,65,67],'head':53,'cylinders':200,'direction':'right'}
MEMORY = {'holes':[{'start':0,'size':100},{'start':200,'size':200}], 'operations':[{'type':'allocate','id':'A','size':60},{'type':'allocate','id':'B','size':40},{'type':'free','id':'A'},{'type':'free','id':'B'}]}

class ExtendedCPU(unittest.TestCase):
    def test_srtf_known_completion(self):
        result=simulate('cpu',CPU,'SRTF')
        self.assertEqual([p['completion'] for p in result['processes']],[12,7,5])
        self.assertEqual([p['response'] for p in result['processes']],[0,0,0])
        self.assertEqual([s['process'] for s in result['trace']],['A','B','C','B','A'])
    def test_priority_preemption(self):
        self.assertEqual([p['completion'] for p in simulate('cpu',CPU,'Priority')['processes']],[7,11,12])
        self.assertEqual([p['completion'] for p in simulate('cpu',CPU,'Preemptive Priority')['processes']],[12,6,7])
    def test_ready_queue_boundary(self):
        result=simulate('cpu',CPU,'Round Robin')
        self.assertEqual([s['process'] for s in result['trace'][:3]],['A','B','A'])
        self.assertEqual(result['trace'][2]['ready'],['C','B'])
    def test_idle_ties(self):
        d={'quantum':1,'processes':[{'id':'Z','arrival':3,'burst':1,'priority':1},{'id':'A','arrival':3,'burst':1,'priority':1}]}
        for alg in ALGORITHMS['cpu']:
            r=simulate('cpu',d,alg)
            self.assertEqual([s['process'] for s in r['trace']],['IDLE','Z','A'])
            self.assertEqual(r['metrics']['utilization_percent'],40)
    def test_random_all_algorithms_invariants(self):
        rng=random.Random(18)
        for _ in range(40):
            d={'quantum':rng.randrange(1,5),'processes':[{'id':str(i),'arrival':rng.randrange(10),'burst':rng.randrange(1,9),'priority':rng.randrange(4)} for i in range(5)]}
            for alg in ALGORITHMS['cpu']:
                result=simulate('cpu',d,alg)
                for p in result['processes']:
                    self.assertEqual(sum(s['end']-s['start'] for s in result['trace'] if s['process']==p['id']),p['burst'])
                    self.assertGreaterEqual(p['waiting'],0)
                    self.assertGreaterEqual(p['response'],0)
                for a,b in zip(result['trace'],result['trace'][1:]):self.assertEqual(a['end'],b['start'])

class Pages(unittest.TestCase):
    def test_optimal_known_answer(self):
        d={'frames':3,'references':[7,0,1,2,0,3,0,4,2,3,0,3,2]}
        self.assertEqual(simulate('pages',d,'Optimal')['metrics']['faults'],7)
    def test_one_frame_and_repetitions(self):
        for alg in ALGORITHMS['pages']:
            r=simulate('pages',{'frames':1,'references':[0,0,1,1]},alg)
            self.assertEqual(r['metrics']['faults'],2)
            self.assertEqual(r['metrics']['hits'],2)
            self.assertEqual(r['trace'][0]['frames'],[0])
    def test_optimal_is_lower_bound(self):
        rng=random.Random(2)
        for _ in range(40):
            d={'frames':rng.randrange(1,5),'references':[rng.randrange(6) for _ in range(20)]}
            values=[simulate('pages',d,a)['metrics']['faults'] for a in ALGORITHMS['pages']]
            self.assertLessEqual(values[-1],min(values[:-1]))
    def test_belady(self):
        refs=[1,2,3,4,1,2,5,1,2,3,4,5]
        self.assertEqual([simulate('pages',{'frames':f,'references':refs},'FIFO')['metrics']['faults'] for f in (3,4)],[9,10])

class Banker(unittest.TestCase):
    def test_granted_without_mutating_input(self):
        d=copy.deepcopy(BANKER);d['request']={'process':1,'resources':[1,0,2]};before=copy.deepcopy(d)
        r=simulate('banker',d,"Banker's Algorithm")
        self.assertTrue(r['decision'].startswith('Granted'))
        self.assertEqual(r['state']['available'],[2,3,0]);self.assertEqual(d,before)
    def test_unsafe_rollback(self):
        d=copy.deepcopy(BANKER);d['request']={'process':4,'resources':[3,3,0]}
        r=simulate('banker',d,"Banker's Algorithm")
        self.assertIn('unsafe',r['decision']);self.assertEqual(r['state'],BANKER)
    def test_exceeds_need_and_availability(self):
        for process,values,reason in [(1,[2,0,0],'need'),(0,[4,0,0],'available')]:
            d={**copy.deepcopy(BANKER),'request':{'process':process,'resources':values}}
            r=simulate('banker',d,"Banker's Algorithm")
            self.assertIn(reason,r['decision']);self.assertEqual(r['state'],BANKER)
    def test_unsafe_initial_has_inspectable_trace(self):
        d={'available':[0],'allocation':[[1],[1]],'maximum':[[2],[2]]}
        r=simulate('banker',d,"Banker's Algorithm")
        self.assertFalse(r['metrics']['safe']);self.assertEqual(r['trace'][0]['process'],'Blocked')

class Allocation(unittest.TestCase):
    def test_split_coalesce_and_conservation(self):
        for alg in ALGORITHMS['allocation']:
            r=simulate('allocation',MEMORY,alg)
            self.assertEqual(r['metrics']['total_free'],300)
            self.assertEqual(r['metrics']['largest_hole'],200)
            for s in r['trace']:self.assertEqual(sum(b['size'] for b in s['blocks']),300)
            self.assertEqual(len(r['trace'][-1]['blocks']),2)
    def test_policy_difference(self):
        d={'holes':[{'start':0,'size':200},{'start':300,'size':100},{'start':500,'size':300}],'operations':[{'type':'allocate','id':'A','size':80}]}
        for alg,expected in [('First Fit',0),('Best Fit',300),('Worst Fit',500)]:
            blocks=simulate('allocation',d,alg)['trace'][0]['blocks']
            self.assertEqual(next(b['start'] for b in blocks if b['id']=='A'),expected)
    def test_adjacent_initial_holes_merge(self):
        d={'holes':[{'start':0,'size':100},{'start':100,'size':100}],'operations':[{'type':'allocate','id':'A','size':150}]}
        self.assertTrue(simulate('allocation',d,'First Fit')['trace'][0]['success'])
    def test_external_fragmentation_failure(self):
        d={'holes':[{'start':0,'size':100},{'start':200,'size':100}],'operations':[{'type':'allocate','id':'A','size':150},{'type':'free','id':'missing'}]}
        r=simulate('allocation',d,'First Fit');self.assertEqual(r['metrics']['failed_operations'],2);self.assertEqual(r['metrics']['total_free'],200)
    def test_duplicate_allocation_failure(self):
        d=copy.deepcopy(MEMORY);d['operations']=[{'type':'allocate','id':'A','size':10}]*2
        r=simulate('allocation',d,'First Fit');self.assertEqual(r['metrics']['failed_operations'],1)

class Disks(unittest.TestCase):
    def test_known_totals(self):
        for alg,total in [('FCFS',640),('SSTF',236),('SCAN',331),('C-SCAN',382),('LOOK',299),('C-LOOK',322)]:
            self.assertEqual(simulate('disk',DISK,alg)['metrics']['total_movement'],total,alg)
    def test_all_direction_and_duplicate_conservation(self):
        for direction in ('left','right'):
            for alg in ALGORITHMS['disk']:
                d={'head':50,'cylinders':100,'direction':direction,'requests':[50,50,0,99,10,90]}
                r=simulate('disk',d,alg)
                self.assertEqual(sorted(s['to'] for s in r['trace'] if s['kind']=='request'),sorted(d['requests']))
                self.assertEqual(sum(s['movement'] for s in r['trace']),r['metrics']['total_movement'])
    def test_single_cylinder(self):
        for alg in ALGORITHMS['disk']:
            r=simulate('disk',{'head':0,'cylinders':1,'direction':'left','requests':[0,0]},alg)
            self.assertEqual(r['metrics']['total_movement'],0);self.assertEqual(len(r['trace']),2)
    def test_circular_left_path(self):
        d={'head':50,'cylinders':100,'direction':'left','requests':[10,90,80]}
        self.assertEqual([s['to'] for s in simulate('disk',d,'C-SCAN')['trace']],[10,0,99,90,80])
        self.assertEqual([s['to'] for s in simulate('disk',d,'C-LOOK')['trace']],[10,90,90,80])

class API(unittest.TestCase):
    def setUp(self):self.client=TestClient(app)
    def test_health_and_all_modules(self):
        self.assertEqual(self.client.get('/api/health').json()['status'],'ok')
        for module,data in [('cpu',CPU),('pages',{'frames':3,'references':[1,2,3]}),('banker',BANKER),('allocation',MEMORY),('disk',DISK)]:
            r=self.client.post('/api/simulate',json={'module':module,'algorithm':ALGORITHMS[module][0],'data':data})
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(len(r.json()['comparison']),len(ALGORITHMS[module]))
    def test_invalid_payloads(self):
        for module,alg,data in [('cpu','FCFS',{'quantum':0,'processes':CPU['processes']}),('pages','FIFO',{'frames':True,'references':[1]}),('pages','FIFO',{'frames':3,'references':[]}),('disk','SCAN',{**DISK,'head':200}),('banker',"Banker's Algorithm",{**BANKER,'maximum':[[1]]}),('allocation','First Fit',{'holes':[{'start':0,'size':100},{'start':50,'size':100}],'operations':MEMORY['operations']}),('cpu','FCFS',{'quantum':1,'processes':[CPU['processes'][0]]*2}),('pages','FIFO',{'frames':2,'references':[None]}),('unknown','unknown',{})]:
            r=self.client.post('/api/simulate',json={'module':module,'algorithm':alg,'data':data})
            self.assertEqual(r.status_code,422,r.text)
    def test_schema_and_malformed_json(self):
        self.assertEqual(self.client.post('/api/simulate',content='{bad',headers={'Content-Type':'application/json'}).status_code,422)
        self.assertEqual(self.client.post('/api/simulate',json={'module':'cpu'}).status_code,422)
    def test_immutable_snapshots(self):
        before=copy.deepcopy(MEMORY)
        result=simulate('allocation',MEMORY,'First Fit')
        result['trace'][-1]['blocks'][0]['size']=999
        self.assertEqual(result['trace'][0]['blocks'][0]['size'],60)
        self.assertEqual(MEMORY,before)

if __name__=='__main__':unittest.main()
