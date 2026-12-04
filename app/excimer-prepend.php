<?php

// Sampling profiler for FPM (enabled with BENCH_EXCIMER=1). Appends collapsed stacks per request.
if (extension_loaded('excimer')) {
    $benchProfiler = new ExcimerProfiler();
    $benchProfiler->setPeriod(0.00005);
    $benchProfiler->setEventType(EXCIMER_CPU);
    $benchProfiler->start();
    register_shutdown_function(static function () use ($benchProfiler): void {
        $benchProfiler->stop();
        file_put_contents(
            '/var/log/bench/excimer-'.getenv('BENCH_VARIANT').'.folded',
            $benchProfiler->getLog()->formatCollapsed(),
            FILE_APPEND | LOCK_EX
        );
    });
}
