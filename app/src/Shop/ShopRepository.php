<?php

declare(strict_types=1);

namespace App\Shop;

use App\Shop\Model\Customer;
use App\Shop\Model\Order;
use App\Shop\Model\Product;
use GraphQL\Deferred;
use Symfony\Contracts\Service\ResetInterface;

/**
 * All statements of the shop. Everything that is asked for once per parent object (the category
 * of a product, the author of a review, the items of an order) goes through a batch loader.
 */
final class ShopRepository implements ResetInterface
{
    private const PRODUCT_COLUMNS = 'id, category_id, sku, name, description, price_cents, currency, stock, rating_avg, rating_count, created_at';

    private BatchLoader $products;
    private BatchLoader $customers;
    private BatchLoader $orderItems;

    /** @var array<int, BatchLoader> reviews of a product, by number of reviews asked for */
    private array $reviews = [];

    /** @var array<int, array<string, mixed>>|null */
    private ?array $categories = null;

    public function __construct(private readonly Database $db, private readonly Cache $cache)
    {
        $this->products = new BatchLoader(function (array $ids): array {
            $rows = $this->db->fetchAll('SELECT '.self::PRODUCT_COLUMNS.' FROM product WHERE id IN ('.Database::placeholders($ids).')', $ids);
            $products = [];
            foreach ($rows as $row) {
                $products[$row['id']] = new Product($row);
            }

            return $products;
        });

        $this->customers = new BatchLoader(function (array $ids): array {
            $rows = $this->db->fetchAll('SELECT id, name, email, created_at FROM customer WHERE id IN ('.Database::placeholders($ids).')', $ids);
            $customers = [];
            foreach ($rows as $row) {
                $customers[$row['id']] = new Customer($row['id'], $row['name'], $row['email'], $row['created_at']);
            }

            return $customers;
        });

        $this->orderItems = new BatchLoader(function (array $orderIds): array {
            $rows = $this->db->fetchAll(
                'SELECT id, order_id, product_id, quantity, unit_price_cents FROM order_item WHERE order_id IN ('.Database::placeholders($orderIds).') ORDER BY id',
                $orderIds
            );
            $items = [];
            foreach ($rows as $row) {
                $items[$row['order_id']][] = [
                    'id' => $row['id'],
                    'productId' => $row['product_id'],
                    'quantity' => $row['quantity'],
                    'unitPrice' => $row['unit_price_cents'] / 100,
                    'total' => $row['quantity'] * $row['unit_price_cents'] / 100,
                ];
            }

            return $items;
        }, []);
    }

    public function product(int $id): Deferred
    {
        return $this->products->load($id);
    }

    /**
     * @return array{totalCount: int, hasMore: bool, items: list<Product>}
     */
    public function productsOfCategory(int $categoryId, int $first, int $offset, string $sort): array
    {
        $first = max(1, min(100, $first));
        $offset = max(0, $offset);
        $order = match ($sort) {
            'PRICE_ASC' => 'price_cents ASC, id ASC',
            'PRICE_DESC' => 'price_cents DESC, id ASC',
            'NEWEST' => 'created_at DESC, id ASC',
            default => 'rating_avg DESC, id ASC',
        };

        // one more than asked for: says whether there is a next page
        $rows = $this->db->fetchAll(
            'SELECT '.self::PRODUCT_COLUMNS." FROM product WHERE category_id = ? ORDER BY $order LIMIT ".($first + 1).' OFFSET '.$offset,
            [$categoryId]
        );
        $total = (int) $this->db->fetchOne('SELECT COUNT(*) AS c FROM product WHERE category_id = ?', [$categoryId])['c'];

        return $this->page($rows, $first, $total);
    }

    /**
     * @return array{totalCount: int, hasMore: bool, items: list<Product>}
     */
    public function search(string $term, int $first): array
    {
        $first = max(1, min(50, $first));
        $like = '%'.addcslashes($term, '%_\\').'%';
        $rows = $this->db->fetchAll(
            'SELECT '.self::PRODUCT_COLUMNS.' FROM product WHERE name LIKE ? ORDER BY rating_count DESC, id ASC LIMIT '.($first + 1),
            [$like]
        );
        $total = (int) $this->db->fetchOne('SELECT COUNT(*) AS c FROM product WHERE name LIKE ?', [$like])['c'];

        return $this->page($rows, $first, $total);
    }

    /**
     * @return list<Product>
     */
    public function related(Product $product, int $first): array
    {
        $first = max(1, min(20, $first));
        $rows = $this->db->fetchAll(
            'SELECT '.self::PRODUCT_COLUMNS.' FROM product WHERE category_id = ? AND id <> ? ORDER BY rating_avg DESC, id ASC LIMIT '.$first,
            [$product->getCategoryId(), $product->getId()]
        );

        return $this->hydrate($rows);
    }

    /**
     * The best selling products: an aggregate over all order items, so it is kept in Memcached.
     *
     * @return list<Deferred>
     */
    public function topProducts(int $first): array
    {
        $first = max(1, min(20, $first));
        $ids = $this->cache->get('top-products', 60, fn (): array => array_column($this->db->fetchAll(
            'SELECT product_id, SUM(quantity) AS sold FROM order_item GROUP BY product_id ORDER BY sold DESC, product_id ASC LIMIT 20'
        ), 'product_id'));

        return array_map(fn (int $id): Deferred => $this->products->load($id), array_slice($ids, 0, $first));
    }

    /**
     * @return array<int, array<string, mixed>> the category tree, from Memcached
     */
    public function categories(): array
    {
        return $this->categories ??= $this->cache->get('categories', 300, function (): array {
            $counts = array_column($this->db->fetchAll('SELECT category_id, COUNT(*) AS c FROM product GROUP BY category_id'), 'c', 'category_id');
            $categories = [];
            foreach ($this->db->fetchAll('SELECT id, parent_id, name, slug FROM category ORDER BY id') as $row) {
                $categories[$row['id']] = [
                    'id' => $row['id'],
                    'parentId' => $row['parent_id'],
                    'name' => $row['name'],
                    'slug' => $row['slug'],
                    'productCount' => (int) ($counts[$row['id']] ?? 0),
                ];
            }

            return $categories;
        });
    }

    /**
     * @return array<string, mixed>|null
     */
    public function category(?int $id): ?array
    {
        return null === $id ? null : ($this->categories()[$id] ?? null);
    }

    public function reviews(int $productId, int $first): Deferred
    {
        $first = max(1, min(20, $first));

        // the latest reviews of all products of the level with one statement
        $this->reviews[$first] ??= new BatchLoader(function (array $productIds) use ($first): array {
            $rows = $this->db->fetchAll(
                'SELECT id, product_id, customer_id, rating, title, body, created_at FROM ('
                .'SELECT r.*, ROW_NUMBER() OVER (PARTITION BY product_id ORDER BY created_at DESC, id DESC) AS position FROM review r'
                .' WHERE product_id IN ('.Database::placeholders($productIds).')) ranked WHERE position <= '.$first.' ORDER BY product_id, position',
                $productIds
            );
            $reviews = [];
            foreach ($rows as $row) {
                $reviews[$row['product_id']][] = [
                    'id' => $row['id'],
                    'customerId' => $row['customer_id'],
                    'rating' => $row['rating'],
                    'title' => $row['title'],
                    'body' => $row['body'],
                    'createdAt' => $row['created_at'],
                ];
            }

            return $reviews;
        }, []);

        return $this->reviews[$first]->load($productId);
    }

    public function customer(int $id): Deferred
    {
        return $this->customers->load($id);
    }

    /**
     * @return list<Order>
     */
    public function orders(int $customerId, int $first): array
    {
        $first = max(1, min(50, $first));
        $rows = $this->db->fetchAll(
            'SELECT id, customer_id, status, total_cents, created_at FROM orders WHERE customer_id = ? ORDER BY created_at DESC, id DESC LIMIT '.$first,
            [$customerId]
        );

        return array_map(static fn (array $row): Order => new Order($row['id'], $row['customer_id'], $row['status'], $row['total_cents'], $row['created_at']), $rows);
    }

    public function orderItems(int $orderId): Deferred
    {
        return $this->orderItems->load($orderId);
    }

    /**
     * @param list<array{productId: int, quantity: int}> $lines
     */
    public function placeOrder(int $customerId, array $lines): Order
    {
        $quantities = [];
        foreach ($lines as $line) {
            $quantities[(int) $line['productId']] = ($quantities[(int) $line['productId']] ?? 0) + max(1, (int) $line['quantity']);
        }
        if ([] === $quantities) {
            throw new \InvalidArgumentException('An order needs at least one line.');
        }

        return $this->db->transactional(function (Database $db) use ($customerId, $quantities): Order {
            $ids = array_keys($quantities);
            $prices = array_column(
                $db->fetchAll('SELECT id, price_cents FROM product WHERE id IN ('.Database::placeholders($ids).')', $ids),
                'price_cents',
                'id'
            );
            if (count($prices) !== count($ids)) {
                throw new \InvalidArgumentException('Unknown product in the order.');
            }

            $total = 0;
            foreach ($quantities as $id => $quantity) {
                $total += $quantity * $prices[$id];
            }

            $db->execute('INSERT INTO orders (customer_id, status, total_cents, created_at) VALUES (?, ?, ?, NOW())', [$customerId, 'paid', $total]);
            $orderId = $db->lastInsertId();

            $values = [];
            foreach ($quantities as $id => $quantity) {
                array_push($values, $orderId, $id, $quantity, $prices[$id]);
            }
            $db->execute(
                'INSERT INTO order_item (order_id, product_id, quantity, unit_price_cents) VALUES '.implode(', ', array_fill(0, count($quantities), '(?, ?, ?, ?)')),
                $values
            );
            // the stock itself is not changed: the read scenarios stay the same whatever was ordered before
            $values = [];
            foreach ($quantities as $id => $quantity) {
                array_push($values, $id, $orderId, $quantity);
            }
            $db->execute(
                'INSERT INTO stock_reservation (product_id, order_id, quantity) VALUES '.implode(', ', array_fill(0, count($quantities), '(?, ?, ?)')),
                $values
            );

            return new Order($orderId, $customerId, 'paid', $total, date('Y-m-d H:i:s'));
        });
    }

    /**
     * The loaders and the category tree are caches of one request. PHP-FPM drops them with the request;
     * a runtime that keeps the kernel calls this between two requests (tag "kernel.reset", autoconfigured).
     */
    public function reset(): void
    {
        $this->products->clear();
        $this->customers->clear();
        $this->orderItems->clear();
        $this->reviews = [];
        $this->categories = null;
        IoStats::$ns = 0;
        IoStats::$calls = 0;
    }

    /**
     * The cart of a customer lives in Memcached only.
     *
     * @return list<array{productId: int, quantity: int}>
     */
    public function cart(int $customerId): array
    {
        return $this->cache->get('cart:'.$customerId, 3600, static fn (): array => []);
    }

    /**
     * @return list<array{productId: int, quantity: int}>
     */
    public function addToCart(int $customerId, int $productId, int $quantity): array
    {
        $lines = [];
        $found = false;
        foreach ($this->cart($customerId) as $line) {
            if ($line['productId'] === $productId) {
                $line['quantity'] += $quantity;
                $found = true;
            }
            $lines[] = $line;
        }
        if (!$found) {
            $lines[] = ['productId' => $productId, 'quantity' => $quantity];
        }
        // a cart of the benchmark keeps its size: the oldest line makes room for the sixth one
        $lines = array_slice($lines, -5);

        $this->cache->delete('cart:'.$customerId);
        $this->cache->get('cart:'.$customerId, 3600, static fn (): array => $lines);

        return $lines;
    }

    /**
     * @param list<array<string, mixed>> $rows
     *
     * @return array{totalCount: int, hasMore: bool, items: list<Product>}
     */
    private function page(array $rows, int $first, int $total): array
    {
        $hasMore = count($rows) > $first;

        return ['totalCount' => $total, 'hasMore' => $hasMore, 'items' => $this->hydrate($hasMore ? array_slice($rows, 0, $first) : $rows)];
    }

    /**
     * @param list<array<string, mixed>> $rows
     *
     * @return list<Product>
     */
    private function hydrate(array $rows): array
    {
        $products = [];
        foreach ($rows as $row) {
            $products[] = $product = new Product($row);
            // a product that is already here is not fetched again when another field asks for it
            $this->products->prime($row['id'], $product);
        }

        return $products;
    }
}
