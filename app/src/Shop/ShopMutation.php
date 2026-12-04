<?php

declare(strict_types=1);

namespace App\Shop;

use App\Shop\Model\Order;
use GraphQL\Error\UserError;
use Overblog\GraphQLBundle\Definition\Resolver\AliasedInterface;
use Overblog\GraphQLBundle\Definition\Resolver\MutationInterface;

/**
 * Write side of the shop: the cart (Memcached) and the checkout (a transaction in MariaDB).
 */
final class ShopMutation implements MutationInterface, AliasedInterface
{
    public function __construct(private readonly ShopRepository $repository, private readonly Viewer $viewer)
    {
    }

    public function addToCart(string $productId, int $quantity): array
    {
        return ShopResolver::cartView($this->repository->addToCart($this->customerId(), (int) $productId, max(1, $quantity)));
    }

    /**
     * @param array{lines: list<array{productId: string, quantity: int}>} $input
     */
    public function placeOrder(array $input): Order
    {
        $lines = [];
        foreach ($input['lines'] as $line) {
            $lines[] = ['productId' => (int) $line['productId'], 'quantity' => (int) $line['quantity']];
        }

        try {
            return $this->repository->placeOrder($this->customerId(), $lines);
        } catch (\InvalidArgumentException $e) {
            throw new UserError($e->getMessage());
        }
    }

    public static function getAliases(): array
    {
        return ['addToCart' => 'shop_add_to_cart', 'placeOrder' => 'shop_place_order'];
    }

    private function customerId(): int
    {
        return $this->viewer->customerId() ?? throw new UserError('Not signed in.');
    }
}
