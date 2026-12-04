<?php

declare(strict_types=1);

namespace App\Shop\Model;

final class Order
{
    public function __construct(
        public readonly int $id,
        public readonly int $customerId,
        public readonly string $status,
        public readonly int $totalCents,
        public readonly string $createdAt,
    ) {
    }

    public function getTotal(): float
    {
        return $this->totalCents / 100;
    }

    public function getNumber(): string
    {
        return sprintf('ORD-%08d', $this->id);
    }
}
