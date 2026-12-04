<?php

declare(strict_types=1);

namespace App\GraphQL;

use Overblog\GraphQLBundle\Definition\Resolver\AliasedInterface;
use Overblog\GraphQLBundle\Definition\Resolver\MutationInterface;

final class ReviewMutation implements MutationInterface, AliasedInterface
{
    public function addReview(array $input): array
    {
        return [
            'id' => 4711,
            'rating' => $input['rating'],
            'title' => $input['title'],
            'body' => $input['body'] ?? '',
            'author' => ['id' => 1, 'name' => 'Viewer', 'email' => 'viewer@example.org'],
        ];
    }

    public static function getAliases(): array
    {
        return ['addReview' => 'add_review'];
    }
}
