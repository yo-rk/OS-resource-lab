#!/usr/bin/env python3
"""CLI and interactive entry point. Run python main.py --help."""
import argparse
import json
import logging
import sys
from pathlib import Path
from oslab.engine import run
from oslab.reporting import export, observations

BASE = Path(__file__).resolve().parent


def safe_print(*parts, file=None):
    """Print text safely even when the terminal or pipe uses a legacy encoding."""
    stream = sys.stdout if file is None else file
    encoding = getattr(stream, 'encoding', None) or 'utf-8'
    text = ' '.join(str(part) for part in parts)
    try:
        text.encode(encoding)
    except LookupError:
        encoding = 'ascii'
        text = text.replace('\u2192', '->').encode(encoding, errors='replace').decode(encoding)
    except UnicodeEncodeError:
        text = text.replace('\u2192', '->').encode(encoding, errors='replace').decode(encoding, errors='replace')
    print(text, file=stream)


def load_workload(path):
    path = Path(path).expanduser()
    if path.stat().st_size > 1_000_000:
        raise ValueError('Workload files must be smaller than 1 MB.')
    return json.loads(path.read_text(encoding='utf-8'))


def execute(path, selected, output):
    try:
        workload = load_workload(path)
        results = run(workload, selected)
        directory = export(workload, results, output)
    except (ValueError, OSError, UnicodeError, RecursionError) as error:
        logging.error('Run failed: %s', error)
        safe_print(f'Input or output error: {error}', file=sys.stderr)
        return 2
    safe_print('\nOS RESOURCE LAB')
    safe_print(workload.get('name', 'Custom workload'))
    for note in observations(results):
        safe_print(f'  {note}')
    safe_print(f'\nReport: {directory / "report.html"}')
    safe_print(f'Data and traces: {directory}')
    logging.info('Completed module=%s input=%s output=%s', selected, path, directory)
    return 0


def menu(output):
    source = BASE / 'samples' / 'baseline.json'
    choices = {'1': 'all', '2': 'cpu', '3': 'memory', '4': 'disk', '5': 'deadlock'}
    while True:
        safe_print(f'\nOS RESOURCE LAB | input: {source.name}')
        safe_print('1 Compare all modules\n2 CPU\n3 Memory\n4 Disk\n5 Banker safety check\n6 Load JSON workload\n0 Exit')
        try:
            choice = input('Choose: ').strip()
            if choice == '0':
                return 0
            if choice == '6':
                candidate = Path(input('JSON path: ').strip().strip('"')).expanduser()
                from oslab.validation import validate
                validate(load_workload(candidate))
                source = candidate
                safe_print('Workload loaded.')
            elif choice in choices:
                execute(source, choices[choice], output)
            else:
                safe_print('Enter a number from 0 to 6.')
        except (ValueError, OSError, UnicodeError, RecursionError) as error:
            logging.warning('Rejected menu input: %s', error)
            safe_print(f'Input error: {error}')
        except (EOFError, KeyboardInterrupt):
            safe_print('\nClosed.')
            return 0


def main():
    parser = argparse.ArgumentParser(description='Compare operating-system resource-management algorithms.')
    parser.add_argument('--input', type=Path, help='JSON workload. Omit to open the interactive menu.')
    parser.add_argument('--module', choices=['all', 'cpu', 'memory', 'disk', 'deadlock'], default='all')
    parser.add_argument('--output', type=Path, default=BASE / 'outputs', help='Directory for unique run folders and activity.log')
    args = parser.parse_args()
    try:
        args.output.mkdir(parents=True, exist_ok=True)
        logging.basicConfig(filename=args.output / 'activity.log', level=logging.INFO,
                            encoding='utf-8', format='%(asctime)s %(levelname)s %(message)s')
    except OSError as error:
        safe_print(f'Cannot initialize output directory: {error}', file=sys.stderr)
        return 2
    if args.input:
        return execute(args.input, args.module, args.output)
    return menu(args.output)


if __name__ == '__main__':
    raise SystemExit(main())
