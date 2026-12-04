<?php

use App\Kernel;
use Symfony\Component\HttpFoundation\Request;

// Benchmark instrumentation: in-process wall/CPU time and peak heap of this request.
$benchT0 = hrtime(true);
$benchRu0 = getrusage();

require dirname(__DIR__).'/vendor/autoload.php';

$kernel = new Kernel($_SERVER['APP_ENV'] ?? 'prod', (bool) ($_SERVER['APP_DEBUG'] ?? false));
$request = Request::createFromGlobals();
$response = $kernel->handle($request);

$benchRu1 = getrusage();
$response->headers->set('X-Bench-Time-Us', (string) intdiv(hrtime(true) - $benchT0, 1000));
$response->headers->set('X-Bench-Cpu-Us', (string) (
    ($benchRu1['ru_utime.tv_sec'] - $benchRu0['ru_utime.tv_sec']) * 1000000 + $benchRu1['ru_utime.tv_usec'] - $benchRu0['ru_utime.tv_usec']
    + ($benchRu1['ru_stime.tv_sec'] - $benchRu0['ru_stime.tv_sec']) * 1000000 + $benchRu1['ru_stime.tv_usec'] - $benchRu0['ru_stime.tv_usec']
));
$response->headers->set('X-Bench-Peak-Mem', (string) memory_get_peak_usage(false));
if (class_exists(App\Shop\IoStats::class, false)) {
    // shop scenarios: time spent waiting for MariaDB and Memcached, and the number of round trips
    $response->headers->set('X-Bench-Io-Us', (string) intdiv(App\Shop\IoStats::$ns, 1000));
    $response->headers->set('X-Bench-Io-Calls', (string) App\Shop\IoStats::$calls);
}

$response->send();
$kernel->terminate($request, $response);
