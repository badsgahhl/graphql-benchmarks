#!/usr/bin/env python3
"""Summarise a memory timeline written by compile-probe.php: per phase time span, heap at start/end and max."""
import sys

rows = [l.rstrip('\n').split(',', 2) for l in open(sys.argv[1]) if l.strip()]
phases = []
for ms, heap, phase in rows:
    ms, heap = int(ms), int(heap)
    if phases and phases[-1]['phase'] == phase:
        p = phases[-1]
        p['end'], p['last'], p['max'] = ms, heap, max(p['max'], heap)
    else:
        phases.append({'phase': phase, 'start': ms, 'end': ms, 'first': heap, 'last': heap, 'max': heap})
print(f"{'phase':<26} {'from ms':>8} {'to ms':>8} {'heap start':>11} {'heap end':>10} {'heap max':>10}")
for p in phases:
    if p['end'] - p['start'] < 20:
        continue
    print(f"{p['phase']:<26} {p['start']:>8} {p['end']:>8} {p['first'] / 1048576:>9.1f} M {p['last'] / 1048576:>8.1f} M {p['max'] / 1048576:>8.1f} M")
