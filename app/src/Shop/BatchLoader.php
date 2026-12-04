<?php

declare(strict_types=1);

namespace App\Shop;

use Closure;
use GraphQL\Deferred;

/**
 * Collects the keys asked for while a level of the query is resolved and loads them with one
 * statement (what a DataLoader does), instead of one statement per parent object.
 */
final class BatchLoader
{
    /** @var array<int|string, true> */
    private array $queue = [];

    /** @var array<int|string, mixed> */
    private array $loaded = [];

    /**
     * @param Closure(list<int|string>): array<int|string, mixed> $fetch keys => values indexed by key
     * @param mixed                                               $default value of a key the fetch did not return
     */
    public function __construct(private readonly Closure $fetch, private readonly mixed $default = null)
    {
    }

    public function load(int|string $key): Deferred
    {
        if (!array_key_exists($key, $this->loaded)) {
            $this->queue[$key] = true;
        }

        return new Deferred(function () use ($key) {
            if ([] !== $this->queue) {
                $keys = array_keys($this->queue);
                $this->queue = [];
                $this->loaded += ($this->fetch)($keys) + array_fill_keys($keys, $this->default);
            }

            return $this->loaded[$key] ?? $this->default;
        });
    }

    public function prime(int|string $key, mixed $value): void
    {
        $this->loaded[$key] = $value;
        unset($this->queue[$key]);
    }

    /**
     * Forgets everything: what was loaded for one request must not answer the next one.
     */
    public function clear(): void
    {
        $this->queue = [];
        $this->loaded = [];
    }
}
