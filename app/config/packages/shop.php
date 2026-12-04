<?php

use App\Shop\Cache;
use App\Shop\Database;
use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;

// BENCH_SCHEMA=shop: resolvers that read MariaDB and Memcached (see docker-compose.yml, profile "shop").
return static function (ContainerConfigurator $container): void {
    if ('shop' !== getenv('BENCH_SCHEMA')) {
        return;
    }

    $projectDir = dirname(__DIR__, 2);

    $container->parameters()
        ->set('env(SHOP_DB_DSN)', 'mysql:host=127.0.0.1;port=3306;dbname=shop;charset=utf8mb4')
        ->set('env(SHOP_DB_USER)', 'shop')
        ->set('env(SHOP_DB_PASSWORD)', 'shop')
        ->set('env(SHOP_DB_PERSISTENT)', '0')
        ->set('env(SHOP_MEMCACHED_HOST)', '127.0.0.1')
        ->set('env(SHOP_MEMCACHED_PORT)', '11211');

    // service("...") of the access expressions needs public services
    $services = $container->services()->defaults()->autowire()->autoconfigure()->public();
    $services->load('App\\Shop\\', $projectDir.'/src/Shop/')
        ->exclude([$projectDir.'/src/Shop/Model/', $projectDir.'/src/Shop/IoStats.php', $projectDir.'/src/Shop/BatchLoader.php']);

    $services->set(Database::class)->args([
        '%env(SHOP_DB_DSN)%',
        '%env(SHOP_DB_USER)%',
        '%env(SHOP_DB_PASSWORD)%',
        '%env(bool:SHOP_DB_PERSISTENT)%',
    ]);
    // the three FPM pools share one Memcached: every variant keeps its own carts
    $services->set(Cache::class)->args([
        '%env(SHOP_MEMCACHED_HOST)%',
        '%env(int:SHOP_MEMCACHED_PORT)%',
        'shop:'.(getenv('BENCH_VARIANT') ?: 'app').':',
    ]);
};
