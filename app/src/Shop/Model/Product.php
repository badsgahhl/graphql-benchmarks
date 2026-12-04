<?php

declare(strict_types=1);

namespace App\Shop\Model;

/**
 * Read through getters by the default field resolver, as an entity would be.
 */
final class Product
{
    /**
     * @param array<string, mixed> $row
     */
    public function __construct(private readonly array $row)
    {
    }

    public function getId(): int
    {
        return $this->row['id'];
    }

    public function getSku(): string
    {
        return $this->row['sku'];
    }

    public function getName(): string
    {
        return $this->row['name'];
    }

    public function getDescription(): string
    {
        return $this->row['description'];
    }

    public function getPrice(): float
    {
        return $this->row['price_cents'] / 100;
    }

    public function getPriceCents(): int
    {
        return $this->row['price_cents'];
    }

    public function getCurrency(): string
    {
        return $this->row['currency'];
    }

    public function isInStock(): bool
    {
        return $this->row['stock'] > 0;
    }

    public function getStock(): int
    {
        return $this->row['stock'];
    }

    public function getRating(): ?float
    {
        return $this->row['rating_count'] > 0 ? (float) $this->row['rating_avg'] : null;
    }

    public function getRatingCount(): int
    {
        return $this->row['rating_count'];
    }

    public function getCategoryId(): int
    {
        return $this->row['category_id'];
    }

    public function getCreatedAt(): string
    {
        return $this->row['created_at'];
    }
}
