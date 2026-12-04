<?php

declare(strict_types=1);

namespace App\Shop;

use App\Shop\Model\Customer;
use App\Shop\Model\Order;
use App\Shop\Model\Product;
use GraphQL\Deferred;
use Overblog\GraphQLBundle\Definition\ArgumentInterface;
use Overblog\GraphQLBundle\Definition\Resolver\AliasedInterface;
use Overblog\GraphQLBundle\Definition\Resolver\QueryInterface;

/**
 * Query side of the shop: products, categories, reviews, customers and their orders.
 */
final class ShopResolver implements QueryInterface, AliasedInterface
{
    public function __construct(private readonly ShopRepository $repository, private readonly Viewer $viewer)
    {
    }

    public function product(string $id): Deferred
    {
        return $this->repository->product((int) $id);
    }

    public function products(ArgumentInterface $args): array
    {
        return $this->repository->productsOfCategory((int) $args['categoryId'], (int) $args['first'], (int) $args['offset'], (string) $args['sort']);
    }

    public function search(string $term, int $first): array
    {
        return $this->repository->search($term, $first);
    }

    public function topProducts(int $first): array
    {
        return $this->repository->topProducts($first);
    }

    public function categories(): array
    {
        return array_values($this->repository->categories());
    }

    public function category(?int $id): ?array
    {
        return $this->repository->category($id);
    }

    public function productReviews(Product $product, int $first): Deferred
    {
        return $this->repository->reviews($product->getId(), $first);
    }

    public function related(Product $product, int $first): array
    {
        return $this->repository->related($product, $first);
    }

    public function customer(int $id): Deferred
    {
        return $this->repository->customer($id);
    }

    public function me(): ?Deferred
    {
        $id = $this->viewer->customerId();

        return null === $id ? null : $this->repository->customer($id);
    }

    public function orders(Customer $customer, int $first): array
    {
        return $this->repository->orders($customer->getId(), $first);
    }

    public function orderItems(Order $order): Deferred
    {
        return $this->repository->orderItems($order->id);
    }

    public function cart(Customer $customer): array
    {
        return self::cartView($this->repository->cart($customer->getId()));
    }

    public function cartLineProduct(int $productId): Deferred
    {
        return $this->repository->product($productId);
    }

    /**
     * @param list<array{productId: int, quantity: int}> $lines
     */
    public static function cartView(array $lines): array
    {
        return ['lines' => $lines, 'lineCount' => count($lines), 'quantity' => array_sum(array_column($lines, 'quantity'))];
    }

    public static function getAliases(): array
    {
        return [
            'product' => 'shop_product',
            'products' => 'shop_products',
            'search' => 'shop_search',
            'topProducts' => 'shop_top_products',
            'categories' => 'shop_categories',
            'category' => 'shop_category',
            'productReviews' => 'shop_product_reviews',
            'related' => 'shop_related',
            'customer' => 'shop_customer',
            'me' => 'shop_me',
            'orders' => 'shop_orders',
            'orderItems' => 'shop_order_items',
            'cart' => 'shop_cart',
            'cartLineProduct' => 'shop_cart_line_product',
        ];
    }
}
