# PHP-FPM + Symfony benchmark image for overblog/graphql-bundle (no app-server runner).
#
# Build contexts:
#   .       this repository
#   bundle  a checkout of the bundle (docker compose: build.additional_contexts, see docker-compose.yml)
FROM php:8.4-fpm

ARG HTTPS_PROXY=""
# Optional extra CAs (*.crt) for builds behind a TLS-intercepting proxy, see docker/certs/README.md.
COPY docker/certs/ /usr/local/share/ca-certificates/bench/
RUN update-ca-certificates >/dev/null 2>&1 || true

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends git unzip libfcgi-bin; \
    rm -rf /var/lib/apt/lists/*; \
    docker-php-ext-install -j"$(nproc)" opcache; \
    # tarballs via curl: the pecl downloader does not work behind HTTPS proxies
    curl -fsSL https://pecl.php.net/get/apcu-5.1.28.tgz -o /tmp/apcu.tgz; \
    curl -fsSL https://pecl.php.net/get/excimer-1.2.6.tgz -o /tmp/excimer.tgz; \
    pecl install /tmp/apcu.tgz /tmp/excimer.tgz; \
    rm -f /tmp/*.tgz; \
    docker-php-ext-enable apcu; \
    cp "$PHP_INI_DIR/php.ini-production" "$PHP_INI_DIR/php.ini"

# Shop scenarios (BENCH_SCHEMA=shop): MariaDB through pdo_mysql, Memcached through ext-memcached.
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends libmemcached-dev zlib1g-dev libssl-dev pkg-config; \
    rm -rf /var/lib/apt/lists/*; \
    curl -fsSL https://pecl.php.net/get/memcached-3.3.0.tgz -o /tmp/memcached.tgz; \
    docker-php-source extract; \
    mkdir /usr/src/php/ext/memcached; \
    tar -xzf /tmp/memcached.tgz -C /usr/src/php/ext/memcached --strip-components=1; \
    docker-php-ext-configure memcached --disable-memcached-sasl; \
    docker-php-ext-install -j"$(nproc)" pdo_mysql memcached; \
    docker-php-source delete; \
    rm -f /tmp/memcached.tgz

COPY --from=composer:2 /usr/bin/composer /usr/bin/composer
COPY docker/php.ini       /usr/local/etc/php/conf.d/zz-bench.ini
COPY docker/fpm-pool.conf /usr/local/etc/php-fpm.d/zz-bench.conf
COPY docker/entrypoint.sh /usr/local/bin/bench-entrypoint

ENV APP_ENV=prod APP_DEBUG=0 COMPOSER_ALLOW_SUPERUSER=1 COMPOSER_NO_INTERACTION=1

# The bundle under test is installed as a symlinked path repository (/srv/bundle).
# The image carries the source of the "bundle" build context; at run time the source of a
# variant is bind-mounted over /srv/bundle/src.
COPY --from=bundle composer.json /srv/bundle/composer.json
COPY --from=bundle src /srv/bundle/src

WORKDIR /srv/app
COPY app ./
# Uses a pre-installed vendor/ from the build context when present (sandbox without GitHub dist access),
# otherwise installs from composer.lock.
RUN set -eux; \
    if [ ! -d vendor/symfony ]; then composer install --no-dev --no-scripts --no-progress --prefer-dist --no-autoloader; fi; \
    rm -rf vendor/overblog/graphql-bundle; mkdir -p vendor/overblog; ln -s /srv/bundle vendor/overblog/graphql-bundle

ENTRYPOINT ["bench-entrypoint"]
CMD ["php-fpm"]
