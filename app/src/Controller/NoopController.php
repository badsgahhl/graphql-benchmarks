<?php

declare(strict_types=1);

namespace App\Controller;

use Symfony\Component\HttpFoundation\JsonResponse;

/** Framework floor: same kernel, no GraphQL execution. */
final class NoopController
{
    public function __invoke(): JsonResponse
    {
        return new JsonResponse(['data' => ['ping' => 'pong']]);
    }
}
