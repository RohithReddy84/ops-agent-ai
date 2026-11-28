"""Deterministic data-quality and scenario comparison tools."""
import csv
import json
from collections import Counter
from decimal import Decimal, InvalidOperation
from pathlib import Path


def compare_scenarios(path, source, target):
    if not source or not target or source == target:
        raise ValueError('Choose two different nonempty scenarios')
    with open(path, newline='', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        if not {'scenario', 'metric', 'period', 'value'}.issubset(reader.fieldnames or []):
            raise ValueError('Missing required CSV columns')
        rows = list(reader)
    available = {r['scenario'] for r in rows}
    if source not in available or target not in available:
        raise ValueError('Requested scenario does not exist')
    selected = [r for r in rows if r['scenario'] in (source, target)]
    counts = Counter((r['scenario'], r['metric'], r['period']) for r in selected)
    values, excluded = {}, 0
    for r in selected:
        key = (r['scenario'], r['metric'], r['period'])
        try:
            value = Decimal(r['value'])
            if not all(key) or counts[key] != 1 or not value.is_finite():
                raise ValueError()
            values[key] = value
        except (InvalidOperation, TypeError, ValueError):
            excluded += 1
    keys = sorted({(m, p) for _, m, p in values})
    matches, missing = [], []
    for metric, period in keys:
        a = values.get((source, metric, period))
        b = values.get((target, metric, period))
        if a is None or b is None:
            missing.append({'metric': metric, 'period': period,
                            'missing_scenario': source if a is None else target})
        else:
            matches.append({'metric': metric, 'period': period,
                            'source': str(a), 'target': str(b), 'delta': str(b-a)})
    return {'source': source, 'target': target, 'matched_count': len(matches),
            'excluded_rows': excluded, 'matches': matches, 'missing': missing}


def export_report(report, path):
    """Explicit local export; the agent never receives this write tool."""
    with Path(path).open('x', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False, allow_nan=False)
