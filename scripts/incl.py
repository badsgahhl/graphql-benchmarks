#!/usr/bin/env python3
"""Inclusive share of frames matching the given substrings in an excimer collapsed-stack file."""
import sys
path, pats = sys.argv[1], sys.argv[2:]
total, hit = 0, {p: 0 for p in pats}
for line in open(path):
    stack, _, n = line.rstrip().rpartition(' ')
    if not stack:
        continue
    n = int(n); total += n
    for p in pats:
        if p in stack:
            hit[p] += n
for p in pats:
    print(f'{hit[p] / total * 100:6.2f}%  {p}')
