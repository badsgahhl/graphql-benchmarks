<?php

declare(strict_types=1);

namespace Overblog\GraphQLBundle\Tests\Functional\Reset;

use Overblog\GraphQLBundle\Event\Events;
use Overblog\GraphQLBundle\Event\TypeLoadedEvent;
use Overblog\GraphQLBundle\Request\Executor;
use Overblog\GraphQLBundle\Tests\Functional\TestCase;
use PHPUnit\Framework\Attributes\DataProvider;
use Symfony\Bundle\FrameworkBundle\KernelBrowser;
use Symfony\Contracts\Service\ResetInterface;
use Throwable;

use function array_unique;
use function array_values;
use function is_dir;
use function json_decode;
use function sprintf;
use function str_contains;

/**
 * Audit of the bundle in a long-running runtime: one kernel answers many requests, and the services
 * tagged "kernel.reset" are reset in between (Kernel::boot() does it when a booted kernel handles the
 * next request).
 *
 * The reference is always a process that answers one request and ends, as PHP-FPM does: the same
 * requests, sent one after the other to one kernel, must get the same answers.
 */
final class ServicesResetTest extends TestCase
{
    private const FRIENDS = 'query { user { friends(first: 2) { totalCount edges { cursor node { name } } } } }';
    private const VALID_ARGUMENTS = 'mutation { linkedConstraintsValidation(string1: "Lorem Ipsum" string2: "Dolor Sit Amet" string3: "{\\"text\\":\\"Lorem Ipsum\\"}") }';
    private const INTROSPECTION = '{ __schema { types { name fields { name type { name kind ofType { name } } } } } }';

    /**
     * @param list<array{0: string, 1?: string|null}> $requests query and schema name
     */
    #[DataProvider('provideRequestSequences')]
    public function testRequestsAreAnsweredAsByAFreshKernel(string $testCase, array $requests): void
    {
        if (!is_dir(__DIR__.'/../App/config/'.$testCase)) {
            $this->markTestSkipped(sprintf('No test app "%s" in this version of the bundle.', $testCase));
        }

        $expected = [];
        foreach ($requests as $request) {
            static::ensureKernelShutdown();
            static::bootKernel(['test_case' => $testCase]);
            $expected[] = self::answer($request[0], $request[1] ?? null);
        }

        static::ensureKernelShutdown();
        static::bootKernel(['test_case' => $testCase]);
        /** @var ResetInterface $resetter */
        $resetter = static::getContainer()->get('services_resetter');

        // twice: the second pass finds every type loaded
        foreach ([1, 2] as $pass) {
            foreach ($requests as $i => $request) {
                $resetter->reset();

                $this->assertSame($expected[$i], self::answer($request[0], $request[1] ?? null), sprintf('Pass %d, request #%d: %s', $pass, $i + 1, $request[0]));
            }
        }
    }

    public static function provideRequestSequences(): iterable
    {
        yield 'the same query again' => ['connection', [[self::FRIENDS], [self::FRIENDS]]];
        yield 'more types with every request' => ['connection', [
            ['{ user { name } }'],
            [self::FRIENDS],
            [self::INTROSPECTION],
            ['{ user { friendsForward(first: 1) { edges { node { name } } } } }'],
        ]];
        yield 'an invalid query between two valid ones' => ['connection', [
            [self::FRIENDS],
            ['{ user { doesNotExist } }'],
            [self::FRIENDS],
        ]];
        yield 'document cache' => ['documentCache', [[self::FRIENDS], [self::FRIENDS], [self::INTROSPECTION], [self::FRIENDS]]];
        yield 'two schemas in turn' => ['multipleSchema', [
            ['{ foo }', 'public'],
            ['{ bar foo }', 'internal'],
            ['{ users { edges { node { username } } } }', 'public'],
            ['{ users { edges { node { username email } } } }', 'internal'],
            ['mutation { addUser(input: {username: "user1"}) { user { username } } }', 'public'],
            ['mutation { addUser(input: {username: "user1"}) { user { username email } } }', 'internal'],
            // the public schema has no such field
            ['{ users { edges { node { username email } } } }', 'public'],
            [self::INTROSPECTION, 'public'],
            [self::INTROSPECTION, 'internal'],
        ]];
        // both schemas have a type named "User": aliases PublicUser and InternalUser
        yield 'types of two schemas with the same name, addressed by that name' => ['multipleSchema', [
            ['{ users { edges { node { ...Fields } } } } fragment Fields on User { username }', 'public'],
            ['{ users { edges { node { ...Fields } } } } fragment Fields on User { username email }', 'internal'],
            ['{ users { edges { node { ... on User { username } } } } }', 'public'],
            ['{ users { edges { node { ... on User { username email } } } } }', 'internal'],
        ]];
        // The first request loads the type without executing anything: with zend.assertions=1 the
        // executor asks the schema for every object type by its name, which would hide the case.
        yield 'a type addressed by its name in a later request than the one that loaded it' => ['multipleSchema', [
            ['{ users { edges { node { nope } } } }', 'public'],
            ['{ users { edges { node { ...Fields } } } } fragment Fields on User { username }', 'public'],
            ['{ users { edges { node { ... on User { username } } } } }', 'public'],
        ]];
        yield 'schema language with resolver maps' => ['schemaLanguage', [
            ['{ humans { id name direwolf { id name } } }', 'main'],
            ['{ direwolves { name } }', 'main'],
            ['{ humans { id name direwolf { id name } } }', 'main'],
        ]];
        // the type "Query" is the query type of both schemas, each schema has its own resolver map
        yield 'a type shared by two schemas, first the schema without resolvers' => ['schemaLanguage', [
            ['{ humans { id name } }', 'empty'],
            ['{ humans { id name } }', 'main'],
        ]];
        yield 'a type shared by two schemas, first the schema with resolvers' => ['schemaLanguage', [
            ['{ humans { id name } }', 'main'],
            ['{ humans { id name } }', 'empty'],
        ]];
        yield 'validation of arguments' => ['validator', [
            [self::VALID_ARGUMENTS],
            ['mutation { simpleValidation(username: "Tim") }'],
            [self::VALID_ARGUMENTS],
        ]];
    }

    /**
     * The same through the kernel: a client that keeps its kernel between two requests.
     */
    public function testOneKernelAnswersSeveralHttpRequests(): void
    {
        $client = static::createClient(['test_case' => 'connection']);
        $client->disableReboot();

        $first = json_decode(static::sendRequest($client, self::FRIENDS), true);
        $this->assertArrayNotHasKey('errors', $first);
        $this->assertSame(4, $first['data']['user']['friends']['totalCount']);

        $this->assertSame($first, json_decode(static::sendRequest($client, self::FRIENDS), true), 'second request');
        $this->assertSame($first, json_decode(static::sendRequest($client, self::FRIENDS), true), 'third request');
    }

    /**
     * The "public" option of a field may depend on the request ("@=isGranted('ROLE_ADMIN')"): what one
     * user may see must not decide what the user of the next request sees.
     *
     * @param list<string> $users
     */
    #[DataProvider('provideUserSequences')]
    public function testTheVisibilityOfAFieldIsDecidedForEveryRequest(array $users): void
    {
        $query = '{ object { name privateData } }';

        $expected = [];
        foreach ($users as $user) {
            $expected[] = json_decode(static::sendRequest(static::createClientAuthenticated($user, 'public'), $query), true);
        }

        $client = static::createClientAuthenticated(null, 'public');
        $client->disableReboot();
        foreach ($users as $i => $user) {
            self::signIn($client, $user);

            $this->assertSame($expected[$i], json_decode(static::sendRequest($client, $query), true), sprintf('Request #%d, as %s', $i + 1, $user));
        }
    }

    public static function provideUserSequences(): iterable
    {
        yield 'the admin, then a user' => [[self::USER_ADMIN, self::USER_RYAN]];
        yield 'a user, then the admin' => [[self::USER_RYAN, self::USER_ADMIN]];
        yield 'the admin twice' => [[self::USER_ADMIN, self::USER_ADMIN]];
    }

    /**
     * The schemas are declared once, when the executor is created: a reset must not lose them.
     */
    public function testSchemasAreStillDeclaredAfterAReset(): void
    {
        static::bootKernel(['test_case' => 'multipleSchema']);
        $container = static::getContainer();
        /** @var Executor $executor */
        $executor = $container->get('overblog_graphql.request_executor');
        $this->assertSame(['public', 'internal'], $executor->getSchemasNames());
        // both query types are named "Query": told apart by their generated classes
        $this->assertStringContainsString('PublicQuery', $executor->getSchema('public')->getQueryType()::class);

        $container->get('services_resetter')->reset();

        $this->assertSame(['public', 'internal'], $executor->getSchemasNames());
        $this->assertStringContainsString('PublicQuery', $executor->getSchema('public')->getQueryType()::class);
        $this->assertStringContainsString('InternalQuery', $executor->getSchema('internal')->getQueryType()::class);
    }

    /**
     * Types are loaded when a request needs them. In a process that answers requests for several schemas
     * they are announced with the schema of the request that loads them, not with the last schema built.
     */
    public function testATypeIsLoadedForTheSchemaOfTheRequest(): void
    {
        static::bootKernel(['test_case' => 'multipleSchema']);
        $container = static::getContainer();
        $loadedFor = [];
        $container->get('event_dispatcher')->addListener(Events::TYPE_LOADED, static function (TypeLoadedEvent $event) use (&$loadedFor): void {
            $loadedFor[$event->getType()::class] = $event->getSchemaName();
        });
        /** @var ResetInterface $resetter */
        $resetter = $container->get('services_resetter');

        static::executeGraphQLRequest('{ foo }', [], 'public');
        $resetter->reset();
        static::executeGraphQLRequest('{ bar }', [], 'internal');
        $resetter->reset();
        // the user types of the public schema are loaded now, after the internal schema was built
        $result = static::executeGraphQLRequest('{ users { edges { node { username } } } }', [], 'public');
        $this->assertSame([['node' => ['username' => 'user1']]], $result['data']['users']['edges']);

        $userTypes = [];
        foreach ($loadedFor as $class => $schemaName) {
            if (str_contains($class, 'PublicUser')) {
                $userTypes[$class] = $schemaName;
            }
        }
        $this->assertNotEmpty($userTypes);
        $this->assertSame(['public'], array_values(array_unique($userTypes)));
    }

    private static function signIn(KernelBrowser $client, string $user): void
    {
        $client->setServerParameters(['PHP_AUTH_USER' => $user, 'PHP_AUTH_PW' => self::DEFAULT_PASSWORD]);
    }

    /**
     * @return array<mixed>
     */
    private static function answer(string $query, ?string $schemaName): array
    {
        try {
            return static::executeGraphQLRequest($query, [], $schemaName);
        } catch (Throwable $e) {
            return ['exception' => $e::class, 'message' => $e->getMessage()];
        }
    }
}
