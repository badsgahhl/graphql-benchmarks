#!/bin/sh
# Checks out the two bundle variants that are compared:
#   bundle/optimized  the candidate (OPTIMIZED_REF), a normal clone
#   bundle/baseline   what it is compared against (BASELINE_REF), a worktree of that clone
#
#   scripts/setup-bundle.sh                               # defaults below
#   BASELINE_REF=v1.9.0 OPTIMIZED_REF=my-branch scripts/setup-bundle.sh
#
# Any other directory works as well: point BASELINE_SRC / OPTIMIZED_SRC (see .env.dist) at its src/.
set -eu

BUNDLE_REPO="${BUNDLE_REPO:-https://github.com/badsgahhl/GraphQLBundle.git}"
OPTIMIZED_REF="${OPTIMIZED_REF:-perf/fpm-high-throughput}"
# master of the fork when the optimized branch was started
BASELINE_REF="${BASELINE_REF:-19d06d30}"

root="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$root/bundle"
cd "$root/bundle"

if [ ! -d optimized/.git ]; then
    git clone "$BUNDLE_REPO" optimized
fi
git -C optimized fetch --tags origin
git -C optimized checkout --detach "$(git -C optimized rev-parse --verify --quiet "origin/$OPTIMIZED_REF" || echo "$OPTIMIZED_REF")"

if [ ! -e baseline/.git ]; then
    git -C optimized worktree add --detach ../baseline "$BASELINE_REF"
else
    git -C baseline checkout --detach "$(git -C optimized rev-parse --verify --quiet "origin/$BASELINE_REF" || echo "$BASELINE_REF")"
fi

echo "baseline : $(git -C baseline log -1 --format='%h %s')"
echo "optimized: $(git -C optimized log -1 --format='%h %s')"
