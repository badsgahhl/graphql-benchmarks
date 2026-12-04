<?php

// auto_prepend_file for compile benchmarks: reports what the PHP process itself knows at shutdown
// and, with BENCH_COMPILE_PROFILE set, records an excimer profile (collapsed stacks).
$benchProbeStart = hrtime(true);

if (($benchProfile = getenv('BENCH_COMPILE_PROFILE')) && extension_loaded('excimer')) {
    $benchProfiler = new ExcimerProfiler();
    $benchProfiler->setPeriod(0.001);
    $benchProfiler->setEventType(EXCIMER_REAL);
    $benchProfiler->start();
}

// BENCH_COMPILE_MEMLOG: memory timeline (ms, heap bytes, phase) sampled every 10 ms, to see where the peak builds up.
if (($benchMemlog = getenv('BENCH_COMPILE_MEMLOG')) && extension_loaded('excimer')) {
    $benchMemlogHandle = fopen($benchMemlog, 'w');
    $benchPhases = [
        'ConfigParserPass::getConfigs' => 'parse attributes',
        'ConfigParserPass::processConfiguration' => 'process types config',
        'TypeGeneratorPass' => 'type generator pass',
        'PhpDumper' => 'dump container',
        'Compiler::compile' => 'other compiler passes',
        'CompileCacheWarmer' => 'generate types',
        'CacheWarmerAggregate' => 'other warmers',
        'Kernel::buildContainer' => 'load configuration',
        'Kernel::initializeContainer' => 'container (other)',
    ];
    $benchTimer = new ExcimerTimer();
    $benchTimer->setPeriod(0.01);
    $benchTimer->setCallback(static function () use ($benchMemlogHandle, $benchPhases, $benchProbeStart): void {
        $phase = 'other';
        $stack = [];
        foreach (debug_backtrace(DEBUG_BACKTRACE_IGNORE_ARGS) as $frame) {
            $stack[] = ($frame['class'] ?? '').'::'.($frame['function'] ?? '');
        }
        $stack = implode(';', $stack);
        foreach ($benchPhases as $needle => $name) {
            if (str_contains($stack, $needle)) {
                $phase = $name;
                break;
            }
        }
        // name the compiler pass, to see which one holds memory
        if ('other compiler passes' === $phase && preg_match('/([A-Za-z0-9_]+Pass)::process(?!.*Pass::process)/', $stack, $m)) {
            $phase = 'pass '.$m[1];
        }
        fprintf($benchMemlogHandle, "%d,%d,%s\n", (hrtime(true) - $benchProbeStart) / 1e6, memory_get_usage(), $phase);
    });
    $benchTimer->start();
}

register_shutdown_function(static function () use ($benchProbeStart, $benchProfile): void {
    if ($benchProfile && isset($GLOBALS['benchProfiler'])) {
        $GLOBALS['benchProfiler']->stop();
        file_put_contents($benchProfile, $GLOBALS['benchProfiler']->getLog()->formatCollapsed());
    }
    $rss = 0;
    if (preg_match('/^VmHWM:\s+(\d+) kB/m', (string) @file_get_contents('/proc/self/status'), $m)) {
        $rss = (int) $m[1] * 1024;
    }
    $usage = getrusage();
    file_put_contents((string) getenv('BENCH_COMPILE_OUT'), json_encode([
        'wall_ms' => (hrtime(true) - $benchProbeStart) / 1e6,
        'cpu_ms' => ($usage['ru_utime.tv_sec'] + $usage['ru_stime.tv_sec']) * 1e3 + ($usage['ru_utime.tv_usec'] + $usage['ru_stime.tv_usec']) / 1e3,
        'heap_peak' => memory_get_peak_usage(false),
        'heap_peak_real' => memory_get_peak_usage(true),
        'rss_peak' => $rss,
    ]));
});
