<?php

use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;

// BENCH_SCHEMA=yaml      : types from config/graphql/*.yaml (request-path benchmarks)
// BENCH_SCHEMA=shop      : the same plus config/graphql-shop/*.yaml (scenarios with a database and a cache)
// BENCH_SCHEMA=attribute : types from the generated attribute classes in src/GraphQL/Attr
//                          (container compile benchmarks, see bin/generate-attributes.php)
return static function (ContainerConfigurator $container): void {
    $projectDir = dirname(__DIR__, 2);

    // BENCH_SCHEMA=shop: the YAML schema plus the shop types (MariaDB, Memcached), whose root types
    // extend Query and Mutation; services in config/packages/shop.php
    if ('shop' === getenv('BENCH_SCHEMA')) {
        $container->extension('overblog_graphql', [
            'definitions' => [
                'schema' => ['query' => 'ShopQuery', 'mutation' => 'ShopMutation'],
                'mappings' => ['types' => [
                    ['type' => 'yaml', 'dir' => $projectDir.'/config/graphql', 'suffix' => null],
                    ['type' => 'yaml', 'dir' => $projectDir.'/config/graphql-shop', 'suffix' => null],
                ]],
            ],
        ]);

        return;
    }

    if ('attribute' !== getenv('BENCH_SCHEMA')) {
        $container->extension('overblog_graphql', [
            'definitions' => [
                'schema' => ['query' => 'Query', 'mutation' => 'Mutation'],
                'mappings' => ['types' => [['type' => 'yaml', 'dir' => $projectDir.'/config/graphql', 'suffix' => null]]],
            ],
        ]);

        return;
    }

    $container->extension('overblog_graphql', [
        'definitions' => [
            'schema' => ['query' => 'RootQuery', 'mutation' => 'RootMutation'],
            'mappings' => ['types' => [['type' => 'attribute', 'dir' => $projectDir.'/src/GraphQL/Attr', 'suffix' => null]]],
        ],
    ]);

    // The generated resolvers are reached with service('<FQCN>'), which needs public services.
    $services = $container->services()->defaults()->autowire()->autoconfigure()->public();
    $services->load('App\\GraphQL\\Attr\\Provider\\', $projectDir.'/src/GraphQL/Attr/Provider/');
    $services->set(App\GraphQL\Attr\RootQuery::class);
    $services->set(App\GraphQL\Attr\RootMutation::class);
};
