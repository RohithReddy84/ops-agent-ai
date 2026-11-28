"""Offline analysis and JSON report CLI; no API key required."""
import argparse
import json
from pathlib import Path
from agent import inspect_csv
from analytics import compare_scenarios, export_report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path, default=Path(__file__).with_name('sample.csv'))
    parser.add_argument('--compare', nargs=2, metavar=('SOURCE', 'TARGET'))
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    report = {'validation': inspect_csv(args.csv)}
    if args.compare:
        report['comparison'] = compare_scenarios(args.csv, *args.compare)
    if args.output:
        export_report(report, args.output)
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
