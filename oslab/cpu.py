"""Single-CPU FCFS, non-preemptive SJF and Round Robin."""
from collections import deque


def simulate(processes, algorithm, quantum=2):
    if algorithm not in ('FCFS', 'SJF', 'Round Robin'):
        raise ValueError('Unknown CPU algorithm')
    if quantum <= 0:
        raise ValueError('Quantum must be positive')
    pending = sorted(enumerate(processes), key=lambda item: (item[1]['arrival'], item[0]))
    remaining = {p['id']: p['burst'] for p in processes}
    first_start = {}
    completion = {}
    ready = deque()
    timeline = []
    clock = 0
    next_index = 0
    while next_index < len(pending) or ready:
        if not ready and clock < pending[next_index][1]['arrival']:
            arrival = pending[next_index][1]['arrival']
            timeline.append({'process': 'IDLE', 'start': clock, 'end': arrival, 'idle': True})
            clock = arrival
        while next_index < len(pending) and pending[next_index][1]['arrival'] <= clock:
            ready.append(pending[next_index])
            next_index += 1
        if algorithm == 'SJF':
            chosen = min(ready, key=lambda item: (item[1]['burst'], item[1]['arrival'], item[0]))
            ready.remove(chosen)
        else:
            chosen = ready.popleft()
        _, process = chosen
        pid = process['id']
        duration = remaining[pid]
        if algorithm == 'Round Robin':
            duration = min(duration, quantum)
        first_start.setdefault(pid, clock)
        timeline.append({'process': pid, 'start': clock, 'end': clock + duration, 'idle': False})
        clock += duration
        remaining[pid] -= duration
        # Arrivals at the slice boundary enter before the unfinished process is requeued.
        while next_index < len(pending) and pending[next_index][1]['arrival'] <= clock:
            ready.append(pending[next_index])
            next_index += 1
        if remaining[pid]:
            ready.append(chosen)
        else:
            completion[pid] = clock
    rows = []
    for process in processes:
        pid = process['id']
        turnaround = completion[pid] - process['arrival']
        rows.append({**process, 'completion': completion[pid], 'turnaround': turnaround,
                     'waiting': turnaround - process['burst'],
                     'response': first_start[pid] - process['arrival']})
    metrics = {f'average_{key}': sum(row[key] for row in rows) / len(rows)
               for key in ('waiting', 'turnaround', 'response')}
    metrics['utilization_percent'] = sum(p['burst'] for p in processes) / clock * 100
    metrics['throughput'] = len(processes) / clock
    return {'module': 'CPU', 'algorithm': algorithm, 'metrics': metrics,
            'processes': rows, 'trace': timeline}
