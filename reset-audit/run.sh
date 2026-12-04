#!/bin/sh
# Audit of the bundle in a long-running runtime (one kernel, many requests, services reset in between).
#
#   reset-audit/run.sh SOURCE VENDOR [--patch FILE] [--long-running | --functional] [phpunit arguments]
#
#   SOURCE   checkout of the bundle to audit (src/, tests/, phpunit.xml.dist)
#   VENDOR   checkout of the bundle with its dev dependencies installed (vendor/); may be SOURCE
#   --patch  applies a patch to the copy of SOURCE first (keep-declared-schemas.patch)
#   --long-running
#            instead of the audit tests, runs the functional test suite of SOURCE as one long-running
#            process would: a reset before every request, clients that keep their kernel
#   --functional
#            control for --long-running: the functional test suite of SOURCE as it is
#
# Nothing is changed in SOURCE or VENDOR: the audit works on a copy.
set -eu

here=$(cd "$(dirname "$0")" && pwd)
source=$(cd "$1" && pwd)
vendor=$(cd "$2" && pwd)
shift 2

patch=
long=0
while [ $# -gt 0 ]; do
    case "$1" in
        --patch) patch=$(cd "$(dirname "$2")" && pwd)/$(basename "$2"); shift 2 ;;
        --long-running) long=1; shift ;;
        --functional) long=2; shift ;;
        *) break ;;
    esac
done

work=$(mktemp -d "${TMPDIR:-/tmp}/reset-audit-XXXXXX")
trap 'rm -rf "$work"' EXIT

cp -R "$source/src" "$source/tests" "$source/phpunit.xml.dist" "$work/"
if [ -n "$patch" ]; then
    (cd "$work" && patch -p1 --quiet < "$patch")
fi
if [ "$long" = 1 ]; then
    python3 "$here/long-running-patch.py" "$work/tests/Functional/BaseTestCase.php"
    target=tests/Functional
elif [ "$long" = 2 ]; then
    # control: the functional suite as it is
    target=tests/Functional
else
    mkdir -p "$work/tests/Functional/Reset"
    cp "$here/ServicesResetTest.php" "$work/tests/Functional/Reset/"
    target=tests/Functional/Reset/ServicesResetTest.php
fi

cat > "$work/bootstrap.php" <<PHP
<?php
// The bundle and its tests come from the copy, everything else from the installed dependencies.
spl_autoload_register(static function (string \$class): void {
    foreach (['Overblog\\\\GraphQLBundle\\\\Tests\\\\' => '$work/tests/', 'Overblog\\\\GraphQLBundle\\\\' => '$work/src/'] as \$prefix => \$dir) {
        if (0 === strncmp(\$class, \$prefix, strlen(\$prefix))) {
            \$file = \$dir.str_replace('\\\\', '/', substr(\$class, strlen(\$prefix))).'.php';
            if (is_file(\$file)) {
                require \$file;
            }

            return;
        }
    }
}, true, true);
require '$vendor/vendor/autoload.php';
PHP

cd "$work"
export TMPDIR="$work/tmp"
mkdir -p "$TMPDIR"
phpunit="$vendor/vendor/bin/phpunit"
[ -x "$vendor/bin/phpunit" ] && phpunit="$vendor/bin/phpunit"
"$phpunit" --configuration "$work/phpunit.xml.dist" --bootstrap "$work/bootstrap.php" --no-coverage "$@" "$target"
