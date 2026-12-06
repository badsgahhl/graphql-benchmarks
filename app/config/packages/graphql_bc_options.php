<?php

use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;

// Options of the optimized bundle that restore the behaviour of master (commits 8 and 10 of the branch).
// Only for variants built from the branch: master does not know these options.
//   BENCH_TYPES_AS_SERVICES=1   definitions.generated_types_as_services: true
//   BENCH_EXPOSE_TYPES_CONFIG=1 definitions.expose_types_config_parameter: true
return static function (ContainerConfigurator $container): void {
    $definitions = [];
    if ('1' === getenv('BENCH_TYPES_AS_SERVICES')) {
        $definitions['generated_types_as_services'] = true;
    }
    if ('1' === getenv('BENCH_EXPOSE_TYPES_CONFIG')) {
        $definitions['expose_types_config_parameter'] = true;
    }
    if ($definitions) {
        $container->extension('overblog_graphql', ['definitions' => $definitions]);
    }
};
