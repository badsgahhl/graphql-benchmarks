<?php

/**
 * Snapshot of what the bundle's own functional test applications look like with a given source
 * of the bundle: every test case of tests/Functional/App/config is booted on an empty cache and
 * its observable state is written as JSON. Two snapshots (baseline, candidate) are compared by
 * scripts/testcases-diff.py.
 *
 * Usage: php testcases-snapshot.php <dev checkout with vendor/> <bundle dir to test> <out.json>
 *
 * The classes of the bundle and of its tests are loaded from <bundle dir to test> (src/, tests/),
 * everything else from <dev checkout>/vendor.
 */
if ($argc < 4) {
    fwrite(STDERR, "usage: php testcases-snapshot.php <dev checkout with vendor/> <bundle dir to test> <out.json>\n");
    exit(2);
}
[, $vendorRoot, $bundleDir, $outFile] = $argv;
$bundleDir = realpath($bundleDir);

spl_autoload_register(static function (string $class) use ($bundleDir): void {
    foreach (['Overblog\\GraphQLBundle\\Tests\\' => '/tests/', 'Overblog\\GraphQLBundle\\' => '/src/'] as $prefix => $dir) {
        if (0 === strncmp($class, $prefix, strlen($prefix))) {
            $file = $bundleDir.$dir.str_replace('\\', '/', substr($class, strlen($prefix))).'.php';
            if (is_file($file)) {
                require $file;
            }

            return;
        }
    }
}, true, true);
require $vendorRoot.'/vendor/autoload.php';

use GraphQL\Type\Introspection;
use GraphQL\Utils\SchemaPrinter;
use Overblog\GraphQLBundle\Tests\Functional\App\TestKernel;
use Symfony\Component\Filesystem\Filesystem;

error_reporting(E_ALL & ~E_DEPRECATED & ~E_USER_DEPRECATED);

/** Order of keys does not matter for options, order of lists does. */
$normalize = static function ($value) use (&$normalize) {
    if (is_array($value)) {
        if (!array_is_list($value)) {
            ksort($value);
        }

        return array_map($normalize, $value);
    }
    if (is_object($value)) {
        return ['#object' => $value::class];
    }

    return $value;
};

$describeResolver = static function (object $resolver) use ($normalize): array {
    $aliases = $resolver->getAliases();
    $ids = array_values(array_unique(array_values($aliases)));
    sort($ids);
    $solutions = [];
    foreach ($ids as $id) {
        $solution = null;
        try {
            $solution = $resolver->getSolution($id);
        } catch (Throwable $e) {
            $solution = $e;
        }
        $solutions[$id] = [
            'class' => is_object($solution) ? $solution::class : gettype($solution),
            'has' => $resolver->hasSolution($id),
            'aliases' => $normalize($resolver->getSolutionAliases($id)),
            'options' => $normalize($resolver->getSolutionOptions($id)),
        ];
    }
    ksort($aliases);

    return ['aliases' => $aliases, 'solutions' => $solutions, 'all' => array_map('strval', array_keys($resolver->getSolutions()))];
};

$cases = array_map('basename', glob($bundleDir.'/tests/Functional/App/config/*', GLOB_ONLYDIR) ?: []);
sort($cases);
$fs = new Filesystem();
$fs->remove(sys_get_temp_dir().'/OverblogGraphQLBundle');
$snapshot = [];

foreach ($cases as $case) {
    $entry = [];
    $kernel = new TestKernel('test'.strtolower($case), true, $case);
    try {
        $kernel->boot();
    } catch (Throwable $e) {
        $snapshot[$case] = ['boot' => $e::class.': '.preg_replace('#/[^ "\']*/#', '.../', $e->getMessage())];
        continue;
    }
    $container = $kernel->getContainer();
    $entry['boot'] = 'ok';

    // generated type classes
    $definitions = $kernel->getCacheDir().'/overblog/graphql-bundle/__definitions__';
    $files = [];
    foreach (glob($definitions.'/*') ?: [] as $file) {
        $files[basename($file)] = md5(str_replace($definitions, '', (string) file_get_contents($file)));
    }
    $entry['generated'] = $files;

    // parameters of the bundle (names only: values hold absolute paths)
    $parameters = array_values(array_filter(array_keys($container->getParameterBag()->all()), static fn (string $name): bool => str_starts_with($name, 'overblog_graphql')));
    sort($parameters);
    $entry['parameters'] = $parameters;

    // the three resolvers
    foreach (['type' => 'overblog_graphql.type_resolver', 'query' => 'overblog_graphql.query_resolver', 'mutation' => 'overblog_graphql.mutation_resolver'] as $name => $id) {
        try {
            $entry['resolver'][$name] = $describeResolver($container->get($id));
        } catch (Throwable $e) {
            $entry['resolver'][$name] = $e::class.': '.$e->getMessage();
        }
    }

    // every schema: SDL and full introspection through the request executor
    $executor = $container->get('overblog_graphql.request_executor');
    foreach ($container->getParameter('overblog_graphql.schemas') as $schemaName) {
        try {
            $schema = $executor->getSchema($schemaName);
            $entry['schema'][$schemaName]['sdl'] = SchemaPrinter::doPrint($schema);
            $types = array_keys($schema->getTypeMap());
            sort($types);
            $entry['schema'][$schemaName]['types'] = $types;
            $result = $executor->execute($schemaName, ['query' => Introspection::getIntrospectionQuery(), 'variables' => [], 'operationName' => null]);
            $entry['schema'][$schemaName]['introspection'] = md5(json_encode($result->toArray()));
            $entry['schema'][$schemaName]['introspection_errors'] = count($result->errors);
        } catch (Throwable $e) {
            $entry['schema'][$schemaName] = $e::class.': '.$e->getMessage();
        }
    }

    $kernel->shutdown();
    $snapshot[$case] = $entry;
}

file_put_contents($outFile, json_encode($snapshot, JSON_PRETTY_PRINT | JSON_UNESCAPED_SLASHES | JSON_INVALID_UTF8_SUBSTITUTE));
fwrite(STDERR, sprintf("%d test cases written to %s\n", count($snapshot), $outFile));
