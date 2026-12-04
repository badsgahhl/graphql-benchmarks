#!/bin/sh
set -eu
cd /srv/app
mkdir -p /sock /var/log/bench var
: > "/var/log/bench/${BENCH_VARIANT}.access.log"

conf=/usr/local/etc/php/conf.d
rm -f "$conf"/zz-excimer.ini "$conf"/zz-preload.ini "$conf"/zz-jit.ini "$conf"/zz-opcache-off.ini

if [ "${BENCH_EXCIMER:-0}" = "1" ]; then
    printf 'extension=excimer.so\nauto_prepend_file=/srv/app/excimer-prepend.php\n' > "$conf"/zz-excimer.ini
fi

# Schema of the app: YAML types (+ filler types; BENCH_SCHEMA=shop adds config/graphql-shop) or
# generated attribute classes.
rm -rf src/GraphQL/Filler src/GraphQL/Attr config/graphql/generated.types.yaml
if [ "${BENCH_SCHEMA:-yaml}" = "attribute" ]; then
    php bin/generate-attributes.php "${BENCH_ENTITIES:-300}" 2>&1
else
    php bin/generate-schema.php "${BENCH_FILLER_TYPES:-300}" 2>&1
fi

# (Re)build autoloader + caches against the bundle variant mounted at /srv/bundle.
composer dump-autoload --no-dev --classmap-authoritative --quiet
rm -rf var/cache
if [ "${BENCH_WARMUP:-1}" = "1" ]; then
    php -d memory_limit=1G bin/console cache:warmup --env=prod --no-debug 2>&1 | tail -n 2
fi
chown -R www-data:www-data var /var/log/bench

if [ "${BENCH_OPCACHE:-1}" = "0" ]; then
    printf 'opcache.enable=0\n' > "$conf"/zz-opcache-off.ini
fi

if [ "${BENCH_PRELOAD:-0}" = "1" ]; then
    printf 'opcache.preload=/srv/app/config/preload.php\nopcache.preload_user=www-data\n' > "$conf"/zz-preload.ini
fi

if [ "${BENCH_JIT:-0}" = "1" ]; then
    printf 'opcache.jit=tracing\nopcache.jit_buffer_size=128M\n' > "$conf"/zz-jit.ini
fi

exec docker-php-entrypoint "$@"
