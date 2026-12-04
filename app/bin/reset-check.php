<?php

// Checks that the shop services carry nothing from one request to the next when the kernel is kept.
// The loaders, the category tree and the I/O counters are caches of one request: the services resetter
// empties them, which is what Kernel::boot() calls before the next request of a long-running runtime.
// PHP-FPM, which the benchmarks use, never gets there.
//
//   BENCH_SCHEMA=shop php bin/reset-check.php     (needs MariaDB and Memcached, see docker-compose.yml)

use App\Kernel;
use App\Shop\IoStats;
use App\Shop\ShopRepository;
use GraphQL\Deferred;

require dirname(__DIR__).'/vendor/autoload.php';

$kernel = new Kernel('prod', false);
$kernel->boot();
$container = $kernel->getContainer();
/** @var ShopRepository $repository */
$repository = $container->get(ShopRepository::class);
$resetter = $container->get('services_resetter');

// what a request does: a few loaders and the category tree; returns the round trips so far and the values
$work = static function () use ($repository): array {
    $values = [];
    foreach ([$repository->product(1), $repository->product(2), $repository->customer(7), $repository->reviews(1, 5), $repository->orderItems(1)] as $deferred) {
        $deferred->then(static function ($value) use (&$values): void {
            $values[] = $value;
        });
    }
    Deferred::runQueue();
    $values[] = $repository->categories();

    return [IoStats::$calls, md5(serialize($values))];
};

$failed = 0;
$check = static function (string $what, bool $ok) use (&$failed): void {
    echo ($ok ? 'ok    ' : 'FAILED'), ' ', $what, "\n";
    $failed += (int) !$ok;
};

// fills Memcached, so that the round trips of the following passes are comparable
$work();
$resetter->reset();
$check('the I/O counters start at zero after a reset', 0 === IoStats::$calls && 0 === IoStats::$ns);

[$calls, $digest] = $work();
$check(sprintf('a request loads from the backends (%d round trips)', $calls), $calls > 0);

[$callsAgain, $digestAgain] = $work();
$check('the same work in the same request is answered by the loaders (no further round trip)', $callsAgain === $calls && $digestAgain === $digest);

$resetter->reset();
$check('the I/O counters start at zero after a reset', 0 === IoStats::$calls);

[$callsNext, $digestNext] = $work();
$check(sprintf('the next request loads everything again (%d round trips) and gets the same values', $callsNext), $callsNext === $calls && $digestNext === $digest);

exit($failed ? 1 : 0);
