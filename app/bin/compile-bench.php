#!/usr/bin/env php
<?php

/**
 * Measures a cold `cache:warmup` (container build + dump + cache warmers) in a fresh process per round.
 * Prints one JSON document: per-round samples, medians and the size of what was written.
 *
 * Usage: php bin/compile-bench.php <prod|dev> [rounds] [profile.folded]
 *
 * OPcache is off for the measured process unless BENCH_COMPILE_INI says otherwise
 * (comma separated ini settings, e.g. "opcache.enable_cli=1,opcache.file_cache=/tmp/opcache").
 *
 * BENCH_COMPILE_REBUILD=1 measures a rebuild instead of a cold build: the cache is built once (not
 * measured), then every round edits one attribute class and runs cache:warmup on the existing cache.
 *
 * BENCH_COMPILE_COMMAND replaces cache:warmup as the measured console command (e.g. "about").
 */
$env = $argv[1] ?? 'prod';
$rounds = max(1, (int) ($argv[2] ?? 5));
$profile = $argv[3] ?? null;
$root = dirname(__DIR__);
$out = sys_get_temp_dir().'/compile-probe-'.getmypid().'.json';

$rm = static function (string $dir): void {
    if (is_dir($dir)) {
        exec('rm -rf '.escapeshellarg($dir));
    }
};

$rebuild = '1' === getenv('BENCH_COMPILE_REBUILD');
$edited = $root.'/src/GraphQL/Attr/Model/Entity5.php';
$touched = 0;

$samples = [];
for ($i = $rebuild ? -1 : 0; $i < $rounds + 1; ++$i) {
    if ($i === $rounds && !$profile) {
        break;
    }
    if (!$rebuild || -1 === $i) {
        $rm($root.'/var/cache');
    } else {
        // what a developer does: change one description of one class
        $code = (string) file_get_contents($edited);
        $code = preg_replace("/description: '[^']*'/", "description: 'Edited ".(++$touched)."'", $code, 1, $count);
        if (1 !== $count) {
            fwrite(STDERR, "nothing to edit in $edited\n");
            exit(1);
        }
        file_put_contents($edited, $code);
        // later than the cache: resources are compared by modification time, in seconds
        touch($edited, time() + $touched);
        clearstatcache();
    }
    $cmd = [PHP_BINARY, '-d', 'memory_limit=-1', '-d', 'opcache.enable_cli=0', '-d', 'auto_prepend_file='.__DIR__.'/compile-probe.php'];
    foreach (array_filter(array_map('trim', explode(',', (string) getenv('BENCH_COMPILE_INI')))) as $ini) {
        array_push($cmd, '-d', $ini);
    }
    $childEnv = ['APP_ENV' => $env, 'APP_DEBUG' => 'dev' === $env ? '1' : '0', 'BENCH_COMPILE_OUT' => $out] + getenv();
    if ($profile && $i === $rounds) {
        // the extra last round is the profiled one and is not part of the samples
        array_push($cmd, '-d', 'extension=excimer.so');
        $childEnv['BENCH_COMPILE_PROFILE'] = $profile;
        $childEnv['BENCH_COMPILE_MEMLOG'] = preg_replace('/\.folded$/', '', $profile).'.memlog.csv';
    }
    $command = trim((string) getenv('BENCH_COMPILE_COMMAND')) ?: 'cache:warmup';
    // the cache is always built by cache:warmup first, the rounds run the measured command
    array_push($cmd, $root.'/bin/console', ...explode(' ', ($rebuild && -1 === $i) ? 'cache:warmup' : $command));
    $cmd[] = '--env='.$env;
    $process = proc_open($cmd, [1 => ['pipe', 'w'], 2 => ['pipe', 'w']], $pipes, $root, $childEnv);
    $stdout = stream_get_contents($pipes[1]);
    $stderr = stream_get_contents($pipes[2]);
    if (0 !== $code = proc_close($process)) {
        fwrite(STDERR, $stdout.$stderr);
        exit($code);
    }
    if ($i >= 0 && $i < $rounds) {
        $samples[] = json_decode((string) file_get_contents($out), true, 512, JSON_THROW_ON_ERROR);
    }
}
@unlink($out);

$median = static function (array $values): float {
    sort($values);
    $c = count($values);

    return $c % 2 ? $values[intdiv($c, 2)] : ($values[$c / 2 - 1] + $values[$c / 2]) / 2;
};

$size = static function (string $dir, ?string $pattern = null): array {
    $bytes = $files = 0;
    if (is_dir($dir)) {
        foreach (new RecursiveIteratorIterator(new RecursiveDirectoryIterator($dir, FilesystemIterator::SKIP_DOTS)) as $file) {
            if ($file->isFile() && (null === $pattern || preg_match($pattern, $file->getPathname()))) {
                $bytes += $file->getSize();
                ++$files;
            }
        }
    }

    return ['bytes' => $bytes, 'files' => $files];
};

$cacheDir = $root.'/var/cache/'.$env;
$result = ['env' => $env, 'rounds' => $rounds, 'samples' => $samples, 'median' => []];
foreach (array_keys($samples[0]) as $key) {
    $result['median'][$key] = $median(array_column($samples, $key));
}
$result['artifacts'] = [
    // everything Symfony dumped for the container (class, factories, metadata)
    'container' => $size($cacheDir, '#/(Container[^/]+/|[A-Za-z_]+Container\.)#'),
    'container_php' => $size($cacheDir, '#/Container[^/]+/.*\.php$#'),
    'type_definitions' => $size($cacheDir.'/overblog/graphql-bundle/__definitions__'),
    'cache_total' => $size($cacheDir),
];

// Fingerprint of the generated type classes: every bundle variant must produce the same schema.
$definitions = glob($cacheDir.'/overblog/graphql-bundle/__definitions__/*') ?: [];
sort($definitions);
$hash = hash_init('xxh128');
foreach ($definitions as $file) {
    hash_update($hash, basename($file)."\0".file_get_contents($file)."\0");
}
$result['definitions_hash'] = hash_final($hash);

echo json_encode($result), "\n";
