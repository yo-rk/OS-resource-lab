"""Demand paging with stable physical frame slots."""


def simulate(references, capacity, algorithm):
    if algorithm not in ('FIFO', 'LRU') or capacity < 1:
        raise ValueError('Use FIFO or LRU with a positive frame count')
    frames = [None] * capacity
    loaded_at = {}
    used_at = {}
    trace = []
    faults = 0
    for step, page in enumerate(references):
        hit = page in frames
        evicted = None
        if not hit:
            faults += 1
            if None in frames:
                slot = frames.index(None)
            else:
                timestamps = loaded_at if algorithm == 'FIFO' else used_at
                evicted = min(frames, key=lambda entry: timestamps[entry])
                slot = frames.index(evicted)
                del loaded_at[evicted]
                del used_at[evicted]
            frames[slot] = page
            loaded_at[page] = step
        used_at[page] = step
        trace.append({'step': step + 1, 'page': page, 'result': 'HIT' if hit else 'FAULT',
                      'evicted': evicted, 'frames': frames.copy()})
    hits = len(references) - faults
    return {'module': 'Memory', 'algorithm': algorithm,
            'metrics': {'faults': faults, 'hits': hits, 'hit_ratio': hits / len(references)},
            'trace': trace}
