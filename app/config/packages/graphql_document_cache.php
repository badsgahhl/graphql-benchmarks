<?php

use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;

// Opt-in feature of the optimized bundle: only enabled for the "cached" benchmark variant.
return static function (ContainerConfigurator $container): void {
    if ('1' !== getenv('BENCH_DOCUMENT_CACHE')) {
        return;
    }

    $container->extension('framework', [
        'cache' => [
            'pools' => [
                'graphql.document_cache' => ['adapter' => 'cache.adapter.apcu', 'default_lifetime' => 3600],
            ],
        ],
    ]);
    $container->extension('overblog_graphql', [
        'document_cache' => ['pool' => 'graphql.document_cache'],
    ]);
};
