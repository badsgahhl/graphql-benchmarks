#!/usr/bin/env php
<?php

/**
 * Generates a schema that is declared with PHP attribute classes only, to emulate applications
 * with a large domain model: per "entity" one type (model), one enum, one input and one provider
 * (two queries + one mutation), plus the two root types.
 *
 * N entities => 4N + 2 attribute classes, 3N + 2 GraphQL types, 2N + 1 queries, N mutations.
 *
 * Usage: php bin/generate-attributes.php <entities>
 */
$n = max(1, (int) ($argv[1] ?? 300));
$root = dirname(__DIR__).'/src/GraphQL/Attr';

// start from a clean tree: the number of classes is what is being measured
if (is_dir($root)) {
    $files = new RecursiveIteratorIterator(new RecursiveDirectoryIterator($root, FilesystemIterator::SKIP_DOTS), RecursiveIteratorIterator::CHILD_FIRST);
    foreach ($files as $file) {
        $file->isDir() ? rmdir($file->getPathname()) : unlink($file->getPathname());
    }
}
foreach (['', '/Model', '/Enum', '/Input', '/Provider'] as $dir) {
    is_dir($root.$dir) || mkdir($root.$dir, 0777, true);
}

file_put_contents($root.'/RootQuery.php', <<<'PHP'
<?php

declare(strict_types=1);

namespace App\GraphQL\Attr;

use Overblog\GraphQLBundle\Annotation as GQL;

#[GQL\Type]
#[GQL\Description('Root query, fields are contributed by the providers.')]
final class RootQuery
{
    #[GQL\Field(type: 'String!')]
    public function ping(): string
    {
        return 'pong';
    }
}

PHP);

file_put_contents($root.'/RootMutation.php', <<<'PHP'
<?php

declare(strict_types=1);

namespace App\GraphQL\Attr;

use Overblog\GraphQLBundle\Annotation as GQL;

#[GQL\Type]
#[GQL\Description('Root mutation, fields are contributed by the providers.')]
final class RootMutation
{
}

PHP);

for ($i = 0; $i < $n; ++$i) {
    $next = ($i + 1) % $n;
    $rel = ($i * 7 + 3) % $n;

    file_put_contents("$root/Enum/Status$i.php", <<<PHP
<?php

declare(strict_types=1);

namespace App\GraphQL\Attr\Enum;

use Overblog\GraphQLBundle\Annotation as GQL;

#[GQL\Enum]
#[GQL\Description('Lifecycle of entity $i.')]
enum Status$i: string
{
    case Draft = 'draft';
    #[GQL\Description('Visible to everybody.')]
    case Published = 'published';
    case Archived = 'archived';
    #[GQL\Deprecated('Use Archived.')]
    case Deleted = 'deleted';
}

PHP);

    file_put_contents("$root/Model/Entity$i.php", <<<PHP
<?php

declare(strict_types=1);

namespace App\GraphQL\Attr\Model;

use App\GraphQL\Attr\Enum\Status$i;
use Overblog\GraphQLBundle\Annotation as GQL;

#[GQL\Type]
#[GQL\Description('Entity $i of the generated domain model.')]
final class Entity$i
{
    #[GQL\Field(type: 'ID!')]
    public int \$id = 0;

    #[GQL\Field]
    #[GQL\Description('Display name.')]
    public string \$name = '';

    #[GQL\Field]
    public ?string \$summary = null;

    #[GQL\Field]
    public float \$score = 0.0;

    #[GQL\Field]
    public bool \$active = true;

    #[GQL\Field]
    public Status$i \$status = Status$i::Draft;

    #[GQL\Field]
    public ?Entity$next \$next = null;

    /**
     * @var Entity{$rel}[]
     */
    #[GQL\Field]
    public array \$related = [];

    #[GQL\Field(type: 'String')]
    #[GQL\Deprecated('Use name.')]
    public ?string \$legacyTitle = null;

    #[GQL\Field]
    #[GQL\Arg(name: 'prefix', type: 'String', description: 'Put in front of the label.')]
    public function label(?string \$prefix = null): string
    {
        return (\$prefix ?? '#').\$this->id.' '.\$this->name;
    }
}

PHP);

    file_put_contents("$root/Input/Entity{$i}Input.php", <<<PHP
<?php

declare(strict_types=1);

namespace App\GraphQL\Attr\Input;

use App\GraphQL\Attr\Enum\Status$i;
use Overblog\GraphQLBundle\Annotation as GQL;

#[GQL\Input]
#[GQL\Description('Payload to change entity $i.')]
final class Entity{$i}Input
{
    #[GQL\Field]
    public string \$name = '';

    #[GQL\Field]
    public ?string \$summary = null;

    #[GQL\Field]
    public ?float \$score = null;

    #[GQL\Field]
    public bool \$active = true;

    #[GQL\Field(type: 'Status$i')]
    public ?Status$i \$status = null;

    #[GQL\Field(type: '[ID!]')]
    public ?array \$relatedIds = null;
}

PHP);

    file_put_contents("$root/Provider/Entity{$i}Provider.php", <<<PHP
<?php

declare(strict_types=1);

namespace App\GraphQL\Attr\Provider;

use App\GraphQL\Attr\Enum\Status$i;
use App\GraphQL\Attr\Input\Entity{$i}Input;
use App\GraphQL\Attr\Model\Entity$i;
use App\GraphQL\Attr\Model\Entity$next;
use Overblog\GraphQLBundle\Annotation as GQL;

#[GQL\Provider]
final class Entity{$i}Provider
{
    #[GQL\Query]
    #[GQL\Description('Loads one entity $i.')]
    public function entity$i(int \$id): ?Entity$i
    {
        return \$this->make(\$id);
    }

    #[GQL\Query(type: '[Entity$i!]!')]
    public function entity{$i}List(int \$limit = 10, ?Status$i \$status = null): array
    {
        \$list = [];
        for (\$id = 1; \$id <= \$limit; ++\$id) {
            \$list[] = \$this->make(\$id);
        }

        return \$list;
    }

    #[GQL\Mutation]
    public function updateEntity$i(int \$id, Entity{$i}Input \$input): Entity$i
    {
        \$entity = \$this->make(\$id);
        \$entity->name = \$input->name;
        \$entity->summary = \$input->summary;
        \$entity->active = \$input->active;

        return \$entity;
    }

    private function make(int \$id): Entity$i
    {
        \$entity = new Entity$i();
        \$entity->id = \$id;
        \$entity->name = 'Entity $i #'.\$id;
        \$entity->score = \$id / 10;
        \$entity->status = Status$i::Published;
        \$entity->next = new Entity$next();
        \$entity->next->id = \$id + 1;
        \$entity->next->name = 'Entity $next #'.(\$id + 1);

        return \$entity;
    }
}

PHP);
}

fwrite(STDERR, sprintf("generated %d attribute classes for %d entities\n", 4 * $n + 2, $n));
