"""Validated GUI simulation service. Legacy algorithms remain available to the CLI."""
from copy import deepcopy
from . import cpu, memory, deadlock, disk
from .validation import integer, array, object_fields

ALGORITHMS = {
    'cpu': ['FCFS', 'SJF', 'SRTF', 'Round Robin', 'Priority', 'Preemptive Priority'],
    'pages': ['FIFO', 'LRU', 'Optimal'],
    'banker': ["Banker's Algorithm"],
    'allocation': ['First Fit', 'Best Fit', 'Worst Fit'],
    'disk': ['FCFS', 'SSTF', 'SCAN', 'C-SCAN', 'LOOK', 'C-LOOK'],
}


def validate_data(module, data):
    """Shared boundary for direct algorithm callers, API requests, and imports."""
    if module == 'cpu':
        object_fields(data, ['processes', 'quantum'], [], 'CPU workload')
        integer(data['quantum'], 'Quantum', 1, 1000)
        seen = set()
        for p in array(data['processes'], 'Processes', 30):
            object_fields(p, ['id', 'arrival', 'burst', 'priority'], [], 'Process')
            pid = p['id']
            if not isinstance(pid, str) or not pid.strip() or len(pid) > 20 or not pid.isprintable() or pid == 'IDLE' or pid in seen:
                raise ValueError('Process IDs must be unique printable text (1–20 characters), excluding IDLE.')
            seen.add(pid)
            integer(p['arrival'], 'Arrival', 0, 1000)
            integer(p['burst'], 'Burst', 1, 500)
            integer(p['priority'], 'Priority', 0, 100)
        if sum(p['burst'] for p in data['processes']) > 2000:
            raise ValueError('Total CPU burst must not exceed 2000 ticks.')
    elif module == 'pages':
        object_fields(data, ['references', 'frames'], [], 'Page workload')
        integer(data['frames'], 'Frames', 1, 12)
        for p in array(data['references'], 'References', 100):
            integer(p, 'Page', 0, 999)
    elif module == 'disk':
        object_fields(data, ['requests', 'head', 'cylinders', 'direction'], [], 'Disk workload')
        integer(data['cylinders'], 'Cylinders', 1, 10000)
        integer(data['head'], 'Head', 0, data['cylinders'] - 1)
        if data['direction'] not in ('left', 'right'):
            raise ValueError('Direction must be left or right.')
        for r in array(data['requests'], 'Requests', 100):
            integer(r, 'Request', 0, data['cylinders'] - 1)
    elif module == 'banker':
        object_fields(data, ['available', 'allocation', 'maximum'], ['request'], 'Banker workload')
        available = array(data['available'], 'Available', 6)
        for v in available:
            integer(v, 'Available', 0, 1000)
        a = array(data['allocation'], 'Allocation', 12)
        m = array(data['maximum'], 'Maximum', 12)
        if len(a) != len(m):
            raise ValueError('Allocation and Maximum must have the same number of rows.')
        for ar, mr in zip(a, m):
            if not isinstance(ar, list) or not isinstance(mr, list) or len(ar) != len(available) or len(mr) != len(available):
                raise ValueError('Every matrix row must match the Available vector width.')
            for x, y in zip(ar, mr):
                integer(x, 'Allocation', 0, 1000)
                integer(y, 'Maximum', 0, 1000)
                if x > y:
                    raise ValueError('Allocation cannot exceed Maximum.')
        if 'request' in data:
            r = data['request']
            object_fields(r, ['process', 'resources'], [], 'Request')
            integer(r['process'], 'Request process', 0, len(a) - 1)
            if not isinstance(r['resources'], list) or len(r['resources']) != len(available):
                raise ValueError('Request must match the resource count.')
            for v in r['resources']:
                integer(v, 'Requested resources', 0, 1000)
    elif module == 'allocation':
        object_fields(data, ['holes', 'operations'], [], 'Allocation workload')
        holes = array(data['holes'], 'Holes', 20)
        end = 0
        for h in sorted(holes, key=lambda h: h.get('start', 0) if isinstance(h, dict) else 0):
            object_fields(h, ['start', 'size'], [], 'Hole')
            integer(h['start'], 'Hole address', 0, 100000)
            integer(h['size'], 'Hole size', 1, 100000)
            if h['start'] < end:
                raise ValueError('Memory holes must not overlap.')
            end = h['start'] + h['size']
        for op in array(data['operations'], 'Operations', 100):
            object_fields(op, ['type', 'id'], ['size'], 'Operation')
            if op['type'] not in ('allocate', 'free'):
                raise ValueError('Operation type must be allocate or free.')
            if not isinstance(op['id'], str) or not op['id'].strip() or len(op['id']) > 20:
                raise ValueError('Operation ID must be text of 1–20 characters.')
            if op['type'] == 'allocate':
                integer(op.get('size'), 'Allocation size', 1, 100000)
    else:
        raise ValueError('Unknown module.')
    return data


def cpu_run(data, algorithm):
    processes = data['processes']
    if algorithm in ('FCFS', 'SJF', 'Round Robin'):
        result = cpu.simulate(processes, algorithm, data['quantum'])
    else:
        remaining = [p['burst'] for p in processes]
        clock = 0
        trace = []
        first, completed = {}, {}
        while any(remaining):
            ready = [i for i, p in enumerate(processes) if p['arrival'] <= clock and remaining[i]]
            if not ready:
                end = min(p['arrival'] for i, p in enumerate(processes) if remaining[i])
                trace.append({'process': 'IDLE', 'start': clock, 'end': end, 'idle': True})
                clock = end
                continue
            i = min(ready, key=lambda i: (remaining[i] if algorithm == 'SRTF' else processes[i]['priority'], processes[i]['arrival'], i))
            p = processes[i]
            first.setdefault(i, clock)
            duration = remaining[i] if algorithm == 'Priority' else 1
            if trace and trace[-1]['process'] == p['id'] and trace[-1]['end'] == clock:
                trace[-1]['end'] += duration
            else:
                trace.append({'process': p['id'], 'start': clock, 'end': clock + duration, 'idle': False})
            clock += duration
            remaining[i] -= duration
            if not remaining[i]:
                completed[i] = clock
        rows = [{**p, 'completion': completed[i], 'turnaround': completed[i] - p['arrival'],
                 'waiting': completed[i] - p['arrival'] - p['burst'], 'response': first[i] - p['arrival']}
                for i, p in enumerate(processes)]
        result = {'algorithm': algorithm, 'processes': rows, 'trace': trace,
                  'metrics': {**{f'average_{k}': sum(p[k] for p in rows) / len(rows) for k in ('waiting', 'turnaround', 'response')},
                              'utilization_percent': sum(p['burst'] for p in processes) / clock * 100,
                              'throughput': len(processes) / clock}}
    # Reconstruct dispatch-time states, including true FIFO order for FCFS/RR.
    spent = {p['id']: 0 for p in processes}
    pending = sorted(enumerate(processes), key=lambda item: (item[1]['arrival'], item[0]))
    fifo, entered = [], set()
    for slot in result['trace']:
        start = slot['start']
        for _, p in pending:
            if p['arrival'] <= start and p['id'] not in entered:
                fifo.append(p['id']); entered.add(p['id'])
        ready = [i for i,p in enumerate(processes) if p['arrival'] <= start and spent[p['id']] < p['burst'] and p['id'] != slot['process']]
        if algorithm in ('FCFS', 'Round Robin'):
            order = [pid for pid in fifo if pid != slot['process'] and spent[pid] < next(p['burst'] for p in processes if p['id'] == pid)]
        else:
            order = [processes[i]['id'] for i in sorted(ready, key=lambda i: (processes[i]['burst'] - spent[processes[i]['id']] if algorithm == 'SRTF' else processes[i]['burst'] if algorithm == 'SJF' else processes[i]['priority'], processes[i]['arrival'], i))]
        slot['ready'] = order
        slot['states'] = [{'id':p['id'], 'state': 'running' if p['id'] == slot['process'] else 'complete' if spent[p['id']] == p['burst'] else 'not arrived' if p['arrival'] > start else 'ready', 'remaining': p['burst']-spent[p['id']]} for p in processes]
        slot['explanation'] = f"At t={start}, {'CPU is idle until the next arrival' if slot['idle'] else slot['process'] + ' runs under ' + algorithm}. Interval [{start}, {slot['end']})."
        if not slot['idle']:
            pid = slot['process']
            if pid in fifo: fifo.remove(pid)
            spent[pid] += slot['end'] - start
            for _, p in pending:
                if p['arrival'] <= slot['end'] and p['id'] not in entered:
                    fifo.append(p['id']); entered.add(p['id'])
            if spent[pid] < next(p['burst'] for p in processes if p['id'] == pid): fifo.append(pid)
    return result


def pages_run(data, algorithm):
    refs, capacity = data['references'], data['frames']
    if algorithm != 'Optimal':
        result = memory.simulate(refs, capacity, algorithm)
    else:
        frames, trace, faults = [None] * capacity, [], 0
        for i, page in enumerate(refs):
            hit, evicted = page in frames, None
            if not hit:
                faults += 1
                if None in frames:
                    slot = frames.index(None)
                else:
                    future = refs[i+1:]
                    slot = max(range(capacity), key=lambda j: future.index(frames[j]) if frames[j] in future else float('inf'))
                    evicted = frames[slot]
                frames[slot] = page
            trace.append({'step': i+1, 'page':page, 'result':'HIT' if hit else 'FAULT', 'evicted':evicted, 'frames':frames.copy()})
        result = {'algorithm':algorithm, 'metrics': {'faults':faults, 'hits':len(refs)-faults,'hit_ratio':(len(refs)-faults)/len(refs)}, 'trace':trace}
    result['metrics']['fault_ratio'] = result['metrics']['faults'] / len(refs)
    for s in result['trace']:
        s['explanation'] = f"Page {s['page']}: {s['result'].lower()}. " + (f"Evict page {s['evicted']}." if s['evicted'] is not None else 'No eviction required.')
    return result


def banker_run(data, algorithm):
    available, allocation, maximum = deepcopy((data['available'], data['allocation'], data['maximum']))
    decision = None
    if 'request' in data:
        req = data['request']; i = req['process']; values = req['resources']
        if any(v > m-a for v,m,a in zip(values, maximum[i], allocation[i])):
            decision = 'Rejected: request exceeds the process remaining need.'
        elif any(v > a for v,a in zip(values, available)):
            decision = 'Rejected: resources are not currently available.'
        else:
            tentative_a = deepcopy(allocation)
            tentative_a[i] = [a+v for a,v in zip(allocation[i],values)]
            tentative_v = [a-v for a,v in zip(available,values)]
            check = deadlock.safety_check(tentative_v, tentative_a, maximum)
            if check['metrics']['safe']:
                allocation, available = tentative_a, tentative_v
                decision = 'Granted: tentative allocation preserves a safe sequence.'
            else:
                decision = 'Rejected: tentative allocation is unsafe. Original state retained.'
    result = deadlock.safety_check(available, allocation, maximum)
    finished = []
    for s in result['trace']:
        finished.append(s['process'])
        s['finished'] = finished.copy()
        s['explanation'] = f"{s['process']} can finish because Need ≤ Work; release {s['released']} and update Work to {s['work_after']}."
    if not result['metrics']['safe']:
        work = result['trace'][-1]['work_after'] if result['trace'] else available
        result['trace'].append({'process':'Blocked', 'work_before':work, 'work_after':work, 'finished':finished.copy(), 'explanation':'No unfinished process has Need ≤ Work. This state is unsafe; this alone does not prove an actual deadlock.'})
    result.update({'decision':decision, 'state':{'available':available,'allocation':allocation,'maximum':maximum}, 'algorithm':algorithm})
    return result


def allocation_run(data, algorithm):
    blocks = [{'start':h['start'], 'size':h['size'], 'id':None} for h in sorted(data['holes'], key=lambda h:h['start'])]
    def coalesce():
        merged = []
        for b in blocks:
            if merged and b['id'] is None and merged[-1]['id'] is None and merged[-1]['start']+merged[-1]['size'] == b['start']:
                merged[-1]['size'] += b['size']
            else: merged.append(b.copy())
        blocks[:] = merged
    coalesce()
    trace, failures = [], 0
    for op in data['operations']:
        success = True
        if op['type'] == 'free':
            found = next((b for b in blocks if b['id'] == op['id']), None)
            if found is None:
                success = False; message = f"Cannot free {op['id']}: no active allocation."
            else:
                found['id'] = None; coalesce(); message = f"Freed {op['id']}; adjacent free holes coalesced."
        elif any(b['id'] == op['id'] for b in blocks):
            success = False; message = f"{op['id']} already has an active allocation."
        else:
            candidates = [i for i,b in enumerate(blocks) if b['id'] is None and b['size'] >= op['size']]
            if not candidates:
                success = False; message = f"Cannot allocate {op['id']}: no contiguous hole fits {op['size']} units."
            else:
                i = candidates[0] if algorithm == 'First Fit' else min(candidates, key=lambda i: (blocks[i]['size'] if algorithm == 'Best Fit' else -blocks[i]['size'], blocks[i]['start']))
                b = blocks[i]; size = op['size']
                replacement = [{'start':b['start'],'size':size,'id':op['id']}]
                if b['size'] > size: replacement.append({'start':b['start']+size,'size':b['size']-size,'id':None})
                blocks[i:i+1] = replacement
                message = f"Allocated {size} units to {op['id']} at address {b['start']} using {algorithm}."
        failures += not success
        free = [b['size'] for b in blocks if b['id'] is None]
        total, largest = sum(free), max(free, default=0)
        trace.append({'operation':deepcopy(op),'success':success,'blocks':deepcopy(blocks),'total_free':total,'largest_hole':largest,'external_fragmentation':1-largest/total if total else 0,'explanation':message})
    last = trace[-1]
    return {'algorithm':algorithm,'trace':trace,'metrics':{k:last[k] for k in ('total_free','largest_hole','external_fragmentation')} | {'failed_operations':failures}}


def disk_run(data, algorithm):
    if algorithm in ('FCFS','SSTF','SCAN'):
        result = disk.simulate(**data, algorithm=algorithm)
    else:
        head, requests, direction, cylinders = data['head'], data['requests'], data['direction'], data['cylinders']
        moves, position = [], head
        def visit(target, kind='request'):
            nonlocal position
            moves.append({'from':position,'to':target,'movement':abs(target-position),'kind':kind})
            position = target
        for r in requests:
            if r == head: visit(r)
        left = sorted((r for r in requests if r < head), reverse=True)
        right = sorted(r for r in requests if r > head)
        forward, backward = (right,left) if direction == 'right' else (left,right)
        for r in forward: visit(r)
        if backward:
            if algorithm == 'C-SCAN':
                boundary, opposite = (cylinders-1,0) if direction == 'right' else (0,cylinders-1)
                if position != boundary: visit(boundary,'boundary')
                visit(opposite,'wrap')
                backward = list(reversed(backward))
            elif algorithm == 'C-LOOK':
                backward = list(reversed(backward))
                visit(backward[0],'wrap')
            for r in backward: visit(r)
        total = sum(m['movement'] for m in moves)
        result = {'algorithm':algorithm,'trace':moves,'metrics':{'total_movement':total,'average_movement':total/len(requests)}}
    for s in result['trace']:
        s['explanation'] = f"{s['kind'].capitalize()}: move from cylinder {s['from']} to {s['to']} ({s['movement']} cylinders)."
    return result


RUNNERS = {'cpu':cpu_run,'pages':pages_run,'banker':banker_run,'allocation':allocation_run,'disk':disk_run}


def simulate(module, data, algorithm):
    validate_data(module, data)
    if algorithm not in ALGORITHMS[module]:
        raise ValueError('Unknown algorithm for this module.')
    return RUNNERS[module](deepcopy(data), algorithm)
