#!/bin/sh
# Regression check with the bundle's own test suite: runs the tests of the BASELINE checkout,
# unmodified, against the source of the CANDIDATE checkout.
#
#   scripts/baseline-tests.sh /path/to/baseline /path/to/candidate [phpunit arguments]
#
# The candidate checkout needs its dev dependencies (vendor/); the baseline one only its tests/.
# Every test of the baseline that fails here is a behaviour the candidate changed.
set -eu

baseline=$(cd "$1" && pwd)
candidate=$(cd "$2" && pwd)
shift 2

bootstrap=$(mktemp "${TMPDIR:-/tmp}/baseline-tests-XXXXXX")
trap 'rm -f "$bootstrap"' EXIT

cat > "$bootstrap" <<PHP
<?php
// Test classes come from the baseline checkout, everything else from the candidate.
spl_autoload_register(static function (string \$class): void {
    \$prefix = 'Overblog\\\\GraphQLBundle\\\\Tests\\\\';
    if (0 === strncmp(\$class, \$prefix, strlen(\$prefix))) {
        \$file = '$baseline/tests/'.str_replace('\\\\', '/', substr(\$class, strlen(\$prefix))).'.php';
        if (is_file(\$file)) {
            require \$file;
        }
    }
}, true, true);
require '$candidate/vendor/autoload.php';
PHP

cd "$candidate"
export TMPDIR="${TMPDIR:-/tmp}/baseline-tests-cache"
rm -rf "$TMPDIR"
mkdir -p "$TMPDIR"
phpunit=vendor/bin/phpunit
[ -x bin/phpunit ] && phpunit=bin/phpunit
status=0
"$phpunit" --configuration "$candidate/phpunit.xml.dist" --bootstrap "$bootstrap" "$@" "$baseline/tests" || status=$?
rm -rf "$TMPDIR"
exit $status
