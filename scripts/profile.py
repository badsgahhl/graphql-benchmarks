#!/usr/bin/env python3
"""Summarise excimer collapsed stacks: top functions by exclusive and inclusive samples."""
import collections, sys

path, top = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 40
excl, incl, total = collections.Counter(), collections.Counter(), 0
for line in open(path):
    stack, _, n = line.rstrip().rpartition(' ')
    if not stack:
        continue
    n = int(n)
    frames = stack.split(';')
    total += n
    excl[frames[-1]] += n
    for f in set(frames):
        incl[f] += n


def short(f):
    return f.replace('Overblog\\GraphQLBundle\\', 'OGB\\').replace('Symfony\\Component\\', 'Sf\\').replace('Symfony\\Bundle\\', 'SfB\\')[:110]


print(f'total samples: {total}')
print('\n-- inclusive --')
for f, n in incl.most_common(top):
    print(f'{n / total * 100:6.2f}%  {short(f)}')
print('\n-- exclusive --')
for f, n in excl.most_common(top):
    print(f'{n / total * 100:6.2f}%  {short(f)}')
