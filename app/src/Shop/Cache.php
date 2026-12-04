<?php

declare(strict_types=1);

namespace App\Shop;

use Memcached;

/**
 * Read-through cache on Memcached, with a persistent connection per FPM worker.
 */
final class Cache
{
    private ?Memcached $memcached = null;

    public function __construct(
        private readonly string $host,
        private readonly int $port,
        private readonly string $prefix = 'shop:',
    ) {
    }

    /**
     * @template T
     *
     * @param callable(): T $compute
     *
     * @return T
     */
    public function get(string $key, int $ttl, callable $compute): mixed
    {
        $memcached = $this->memcached();

        $t0 = hrtime(true);
        $value = $memcached->get($this->prefix.$key);
        $found = Memcached::RES_SUCCESS === $memcached->getResultCode();
        IoStats::$ns += hrtime(true) - $t0;
        ++IoStats::$calls;

        if ($found) {
            return $value;
        }

        $value = $compute();

        $t0 = hrtime(true);
        $memcached->set($this->prefix.$key, $value, $ttl);
        IoStats::$ns += hrtime(true) - $t0;
        ++IoStats::$calls;

        return $value;
    }

    public function delete(string $key): void
    {
        $t0 = hrtime(true);
        $this->memcached()->delete($this->prefix.$key);
        IoStats::$ns += hrtime(true) - $t0;
        ++IoStats::$calls;
    }

    private function memcached(): Memcached
    {
        if (null === $this->memcached) {
            // persistent: the connection survives the request and is reused by the same worker
            $memcached = new Memcached('bench-shop');
            if ([] === $memcached->getServerList()) {
                $memcached->setOptions([
                    Memcached::OPT_BINARY_PROTOCOL => true,
                    Memcached::OPT_TCP_NODELAY => true,
                    Memcached::OPT_CONNECT_TIMEOUT => 200,
                ]);
                $memcached->addServer($this->host, $this->port);
            }
            $this->memcached = $memcached;
        }

        return $this->memcached;
    }
}
