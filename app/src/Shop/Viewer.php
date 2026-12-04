<?php

declare(strict_types=1);

namespace App\Shop;

use Symfony\Component\HttpFoundation\RequestStack;

/**
 * The customer a request is made for: the X-Customer-Id header stands in for a session or a token.
 */
final class Viewer
{
    public function __construct(private readonly RequestStack $requestStack)
    {
    }

    public function customerId(): ?int
    {
        $id = $this->requestStack->getMainRequest()?->headers->get('X-Customer-Id');

        return null !== $id && ctype_digit($id) ? (int) $id : null;
    }

    public function isCustomer(int|string $id): bool
    {
        return null !== $this->customerId() && $this->customerId() === (int) $id;
    }
}
