<?php

declare(strict_types=1);

namespace App\Model;

/** Entity-like object with getters, resolved through the bundle's default FieldResolver. */
final class Product
{
    public function __construct(
        private int $id,
        private string $sku,
        private string $name,
        private string $description,
        private float $price,
        private string $currency,
        private bool $inStock,
        private float $rating,
        private array $tags,
        private int $categoryId,
    ) {
    }

    public function getId(): int
    {
        return $this->id;
    }

    public function getSku(): string
    {
        return $this->sku;
    }

    public function getName(): string
    {
        return $this->name;
    }

    public function getDescription(): string
    {
        return $this->description;
    }

    public function getPrice(): float
    {
        return $this->price;
    }

    public function getCurrency(): string
    {
        return $this->currency;
    }

    public function isInStock(): bool
    {
        return $this->inStock;
    }

    public function getRating(): float
    {
        return $this->rating;
    }

    public function getTags(): array
    {
        return $this->tags;
    }

    public function getCategoryId(): int
    {
        return $this->categoryId;
    }
}
