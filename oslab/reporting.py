"""Portable HTML, CSV and JSON output using only the Python standard library."""
import csv
import html
import json
from datetime import datetime
from pathlib import Path


COLORS = ['#276cda', '#187b65', '#b34f28', '#865ac4', '#ab386c', '#557b24']


def escape(value):
    return html.escape(str(value))


def number(value):
    if isinstance(value, bool):
        return 'Yes' if value else 'No'
    if isinstance(value, float):
        return f'{value:.3f}'
    if isinstance(value, list):
        return '[' + ', '.join('—' if item is None else str(item) for item in value) + ']'
    return '—' if value is None else str(value)


def table(rows):
    if not rows:
        return '<p>No process can complete with the current available resources.</p>'
    keys = list(rows[0])
    header = ''.join(f'<th>{escape(key.replace("_", " "))}</th>' for key in keys)
    body = ''.join('<tr>' + ''.join(f'<td>{escape(number(row[key]))}</td>' for key in keys) + '</tr>'
                   for row in rows)
    return f'<div class="scroll"><table><thead><tr>{header}</tr></thead><tbody>{body}</tbody></table></div>'


def bars(results, metric, title):
    maximum = max(result['metrics'][metric] for result in results) or 1
    rows = []
    for index, result in enumerate(results):
        value = result['metrics'][metric]
        width = value / maximum * 100
        rows.append(f'<div class="bar-row"><span>{escape(result["algorithm"])}</span>'
                    f'<div class="bar-track"><div class="bar" style="width:{width}%;background:{COLORS[index]}"'
                    f'></div></div><b>{escape(number(value))}</b></div>')
    return f'<div class="chart"><h3>{escape(title)}</h3>{"".join(rows)}</div>'


def gantt(result):
    trace = result['trace']
    end = trace[-1]['end']
    ids = list(dict.fromkeys(row['process'] for row in trace if not row['idle']))
    pieces = []
    for row in trace:
        color = '#b3bcc9' if row['idle'] else COLORS[ids.index(row['process']) % len(COLORS)]
        width = (row['end'] - row['start']) / end * 100
        label = f'{row["process"]} · {row["start"]}–{row["end"]}'
        pieces.append(f'<div title="{escape(label)}" style="width:{width}%;background:{color}">'
                      f'{escape(row["process"])}</div>')
    legend = ' · '.join(escape(pid) for pid in ids)
    return (f'<h3>CPU timeline</h3><div class="gantt" role="img" aria-label="Execution timeline">'
            f'{"".join(pieces)}</div><div class="axis"><span>0</span><span>{end} time units</span></div>'
            f'<p class="muted">{legend}. Hover over a segment for exact times. The trace below lists every slice.</p>')


def disk_plot(result, cylinders):
    trace = result['trace']
    positions = [trace[0]['from']] + [row['to'] for row in trace]
    points = []
    for index, position in enumerate(positions):
        x = 55 + position / max(1, cylinders - 1) * 790
        y = 30 + index / max(1, len(positions) - 1) * 210
        points.append(f'{x:.2f},{y:.2f}')
    return (f'<h3>Head path</h3><svg viewBox="0 0 900 285" role="img" aria-label="Disk head path">'
            '<text x="55" y="275">0</text>'
            f'<text x="790" y="275">{cylinders - 1} cylinders</text>'
            '<text x="5" y="20">Start</text><text x="5" y="245">End</text>'
            '<path d="M55 25 V250 H845" fill="none" stroke="#bbc5d3"/>'
            f'<polyline points="{" ".join(points)}" fill="none" stroke="#276cda" stroke-width="3"/>'
            '</svg>')


def observations(results):
    notes = []
    for module, metric, unit in [('CPU', 'average_waiting', 'time units of average waiting'),
                                 ('Memory', 'faults', 'page faults'),
                                 ('Disk', 'total_movement', 'cylinders of head movement')]:
        group = [result for result in results if result['module'] == module]
        if group:
            lowest = min(result['metrics'][metric] for result in group)
            winners = ', '.join(result['algorithm'] for result in group if result['metrics'][metric] == lowest)
            notes.append(f'{module}: {winners} recorded the lowest value on this workload '
                         f'({number(lowest)} {unit}). Algorithm performance depends on the workload and metric.')
    for result in results:
        if result['module'] == 'Deadlock':
            if result['metrics']['safe']:
                notes.append('The allocation snapshot is safe. One valid completion sequence is '
                             + ' → '.join(result['sequence']) + '.')
            else:
                notes.append('The allocation snapshot is unsafe: the safety test cannot guarantee completion '
                             'within maximum claims. Unsafe does not by itself prove a current deadlock.')
    return notes


def make_html(workload, results):
    cards = []
    navigation = []
    for module in ('CPU', 'Memory', 'Disk', 'Deadlock'):
        group = [result for result in results if result['module'] == module]
        if not group:
            continue
        navigation.append(f'<a href="#{module}">{module}</a>')
        content = f'<section id="{module}"><h2>{module}</h2>'
        comparison = [{'algorithm': result['algorithm'], **result['metrics']} for result in group]
        content += table(comparison)
        if module == 'CPU':
            content += bars(group, 'average_waiting', 'Average waiting time · lower is better')
        if module == 'Memory':
            content += bars(group, 'faults', 'Page faults · lower is better')
        if module == 'Disk':
            content += bars(group, 'total_movement', 'Head movement in cylinders · lower is better')
        for result in group:
            content += f'<article><h3>{escape(result["algorithm"])}</h3>'
            if module == 'CPU':
                content += gantt(result) + table(result['processes'])
            if module == 'Disk':
                content += disk_plot(result, workload['disk']['cylinders'])
            if module == 'Deadlock':
                content += '<p>Safe sequence: ' + escape(' → '.join(result['sequence']) or 'None') + '</p>'
                content += '<p>Unfinished: ' + escape(', '.join(result['unfinished']) or 'None') + '</p>'
                content += table([{'process': f'P{i}', 'remaining_need': row} for i, row in enumerate(result['need'])])
            content += '<details><summary>Open step-by-step trace</summary>' + table(result['trace']) + '</details></article>'
        cards.append(content + '</section>')
    notes = ''.join(f'<li>{escape(note)}</li>' for note in observations(results))
    title = escape(workload.get('name', 'Custom workload'))
    css = '''
    :root{font-family:system-ui,sans-serif;color:#172738;background:#eef2f6;font-size:16px}
    *{box-sizing:border-box}body{margin:0}header{background:#14283d;color:white;padding:44px max(6vw,24px)}
    header p{color:#c2d1df;max-width:760px;line-height:1.7}h1{font-size:38px;margin:10px 0}h2{font-size:27px}
    h3{font-size:18px}nav{display:flex;gap:10px;flex-wrap:wrap;margin-top:24px}
    nav a{padding:10px 17px;background:#29445f;color:white;text-decoration:none;border-radius:6px}
    main{max-width:1100px;margin:28px auto;padding:0 20px}section{background:white;padding:28px;margin:24px 0;border-radius:12px;scroll-margin-top:20px}
    article{border-top:1px solid #dbe3ec;padding:18px 0;margin-top:24px}table{border-collapse:collapse;width:100%;font-size:14px}
    th,td{text-align:left;border-bottom:1px solid #e1e7ee;padding:12px;white-space:nowrap}th{background:#f0f4f8;text-transform:capitalize}
    .scroll{overflow:auto}.muted{color:#536579;font-size:14px;line-height:1.7}.chart{margin:26px 0}
    .bar-row{display:grid;grid-template-columns:115px 1fr 80px;gap:12px;align-items:center;margin:13px 0}
    .bar-track{background:#eff3f8;height:24px;border-radius:4px;overflow:hidden}.bar{height:24px}.gantt{display:flex;height:45px;overflow:hidden;border-radius:5px}
    .gantt div{color:white;min-width:0;overflow:hidden;font-size:12px;line-height:45px;text-align:center;border-right:1px solid white}
    .axis{display:flex;justify-content:space-between;font-size:13px;margin-top:7px}li{line-height:1.7;margin:10px 0}
    details{margin-top:16px}summary{cursor:pointer;font-weight:600;color:#235ba4;padding:10px 0}
    svg{width:100%;max-height:285px}svg text{font-family:system-ui;font-size:12px;fill:#536579}
    pre{overflow:auto;background:#f0f4f8;padding:16px;border-radius:6px;font-size:13px}footer{padding:25px;color:#536579;text-align:center}
    @media(max-width:600px){h1{font-size:28px}section{padding:18px}.bar-row{grid-template-columns:85px 1fr 48px;font-size:13px}}
    @media print{body{background:white}nav{display:none}section{border:1px solid #ddd;break-inside:auto}article{break-inside:avoid}}
    '''
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
    <title>OS Resource Lab · {title}</title><style>{css}</style></head><body>
    <header><p>OPERATING SYSTEMS · CAPSTONE</p><h1>OS Resource Lab</h1><p>{title} — a reproducible comparison of resource-management algorithms.</p>
    <nav>{''.join(navigation)}</nav></header><main>
    <section><h2>Results at a glance</h2><ul>{notes}</ul><p class="muted">Each module compares algorithms on identical inputs.
    CPU time is simulated. Disk movement models an HDD. Results use zero context-switch cost and begin at time 0.</p></section>
    {''.join(cards)}<section><h2>Workload and assumptions</h2><details><summary>Open input data</summary><pre>{escape(json.dumps(workload, indent=2))}</pre></details>
    <p class="muted">SJF is non-preemptive. CPU ties use arrival then input order. Round Robin queues arrivals at a slice boundary before requeuing the current process.
    FIFO hits preserve load order. LRU hits update recency. SSTF distance ties use input order. SCAN visits the physical boundary when reversal is needed and stops at the last request.
    Banker's algorithm checks a snapshot against declared maximum claims. See docs/REPORT.md for scope and limitations.</p></section>
    </main><footer>Generated locally · no external assets or network requests</footer></body></html>'''


def export(workload, results, output_root):
    root = Path(output_root)
    root.mkdir(parents=True, exist_ok=True)
    # Unique run directories preserve previous output and tolerate concurrent runs.
    import tempfile
    directory = Path(tempfile.mkdtemp(prefix=datetime.now().strftime('run_%Y%m%d_%H%M%S_'), dir=root))
    payload = {'workload': workload, 'results': results, 'observations': observations(results)}
    (directory / 'results.json').write_text(json.dumps(payload, indent=2), encoding='utf-8')
    (directory / 'report.html').write_text(make_html(workload, results), encoding='utf-8')
    with (directory / 'metrics.csv').open('w', newline='', encoding='utf-8') as handle:
        writer = csv.writer(handle)
        writer.writerow(['module', 'algorithm', 'metric', 'value'])
        for result in results:
            for metric, value in result['metrics'].items():
                writer.writerow([result['module'], result['algorithm'], metric, value])
    with (directory / 'traces.txt').open('w', encoding='utf-8') as handle:
        for result in results:
            handle.write(f"\n{result['module']} / {result['algorithm']}\n")
            for row in result['trace']:
                handle.write(json.dumps(row) + '\n')
    (directory / 'COMPLETE').write_text('All report files were written successfully.\n', encoding='utf-8')
    return directory
