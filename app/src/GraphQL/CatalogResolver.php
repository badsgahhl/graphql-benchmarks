<?php

declare(strict_types=1);

namespace App\GraphQL;

use App\Model\Product;
use Overblog\GraphQLBundle\Definition\ArgumentInterface;
use Overblog\GraphQLBundle\Definition\Resolver\AliasedInterface;
use Overblog\GraphQLBundle\Definition\Resolver\QueryInterface;

/**
 * Deterministic in-memory data. No I/O, so the benchmark isolates bundle + graphql-php overhead.
 */
final class CatalogResolver implements QueryInterface, AliasedInterface
{
    public function ping(): string
    {
        return 'pong';
    }

    public function product(string $id): Product
    {
        return $this->makeProduct((int) $id);
    }

    /** @return Product[] */
    public function products(ArgumentInterface $args): array
    {
        $out = [];
        for ($i = 1, $n = (int) $args['first']; $i <= $n; ++$i) {
            $out[] = $this->makeProduct($i);
        }

        return $out;
    }

    public function category(Product $product): array
    {
        $id = $product->getCategoryId();

        return ['id' => $id, 'name' => 'Category '.$id, 'slug' => 'category-'.$id];
    }

    public function variants(Product $product): array
    {
        $out = [];
        for ($i = 1; $i <= 3; ++$i) {
            $out[] = [
                'id' => $product->getId() * 10 + $i,
                'sku' => $product->getSku().'-V'.$i,
                'price' => $product->getPrice() + $i,
                'stock' => $i * 7,
                'attributes' => [
                    ['name' => 'color', 'value' => 'c'.$i],
                    ['name' => 'size', 'value' => 's'.$i],
                ],
            ];
        }

        return $out;
    }

    public function reviews(Product $product, int $first): array
    {
        $out = [];
        for ($i = 1; $i <= $first; ++$i) {
            $out[] = [
                'id' => $product->getId() * 100 + $i,
                'rating' => 1 + ($i % 5),
                'title' => 'Review '.$i,
                'body' => 'Lorem ipsum dolor sit amet, consectetur adipiscing elit.',
                'author' => ['id' => $i, 'name' => 'User '.$i, 'email' => 'user'.$i.'@example.org'],
            ];
        }

        return $out;
    }

    public function boom(): string
    {
        throw new \RuntimeException('resolver failure');
    }

    public function viewer(): array
    {
        return ['id' => 1, 'name' => 'Viewer', 'email' => 'viewer@example.org'];
    }

    public static function getAliases(): array
    {
        return [
            'ping' => 'ping',
            'product' => 'product',
            'products' => 'products',
            'category' => 'product_category',
            'variants' => 'product_variants',
            'reviews' => 'product_reviews',
            'viewer' => 'viewer',
            'boom' => 'boom',
        ];
    }

    private function makeProduct(int $id): Product
    {
        return new Product(
            $id,
            'SKU-'.$id,
            'Product '.$id,
            'Description of product '.$id.' with some more text to serialize.',
            9.99 + $id,
            'EUR',
            0 === $id % 2,
            4.5,
            ['tag-a', 'tag-b', 'tag-'.$id],
            1 + $id % 7,
        );
    }
}
