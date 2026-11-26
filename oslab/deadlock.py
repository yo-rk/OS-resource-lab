"""Banker's safety check for a resource-allocation snapshot."""


def safety_check(available, allocation, maximum):
    need = [[m - a for m, a in zip(claimed, allocated)]
            for claimed, allocated in zip(maximum, allocation)]
    work = available.copy()
    unfinished = list(range(len(allocation)))
    sequence = []
    trace = []
    while unfinished:
        chosen = next((i for i in unfinished if all(n <= w for n, w in zip(need[i], work))), None)
        if chosen is None:
            break
        before = work.copy()
        work = [w + a for w, a in zip(work, allocation[chosen])]
        trace.append({'process': f'P{chosen}', 'need': need[chosen], 'work_before': before,
                      'released': allocation[chosen].copy(), 'work_after': work.copy()})
        sequence.append(f'P{chosen}')
        unfinished.remove(chosen)
    return {'module': 'Deadlock', 'algorithm': "Banker's safety check",
            'metrics': {'safe': not unfinished}, 'need': need, 'sequence': sequence,
            'unfinished': [f'P{i}' for i in unfinished], 'trace': trace}
