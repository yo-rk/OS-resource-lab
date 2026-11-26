"""HDD cylinder scheduling. SCAN touches the boundary only to reverse."""


def simulate(requests, head, cylinders, direction, algorithm):
    if algorithm not in ('FCFS', 'SSTF', 'SCAN'):
        raise ValueError('Unknown disk algorithm')
    moves = []
    position = head

    def visit(target, kind='request'):
        nonlocal position
        moves.append({'from': position, 'to': target, 'movement': abs(target - position), 'kind': kind})
        position = target

    if algorithm == 'FCFS':
        for request in requests:
            visit(request)
    elif algorithm == 'SSTF':
        pending = list(enumerate(requests))
        while pending:
            chosen = min(pending, key=lambda item: (abs(item[1] - position), item[0]))
            pending.remove(chosen)
            visit(chosen[1])
    else:
        for request in requests:
            if request == head:
                visit(request)
        left = sorted((r for r in requests if r < head), reverse=True)
        right = sorted(r for r in requests if r > head)
        forward, backward = (right, left) if direction == 'right' else (left, right)
        for request in forward:
            visit(request)
        if backward:
            boundary = cylinders - 1 if direction == 'right' else 0
            if position != boundary:
                visit(boundary, 'boundary')
            for request in backward:
                visit(request)
    total = sum(move['movement'] for move in moves)
    return {'module': 'Disk', 'algorithm': algorithm,
            'metrics': {'total_movement': total, 'average_movement': total / len(requests)},
            'trace': moves}
