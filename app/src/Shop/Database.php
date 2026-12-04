<?php

declare(strict_types=1);

namespace App\Shop;

use PDO;

/**
 * Thin PDO wrapper: connects when the first statement is executed, prepared statements,
 * buffered results. One connection per request unless SHOP_DB_PERSISTENT=1.
 */
final class Database
{
    private ?PDO $pdo = null;

    public function __construct(
        private readonly string $dsn,
        private readonly string $user,
        private readonly string $password,
        private readonly bool $persistent = false,
    ) {
    }

    /**
     * @param list<mixed> $params
     *
     * @return list<array<string, mixed>>
     */
    public function fetchAll(string $sql, array $params = []): array
    {
        $t0 = hrtime(true);
        try {
            $statement = $this->pdo()->prepare($sql);
            $statement->execute($params);

            return $statement->fetchAll(PDO::FETCH_ASSOC);
        } finally {
            IoStats::$ns += hrtime(true) - $t0;
            ++IoStats::$calls;
        }
    }

    /**
     * @param list<mixed> $params
     *
     * @return array<string, mixed>|null
     */
    public function fetchOne(string $sql, array $params = []): ?array
    {
        return $this->fetchAll($sql, $params)[0] ?? null;
    }

    /**
     * @param list<mixed> $params
     */
    public function execute(string $sql, array $params = []): int
    {
        $t0 = hrtime(true);
        try {
            $statement = $this->pdo()->prepare($sql);
            $statement->execute($params);

            return $statement->rowCount();
        } finally {
            IoStats::$ns += hrtime(true) - $t0;
            ++IoStats::$calls;
        }
    }

    public function lastInsertId(): int
    {
        return (int) $this->pdo()->lastInsertId();
    }

    /**
     * @template T
     *
     * @param callable(self): T $callback
     *
     * @return T
     */
    public function transactional(callable $callback): mixed
    {
        $pdo = $this->pdo();
        $t0 = hrtime(true);
        $pdo->beginTransaction();
        IoStats::$ns += hrtime(true) - $t0;

        try {
            $result = $callback($this);
            $t0 = hrtime(true);
            $pdo->commit();
            IoStats::$ns += hrtime(true) - $t0;
            ++IoStats::$calls;

            return $result;
        } catch (\Throwable $e) {
            if ($pdo->inTransaction()) {
                $pdo->rollBack();
            }

            throw $e;
        }
    }

    /**
     * "?, ?, ?" for an IN () list.
     *
     * @param list<mixed> $values
     */
    public static function placeholders(array $values): string
    {
        return implode(', ', array_fill(0, count($values), '?'));
    }

    private function pdo(): PDO
    {
        if (null === $this->pdo) {
            $t0 = hrtime(true);
            $this->pdo = new PDO($this->dsn, $this->user, $this->password, [
                PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION,
                PDO::ATTR_EMULATE_PREPARES => false,
                PDO::ATTR_STRINGIFY_FETCHES => false,
                PDO::ATTR_PERSISTENT => $this->persistent,
            ]);
            IoStats::$ns += hrtime(true) - $t0;
            ++IoStats::$calls;
        }

        return $this->pdo;
    }
}
