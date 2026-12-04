-- Schema and deterministic data of the "shop" scenarios (BENCH_SCHEMA=shop).
-- Generated with the SEQUENCE engine of MariaDB, so the data is the same on every start.
CREATE TABLE category (
    id INT UNSIGNED NOT NULL PRIMARY KEY,
    parent_id INT UNSIGNED NULL,
    name VARCHAR(80) NOT NULL,
    slug VARCHAR(80) NOT NULL,
    KEY idx_parent (parent_id)
) ENGINE=InnoDB;

CREATE TABLE product (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    category_id INT UNSIGNED NOT NULL,
    sku VARCHAR(32) NOT NULL,
    name VARCHAR(160) NOT NULL,
    description TEXT NOT NULL,
    price_cents INT UNSIGNED NOT NULL,
    currency CHAR(3) NOT NULL DEFAULT 'EUR',
    stock INT NOT NULL,
    rating_avg DECIMAL(3,2) NOT NULL DEFAULT 0,
    rating_count INT UNSIGNED NOT NULL DEFAULT 0,
    created_at DATETIME NOT NULL,
    UNIQUE KEY uniq_sku (sku),
    KEY idx_category_price (category_id, price_cents),
    KEY idx_category_rating (category_id, rating_avg),
    KEY idx_name (name)
) ENGINE=InnoDB;

CREATE TABLE customer (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    email VARCHAR(160) NOT NULL,
    name VARCHAR(120) NOT NULL,
    created_at DATETIME NOT NULL,
    UNIQUE KEY uniq_email (email)
) ENGINE=InnoDB;

CREATE TABLE review (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    product_id INT UNSIGNED NOT NULL,
    customer_id INT UNSIGNED NOT NULL,
    rating TINYINT UNSIGNED NOT NULL,
    title VARCHAR(160) NOT NULL,
    body TEXT NOT NULL,
    created_at DATETIME NOT NULL,
    KEY idx_product_created (product_id, created_at)
) ENGINE=InnoDB;

CREATE TABLE orders (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    customer_id INT UNSIGNED NOT NULL,
    status VARCHAR(16) NOT NULL,
    total_cents INT UNSIGNED NOT NULL,
    created_at DATETIME NOT NULL,
    KEY idx_customer_created (customer_id, created_at)
) ENGINE=InnoDB;

CREATE TABLE order_item (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    order_id INT UNSIGNED NOT NULL,
    product_id INT UNSIGNED NOT NULL,
    quantity SMALLINT UNSIGNED NOT NULL,
    unit_price_cents INT UNSIGNED NOT NULL,
    KEY idx_order (order_id),
    KEY idx_product (product_id)
) ENGINE=InnoDB;

-- what an order reserves: the write scenarios insert here instead of changing product.stock
CREATE TABLE stock_reservation (
    id INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
    product_id INT UNSIGNED NOT NULL,
    order_id INT UNSIGNED NOT NULL,
    quantity SMALLINT UNSIGNED NOT NULL,
    KEY idx_product (product_id)
) ENGINE=InnoDB;

-- 60 categories: 10 roots with 5 children each
INSERT INTO category (id, parent_id, name, slug)
SELECT seq, IF(seq <= 10, NULL, 1 + (seq - 11) DIV 5), CONCAT('Category ', seq), CONCAT('category-', seq)
FROM seq_1_to_60;

-- 5000 products
INSERT INTO product (id, category_id, sku, name, description, price_cents, stock, created_at)
SELECT seq,
       11 + (seq * 7) MOD 50,
       CONCAT('SKU-', LPAD(seq, 6, '0')),
       CONCAT(ELT(1 + seq MOD 10, 'Aluminium', 'Carbon', 'Steel', 'Wooden', 'Leather', 'Cotton', 'Ceramic', 'Glass', 'Rubber', 'Titanium'), ' ',
              ELT(1 + (seq DIV 10) MOD 10, 'case', 'bracket', 'cable', 'panel', 'frame', 'handle', 'cover', 'adapter', 'mount', 'sensor'), ' ', seq),
       CONCAT('Description of product ', seq, '. ', REPEAT('Lorem ipsum dolor sit amet, consectetur adipiscing elit. ', 4)),
       499 + (seq * 37) MOD 20000,
       (seq * 13) MOD 120,
       TIMESTAMPADD(MINUTE, seq * 17, '2024-01-01 00:00:00')
FROM seq_1_to_5000;

-- 2000 customers
INSERT INTO customer (id, email, name, created_at)
SELECT seq, CONCAT('customer', seq, '@example.org'), CONCAT('Customer ', seq), TIMESTAMPADD(HOUR, seq, '2023-01-01 00:00:00')
FROM seq_1_to_2000;

-- 30000 reviews, more of them on the popular (low id) products
INSERT INTO review (id, product_id, customer_id, rating, title, body, created_at)
SELECT seq,
       1 + (seq * seq) MOD 5000 DIV (1 + seq MOD 4),
       1 + (seq * 31) MOD 2000,
       1 + (seq * 7) MOD 5,
       CONCAT('Review ', seq),
       REPEAT('Works as described, would buy again. ', 1 + seq MOD 3),
       TIMESTAMPADD(MINUTE, seq * 11, '2024-03-01 00:00:00')
FROM seq_1_to_30000;

UPDATE product p
JOIN (SELECT product_id, AVG(rating) AS avg_rating, COUNT(*) AS cnt FROM review GROUP BY product_id) r ON r.product_id = p.id
SET p.rating_avg = r.avg_rating, p.rating_count = r.cnt;

-- 20000 orders with 3 items each
INSERT INTO orders (id, customer_id, status, total_cents, created_at)
SELECT seq, 1 + (seq * 17) MOD 2000, ELT(1 + seq MOD 4, 'paid', 'shipped', 'delivered', 'cancelled'), 0,
       TIMESTAMPADD(MINUTE, seq * 23, '2024-02-01 00:00:00')
FROM seq_1_to_20000;

INSERT INTO order_item (order_id, product_id, quantity, unit_price_cents)
SELECT o.seq, 1 + (o.seq * 13 + i.seq * 101) MOD 5000 DIV (1 + (o.seq + i.seq) MOD 5), 1 + (o.seq + i.seq) MOD 3, 0
FROM seq_1_to_20000 o JOIN seq_1_to_3 i;

UPDATE order_item oi JOIN product p ON p.id = oi.product_id SET oi.unit_price_cents = p.price_cents;
UPDATE orders o
JOIN (SELECT order_id, SUM(quantity * unit_price_cents) AS total FROM order_item GROUP BY order_id) t ON t.order_id = o.id
SET o.total_cents = t.total;

ANALYZE TABLE category, product, customer, review, orders, order_item;
