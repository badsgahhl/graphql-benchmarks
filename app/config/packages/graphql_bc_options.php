<?php

use Symfony\Component\DependencyInjection\Loader\Configurator\ContainerConfigurator;

// The two options of the branch for large schemas (commits 8 and 10), for variants built from the branch
// only (master does not know them). "1" sets an option to true, "0" to false (the opt-in), unset leaves
// the default of the bundle.
//   BENCH_TYPES_AS_SERVICES   definitions.generated_types_as_services
//   BENCH_EXPOSE_TYPES_CONFIG definitions.expose_types_config_parameter
return static function (ContainerConfigurator $container): void {
    $definitions = [];
    foreach (['BENCH_TYPES_AS_SERVICES' => 'generated_types_as_services', 'BENCH_EXPOSE_TYPES_CONFIG' => 'expose_types_config_parameter'] as $env => $option) {
        $value = getenv($env);
        if ('1' === $value || '0' === $value) {
            $definitions[$option] = '1' === $value;
        }
    }
    if ($definitions) {
        $container->extension('overblog_graphql', ['definitions' => $definitions]);
    }
};
