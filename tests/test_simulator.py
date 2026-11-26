"""Known-answer, boundary, property and normal-entry-point tests."""
import copy
import itertools
import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from oslab import cpu, memory, disk, deadlock
from oslab.engine import run
from oslab.reporting import export, make_html
from oslab.validation import InputError, validate

BASE = Path(__file__).resolve().parents[1]
BASELINE = json.loads((BASE / 'samples' / 'baseline.json').read_text())


class CPUTests(unittest.TestCase):
    def test_fcfs_known_answer(self):
        result = cpu.simulate(BASELINE['cpu']['processes'], 'FCFS')
        self.assertEqual([p['waiting'] for p in result['processes']], [0, 5, 7])
        self.assertEqual(result['metrics']['average_waiting'], 4)

    def test_sjf_known_answer(self):
        result = cpu.simulate(BASELINE['cpu']['processes'], 'SJF')
        self.assertEqual([p['process'] for p in result['trace']], ['C', 'B', 'A'])
        self.assertEqual([p['waiting'] for p in result['processes']], [3, 1, 0])

    def test_round_robin_known_answer(self):
        result = cpu.simulate(BASELINE['cpu']['processes'], 'Round Robin', 2)
        self.assertEqual([p['process'] for p in result['trace']], ['A', 'B', 'C', 'A', 'A'])
        self.assertEqual([p['completion'] for p in result['processes']], [8, 4, 5])
        self.assertEqual([p['waiting'] for p in result['processes']], [3, 2, 4])
        self.assertEqual([p['response'] for p in result['processes']], [0, 2, 4])

    def test_boundary_arrival_before_requeue(self):
        processes = [{'id': 'A', 'arrival': 0, 'burst': 4}, {'id': 'B', 'arrival': 2, 'burst': 1}]
        result = cpu.simulate(processes, 'Round Robin', 2)
        self.assertEqual([p['process'] for p in result['trace']], ['A', 'B', 'A'])

    def test_idle_and_ties(self):
        processes = [{'id': 'Z', 'arrival': 3, 'burst': 1}, {'id': 'A', 'arrival': 3, 'burst': 1},
                     {'id': 'Q', 'arrival': 10, 'burst': 1}]
        for algorithm in ['FCFS', 'SJF', 'Round Robin']:
            result = cpu.simulate(processes, algorithm)
            self.assertEqual([row['process'] for row in result['trace']], ['IDLE', 'Z', 'A', 'IDLE', 'Q'])
            self.assertAlmostEqual(result['metrics']['utilization_percent'], 300 / 11)

    def test_sjf_does_not_preempt(self):
        processes = [{'id': 'A', 'arrival': 0, 'burst': 8}, {'id': 'B', 'arrival': 1, 'burst': 1}]
        result = cpu.simulate(processes, 'SJF')
        self.assertEqual(result['processes'][1]['waiting'], 7)

    def test_large_quantum_matches_fcfs(self):
        for name in ['baseline', 'arrivals']:
            processes = json.loads((BASE / 'samples' / f'{name}.json').read_text())['cpu']['processes']
            self.assertEqual(cpu.simulate(processes, 'FCFS')['processes'],
                             cpu.simulate(processes, 'Round Robin', 100)['processes'])

    def test_random_conservation_and_metrics(self):
        rng = random.Random(42)
        for _ in range(80):
            processes = [{'id': str(i), 'arrival': rng.randrange(12), 'burst': rng.randrange(1, 9)}
                         for i in range(rng.randrange(1, 7))]
            for algorithm in ['FCFS', 'SJF', 'Round Robin']:
                result = cpu.simulate(processes, algorithm, 3)
                trace = result['trace']
                self.assertEqual(trace[0]['start'], 0)
                for before, after in zip(trace, trace[1:]):
                    self.assertEqual(before['end'], after['start'])
                for process in result['processes']:
                    slots = [r for r in trace if not r['idle'] and r['process'] == process['id']]
                    self.assertEqual(sum(r['end'] - r['start'] for r in slots), process['burst'])
                    self.assertGreaterEqual(slots[0]['start'], process['arrival'])
                    self.assertEqual(process['completion'], slots[-1]['end'])
                    self.assertEqual(process['response'], slots[0]['start'] - process['arrival'])
                    self.assertGreaterEqual(process['waiting'], 0)
                    self.assertEqual(process['turnaround'], process['waiting'] + process['burst'])


class MemoryTests(unittest.TestCase):
    def test_standard_reference(self):
        references = BASELINE['memory']['references']
        self.assertEqual(memory.simulate(references, 3, 'FIFO')['metrics']['faults'], 10)
        self.assertEqual(memory.simulate(references, 3, 'LRU')['metrics']['faults'], 9)

    def test_hits_update_only_lru_order(self):
        references = [1, 2, 1, 3]
        fifo = memory.simulate(references, 2, 'FIFO')['trace'][-1]
        lru = memory.simulate(references, 2, 'LRU')['trace'][-1]
        self.assertEqual(fifo['evicted'], 1)
        self.assertEqual(lru['evicted'], 2)

    def test_belady_anomaly(self):
        references = [1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5]
        self.assertEqual(memory.simulate(references, 3, 'FIFO')['metrics']['faults'], 9)
        self.assertEqual(memory.simulate(references, 4, 'FIFO')['metrics']['faults'], 10)

    def test_one_frame_and_zero_page(self):
        for algorithm in ['FIFO', 'LRU']:
            result = memory.simulate([0, 0, 1, 1], 1, algorithm)
            self.assertEqual(result['metrics'], {'faults': 2, 'hits': 2, 'hit_ratio': 0.5})

    def test_enough_frames_and_independent_snapshots(self):
        result = memory.simulate([1, 2, 1], 5, 'LRU')
        self.assertEqual(result['metrics']['faults'], 2)
        self.assertEqual(result['trace'][0]['frames'], [1, None, None, None, None])

    def test_random_lru_matches_backward_history_oracle(self):
        rng = random.Random(5)
        for _ in range(100):
            references = [rng.randrange(6) for _ in range(20)]
            capacity = rng.randrange(1, 6)
            resident = set()
            faults = 0
            for i, page in enumerate(references):
                if page not in resident:
                    faults += 1
                    if len(resident) == capacity:
                        victim = max(resident, key=lambda p: references[:i][::-1].index(p))
                        resident.remove(victim)
                    resident.add(page)
            self.assertEqual(memory.simulate(references, capacity, 'LRU')['metrics']['faults'], faults)


class DiskTests(unittest.TestCase):
    def simulate(self, algorithm, **changes):
        data = {**BASELINE['disk'], **changes}
        return disk.simulate(**data, algorithm=algorithm)

    def test_known_totals(self):
        for algorithm, total in [('FCFS', 640), ('SSTF', 236), ('SCAN', 331)]:
            self.assertEqual(self.simulate(algorithm)['metrics']['total_movement'], total)

    def test_sstf_tie_uses_input_order(self):
        result = self.simulate('SSTF', requests=[60, 40], head=50)
        self.assertEqual(result['trace'][0]['to'], 60)

    def test_scan_left(self):
        result = self.simulate('SCAN', requests=[10, 90], head=50, cylinders=100, direction='left')
        self.assertEqual([r['to'] for r in result['trace']], [10, 0, 90])
        self.assertEqual(result['metrics']['total_movement'], 140)

    def test_scan_empty_initial_direction(self):
        result = self.simulate('SCAN', requests=[10], head=50, cylinders=100)
        self.assertEqual([r['to'] for r in result['trace']], [99, 10])

    def test_scan_stops_when_finished(self):
        result = self.simulate('SCAN', requests=[60, 90], head=50)
        self.assertEqual([r['to'] for r in result['trace']], [60, 90])

    def test_duplicates_and_single_cylinder(self):
        for algorithm in ['FCFS', 'SSTF', 'SCAN']:
            result = self.simulate(algorithm, requests=[0, 0], head=0, cylinders=1)
            self.assertEqual(result['metrics']['total_movement'], 0)
            self.assertEqual(len(result['trace']), 2)

    def test_random_request_conservation(self):
        rng = random.Random(8)
        for _ in range(50):
            requests = [rng.randrange(100) for _ in range(15)]
            for algorithm in ['FCFS', 'SSTF', 'SCAN']:
                result = self.simulate(algorithm, requests=requests, cylinders=100)
                served = [r['to'] for r in result['trace'] if r['kind'] == 'request']
                self.assertEqual(sorted(served), sorted(requests))
                for previous, current in zip(result['trace'], result['trace'][1:]):
                    self.assertEqual(previous['to'], current['from'])


class BankerTests(unittest.TestCase):
    def test_safe_snapshot(self):
        result = deadlock.safety_check(**BASELINE['deadlock'])
        self.assertTrue(result['metrics']['safe'])
        self.assertEqual(result['sequence'], ['P1', 'P3', 'P0', 'P2', 'P4'])
        self.assertEqual(result['trace'][-1]['work_after'], [10, 5, 7])

    def test_unsafe_snapshot(self):
        result = deadlock.safety_check([0, 0], [[1, 0], [0, 1]], [[1, 1], [1, 1]])
        self.assertFalse(result['metrics']['safe'])
        self.assertEqual(result['unfinished'], ['P0', 'P1'])

    def test_zero_need_releases_resources(self):
        result = deadlock.safety_check([0], [[1], [0]], [[1], [1]])
        self.assertEqual(result['sequence'], ['P0', 'P1'])

    def test_random_safety_matches_exhaustive_permutations(self):
        rng = random.Random(9)
        for _ in range(70):
            allocation = [[rng.randrange(3) for _ in range(2)] for _ in range(4)]
            available = [rng.randrange(3) for _ in range(2)]
            maximum = [[a + rng.randrange(4) for a in row] for row in allocation]
            safe = False
            for ordering in itertools.permutations(range(4)):
                work = available.copy()
                for i in ordering:
                    if any(maximum[i][j] - allocation[i][j] > work[j] for j in range(2)):
                        break
                    work = [work[j] + allocation[i][j] for j in range(2)]
                else:
                    safe = True
                    break
            self.assertEqual(deadlock.safety_check(available, allocation, maximum)['metrics']['safe'], safe)


class IntegrationTests(unittest.TestCase):
    def test_samples_and_no_input_mutation(self):
        for source in (BASE / 'samples').glob('*.json'):
            workload = json.loads(source.read_text())
            original = copy.deepcopy(workload)
            self.assertTrue(run(workload))
            self.assertEqual(workload, original)

    def test_invalid_values(self):
        cases = [None, {}, {'cpu': {}}, {'memory': {'frames': 0, 'references': [1]}},
                 {'memory': {'frames': True, 'references': [1]}},
                 {'memory': {'frames': 3, 'references': []}},
                 {'memory': {'frames': 3, 'references': [1.5]}},
                 {'memory': {'frames': 3, 'references': [-1]}},
                 {'cpu': {'processes': [], 'quantum': 1}},
                 {'cpu': {'processes': [{'id':'x','arrival':0,'burst':0}], 'quantum':1}},
                 {'deadlock': {'available':[1], 'allocation':[[2]], 'maximum':[[1]]}},
                 {'deadlock': {'available':[1], 'allocation':[[0]], 'maximum':[[2]]}},
                 {'deadlock': {'available':[1], 'allocation':[[0, 0]], 'maximum':[[1]]}}]
        for value in cases:
            with self.subTest(value=value), self.assertRaises(InputError):
                validate(value)

    def test_duplicate_ids_and_work_limit(self):
        workload = copy.deepcopy(BASELINE)
        workload['cpu']['processes'][1]['id'] = 'A'
        with self.assertRaises(InputError):
            validate(workload)
        workload = copy.deepcopy(BASELINE)
        workload['cpu']['quantum'] = 1
        workload['cpu']['processes'][0]['burst'] = 10000
        with self.assertRaises(InputError):
            validate(workload)

    def test_disk_out_of_range_and_unknown_field(self):
        for field, value in [('head', 200), ('requests', [-1]), ('direction', 'up'), ('cylinders', 0)]:
            workload = copy.deepcopy(BASELINE)
            workload['disk'][field] = value
            with self.assertRaises(InputError):
                validate(workload)
        with self.assertRaises(InputError):
            validate({'memory': {'frames': 1, 'references': [1], 'typo': 4}})

    def test_selected_module_and_missing_section(self):
        self.assertEqual(len(run(BASELINE, 'memory')), 2)
        with self.assertRaises(ValueError):
            run({'memory': BASELINE['memory']}, 'cpu')

    def test_exports_and_html_escaping(self):
        workload = copy.deepcopy(BASELINE)
        workload['name'] = '<script>alert(1)</script>'
        results = run(workload)
        html = make_html(workload, results)
        self.assertNotIn('<script>', html)
        self.assertIn('&lt;script&gt;', html)
        with tempfile.TemporaryDirectory() as temp:
            first = export(workload, results, temp)
            second = export(workload, results, temp)
            self.assertNotEqual(first, second)
            self.assertEqual(json.loads((first / 'results.json').read_text())['results'], results)
            self.assertTrue((first / 'COMPLETE').exists())
            self.assertTrue((first / 'traces.txt').stat().st_size > 0)

    def test_cli_success_and_invalid_json(self):
        with tempfile.TemporaryDirectory() as temp:
            command = [sys.executable, str(BASE / 'main.py'), '--output', temp, '--input']
            result = subprocess.run(command + [str(BASE / 'samples' / 'baseline.json')], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            bad = Path(temp) / 'bad.json'
            bad.write_text('{broken')
            result = subprocess.run(command + [str(bad)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 2)
            self.assertNotIn('Traceback', result.stderr)
            self.assertIn('Run failed', (Path(temp) / 'activity.log').read_text())

    def test_interactive_menu_recovers(self):
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run([sys.executable, str(BASE / 'main.py'), '--output', temp],
                                    input='x\n6\n/no/such/file.json\n1\n0\n', capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn('Enter a number', result.stdout)
            self.assertIn('Input error:', result.stdout)
            self.assertIn('Report:', result.stdout)


if __name__ == '__main__':
    unittest.main()
