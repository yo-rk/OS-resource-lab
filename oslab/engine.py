"""One validated workload feeds all modules and the common report exporter."""
from . import cpu, memory, disk, deadlock
from .validation import validate


def run(workload, selected='all'):
    validate(workload)
    if selected not in ('all', 'cpu', 'memory', 'disk', 'deadlock'):
        raise ValueError('Unknown module')
    if selected != 'all' and selected not in workload:
        raise ValueError(f'The workload has no {selected} section.')
    results = []
    for module in ('cpu', 'memory', 'disk', 'deadlock'):
        if module not in workload or selected not in ('all', module):
            continue
        data = workload[module]
        if module == 'cpu':
            results.extend(cpu.simulate(data['processes'], algorithm, data['quantum'])
                           for algorithm in ('FCFS', 'SJF', 'Round Robin'))
        elif module == 'memory':
            results.extend(memory.simulate(data['references'], data['frames'], algorithm)
                           for algorithm in ('FIFO', 'LRU'))
        elif module == 'disk':
            results.extend(disk.simulate(data['requests'], data['head'], data['cylinders'],
                                        data['direction'], algorithm)
                           for algorithm in ('FCFS', 'SSTF', 'SCAN'))
        else:
            results.append(deadlock.safety_check(data['available'], data['allocation'], data['maximum']))
    return results
