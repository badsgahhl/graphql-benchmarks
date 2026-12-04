<?php

declare(strict_types=1);

namespace App\Shop;

/**
 * Time spent waiting for MariaDB and Memcached in the current request (benchmark instrumentation).
 */
final class IoStats
{
    public static int $ns = 0;
    public static int $calls = 0;
}
