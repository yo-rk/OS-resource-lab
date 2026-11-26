"""Validate complete workloads before any simulation begins."""


class InputError(ValueError):
    """An input violates the simulator's documented model."""


def integer(value, label, minimum=0, maximum=1000000):
    if type(value) is not int or not minimum <= value <= maximum:
        raise InputError(f"{label} must be an integer from {minimum} to {maximum}.")
    return value


def array(value, label, maximum=200):
    if not isinstance(value, list) or not 1 <= len(value) <= maximum:
        raise InputError(f"{label} must be a nonempty list with at most {maximum} entries.")
    return value


def object_fields(value, required, optional, label):
    if not isinstance(value, dict):
        raise InputError(f"{label} must be a JSON object.")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise InputError(f"{label}: missing fields {sorted(missing)}, unknown fields {sorted(extra)}.")


def validate(workload):
    object_fields(workload, [], ['name', 'cpu', 'memory', 'disk', 'deadlock'], 'workload')
    if not any(key in workload for key in ('cpu', 'memory', 'disk', 'deadlock')):
        raise InputError('Include at least one of cpu, memory, disk or deadlock.')
    if 'name' in workload and (not isinstance(workload['name'], str) or len(workload['name']) > 120):
        raise InputError('name must be a string of at most 120 characters.')
    if 'cpu' in workload:
        cpu = workload['cpu']
        object_fields(cpu, ['processes', 'quantum'], [], 'cpu')
        integer(cpu['quantum'], 'quantum', 1)
        processes = array(cpu['processes'], 'processes', 50)
        ids = set()
        slices = 0
        for p in processes:
            object_fields(p, ['id', 'arrival', 'burst'], [], 'process')
            pid = p['id']
            if not isinstance(pid, str) or not pid.strip() or len(pid) > 32 or not pid.isprintable():
                raise InputError('Process id must be printable, nonempty text of at most 32 characters.')
            if pid in ids:
                raise InputError(f'Duplicate process id: {pid}')
            ids.add(pid)
            integer(p['arrival'], 'arrival')
            integer(p['burst'], 'burst', 1, 10000)
            slices += (p['burst'] + cpu['quantum'] - 1) // cpu['quantum']
        if slices > 2000:
            raise InputError('Round Robin would exceed 2000 time slices. Increase quantum or reduce bursts.')
    if 'memory' in workload:
        memory = workload['memory']
        object_fields(memory, ['references', 'frames'], [], 'memory')
        integer(memory['frames'], 'frames', 1, 20)
        for page in array(memory['references'], 'references'):
            integer(page, 'page number')
    if 'disk' in workload:
        disk = workload['disk']
        object_fields(disk, ['requests', 'head', 'cylinders', 'direction'], [], 'disk')
        integer(disk['cylinders'], 'cylinders', 1)
        integer(disk['head'], 'head', 0, disk['cylinders'] - 1)
        for request in array(disk['requests'], 'disk requests'):
            integer(request, 'request cylinder', 0, disk['cylinders'] - 1)
        if disk['direction'] not in ('left', 'right'):
            raise InputError('direction must be left or right.')
    if 'deadlock' in workload:
        deadlock = workload['deadlock']
        object_fields(deadlock, ['available', 'allocation', 'maximum'], [], 'deadlock')
        available = array(deadlock['available'], 'available', 10)
        for count in available:
            integer(count, 'available resource count')
        allocation = array(deadlock['allocation'], 'allocation', 30)
        maximum = array(deadlock['maximum'], 'maximum', 30)
        if len(allocation) != len(maximum):
            raise InputError('allocation and maximum must have the same number of processes.')
        for index, (allocated, claimed) in enumerate(zip(allocation, maximum)):
            if not isinstance(allocated, list) or not isinstance(claimed, list):
                raise InputError('Each allocation and maximum row must be a list.')
            if len(allocated) != len(available) or len(claimed) != len(available):
                raise InputError('Resource matrix width must match available.')
            for a, m in zip(allocated, claimed):
                integer(a, f'allocation row {index}')
                integer(m, f'maximum row {index}')
                if a > m:
                    raise InputError('Allocation cannot exceed the declared maximum.')
        totals = [available[j] + sum(row[j] for row in allocation) for j in range(len(available))]
        if any(row[j] > totals[j] for row in maximum for j in range(len(available))):
            raise InputError('A maximum claim exceeds the total resources in the system.')
    return workload
