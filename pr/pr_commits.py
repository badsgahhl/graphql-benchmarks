# Per-commit texts of the PR description. Keys are the ladder step names (c01 = first commit).
# show: which benchmark blocks are printed in full for the commit.
COMMITS = {
    'c01': dict(
        bc='no',
        show=('yaml', 'attribute'),
        observation="""`OverblogGraphQLBundle::boot()` runs on every kernel boot, i.e. on every request with PHP-FPM, including
routes that have nothing to do with GraphQL (`noop` in the benchmark is a plain controller). It fetched the
`TypeGenerator` service only to call `loadClasses()`. Getting that service instantiates the type builder, the
expression converter, the expression language and all registered expression functions, and makes PHP load the
`overblog_graphql_types.config` parameter, the largest constant array of the dumped container.""",
        hypothesis="""Registering the autoloader of the generated types needs nothing but the path of the class map file.
If the path is known at compile time, the generator does not have to exist at runtime and the cost disappears
from every request, GraphQL or not. The effect should grow with the size of the schema (size of the parameter).""",
        change="""- `overblog_graphql.classes_map_file` container parameter (same location as `TypeGenerator::getClassesMap()`, `null` when `use_classloader_listener` is off).
- `TypeGenerator::loadClassMap(string $file, bool $forceReload = false)`: static, `loadClasses()` delegates to it.
- `Bundle::boot()` and `ClassLoaderListener` use the file; the listener no longer references the generator service.""",
        breaking="""**No.** `ClassLoaderListener` is `final` and its constructor changed from `(TypeGenerator)` to
`(?TypeGenerator = null, ?string $classMapFile = null)`: only code instantiating the listener by hand with named
arguments is affected. A service decorating `overblog_graphql.cache_compiler` is no longer called at boot
(`loadClasses()`), which only matters if the decorator changed how the class map is loaded.""",
    ),
    'c02': dict(
        bc='no (extensions: see note)',
        show=('yaml', 'attribute'),
        observation="""The three resolver services (types, queries, mutations) were set up by one `addSolution()` method call per
tagged service in the dumped container: a closure, an aliases array and an options array per solution, executed
on every request as soon as the resolver is needed. The dumped container of the attribute benchmark schema contains 3023 of these calls. The cost is proportional to the size of
the schema, not to what the query uses, and all of it is allocated on the heap of every request.""",
        hypothesis="""The mapping is known at compile time. Dumped as constant arrays it lives in OPcache shared memory
(immutable arrays are not copied per request), and the services can be fetched on demand from a service locator.
Setting up a resolver then costs the same for 10 and for 3000 solutions.""",
        change="""- `AbstractResolver::setSolutionsLocator(ContainerInterface $locator, array $options, array $aliases = [])`. It can be called more than once (two tags mapped to one resolver): registrations are merged.
- `TaggedServiceMappingPass` emits that single call (locator built with `ServiceLocatorTagPass::register()`) instead of N `addSolution()` calls.
- `addSolution()` keeps working. As before, the last registration of an id or of an alias wins, whichever method it came from.
- **Fallback:** the single call is only used when the resolver service is a class of the bundle that does not override `addSolution()`. A resolver that is decorated, replaced by a class that only implements `FluentResolverInterface`, or extended by a class overriding `addSolution()` gets one `addSolution()` call per solution, exactly as on `master`. The mapping passes run after the decorators are in place (`TYPE_BEFORE_REMOVING`), so the calls reach the decorator.
- A solution whose `onLoadSolution()` hook throws is not kept as loaded.""",
        breaking="""**No for users of the resolvers**: `resolve()`, `getSolution()`, `hasSolution()`, `getSolutions()`,
`getSolutionOptions()`, `getSolutionAliases()` and `getAliases()` return the same as before (`LazySolutionsResolverTest`,
`TaggedServiceMappingPassTest`, and the differential run over the bundle's functional test apps).
**No for resolver extensions** thanks to the fallback above (tested with a subclass overriding `addSolution()` and with
a decorator that only implements the interface).
**Possible for compiler passes** that read the `addSolution` method calls from the definition of an unmodified
resolver of the bundle: there is one `setSolutionsLocator` call instead. The order of `getAliases()` can differ.""",
    ),
    'c03': dict(
        bc='minor',
        show=('yaml', 'attribute'),
        observation="""graphql-php builds the `FieldDefinition` objects of a type, with all their arguments, the first time any
field of the type is accessed. A query that selects one field of the root type pays for all root fields
(85 in the YAML benchmark schema, 2001 in the attribute schema), on every request. Peak memory per request
therefore grows with the widest types of the schema.""",
        hypothesis="""graphql-php (v15) accepts a callable per field and only resolves it when that field is looked up
(`getField()` / `findField()`). If every plain `name => config` entry of the fields array is wrapped in a closure,
the definition objects are only created for the fields the query touches. Introspection and `getFields()` still
resolve all of them.""",
        change="""- `Definition\\LazyFields::wrap()` wraps the fields closure of object and interface types; `LazyFields::unwrap()` gives plain configs back.
- `TypeResolver::onLoadSolution()` applies it last, after config processors, type decorators and the `TypeLoadedEvent` listeners saw plain arrays. A type instance that goes through the resolver a second time (kernel rebuilt in the same process, shared type instance) gets its original closure back for the listeners first.
- Only plain config arrays are deferred. Everything else is passed through untouched: definition objects, entries with numeric keys, a `name` that differs from the key, and a fields callable that does not return something iterable.
- `InputValidator` unwraps before reading field configs.""",
        breaking="""**Minor.** `getFields()`, `getField()`, `hasField()` behave as before, and config processors and
`graphql.type_loaded` listeners still get plain arrays. Code that calls the raw config closure itself,
`$type->config['fields']()`, *after* the type was loaded through the resolver now gets `name => Closure` entries and
has to pass them through `LazyFields::unwrap()` (the bundle's own `InputValidator` needed exactly that). Documented in
`UPGRADE.md`.""",
    ),
    'c04': dict(
        bc='no',
        show=('yaml', 'attribute'),
        observation="""In list queries the same small pieces of bundle code run thousands of times (the `list` scenario resolves
about 2 800 fields):
- `ArgumentFactory::wrapResolverArgs()`: `func_get_args()`, array modification and argument unpacking per resolved field;
- `FieldResolver::valueFromObjectOrArray()`: up to four `is_callable()` probes (`get`, `is`, `has`, plain) per value, although the answer only depends on the class;
- `GraphQLServices::query()/mutation()/getType()`: a locator lookup per call;
- config processors iterating the fields by reference (forces a copy of the array) and `array_filter` with a closure per type;
- `Request\\Executor`: `array_search($schema, $this->schemas)` without `strict`, which compares object graphs.""",
        hypothesis="""None of these is big alone; together they are a measurable share of field-heavy queries.
Each can be replaced by an equivalent that does the work once (per class, per service) or not at all.""",
        change="""- argument wrapper: fast path for the 4-argument call graphql-php makes, generic path kept for everything else;
- default field resolver: accessor name cached per class and field (`''` when there is none, then property access as before);
- `GraphQLServices`: the three resolvers are kept in properties;
- config processors: iterate by value, write through the key; `PublicFieldsFilterConfigProcessor` as a plain loop;
- strict schema lookup first; the previous loose comparison is only the fallback for an executor handing out a schema instance that was never registered.""",
        breaking="""**No.** Same results for arrays, getters / issers / hassers, plain methods, public and magic properties
(`ArgumentFactoryTest`, existing resolver tests). The accessor cache assumes that whether `getFoo()` is callable
depends on the class of the object, not on the instance, which holds for methods and for `__call`.""",
    ),
    'c05': dict(
        bc='no (opt-in)',
        show=('yaml-cached', 'attribute-cached'),
        observation="""After the previous commits, parsing and validating the query is the largest remaining part of a small or
medium request, and it is repeated for every request although clients send the same few documents over and over.
Caching the parsed `DocumentNode` objects themselves turned out to be slower than parsing (a 280 character query
serializes to about 40 KB because every node drags its token chain along).""",
        hypothesis="""Stored as a plain array (`AST::toArray()`), a document is cheap to fetch from a shared-memory pool such
as APCu, and `AST::fromArray()` hydrates it lazily. The result of the validation rules that only depend on
(schema, document) can be reused as long as the schema is the same: within one build of the container, and only if
the schema is the same for every user. Rules that depend on the request must keep running.""",
        change="""- `overblog_graphql.document_cache: { pool, validation: ~, lifetime: ~, max_document_length: 16384 }`. Short forms: `document_cache: <pool id>`, `document_cache: false`. Disabled unless a pool is set; refused at compile time together with a custom `services.executor` (it would be ignored silently).
- `Executor\\Executor`: the first time a document is seen it only leaves a marker (10 minutes) and takes the normal path. The second time it is parsed, checked with the schema-only rules and stored as an array. From then on it is hydrated from the pool and only the per-request rules run (`QueryComplexity`, rules added with `DocumentValidator::addRule()`, subclasses of the security rules).
- Whatever cannot be stored (syntax or validation error, type system definitions in the document, any exception) is remembered as not cacheable and goes through the unchanged `GraphQL::promiseToExecute()` call: errors are reported exactly as without the cache.
- Entries belong to one build of the container: the namespace is `container.build_id`. The key is a sha256 over namespace, schema name, rule set (classes of the default rules, `QueryDepth` limit, `DisableIntrospection`) and the document.
- `validation: ~` (default): the result of the validation is only kept when no type hides fields with a `public` expression, decided in `TypeGeneratorPass`. `true` / `false` force either way.
- The pool is created on first use. A pool that cannot be created or reached is logged as a warning and the request is served without the cache.
- `ExtensibleSchema::getName()` / `setName()`, set by the schema builder.""",
        breaking="""**No**, nothing changes unless a pool is configured. `Executor\\Executor` (final) gains an optional
constructor, `ExtensibleSchema` gains `getName()` / `setName()` (a subclass declaring methods with these names and
another signature would clash). With the cache enabled, `docs/performance/index.md` lists what to know: give it a
bounded pool of its own (whoever sends documents decides what is stored, an entry is about 30 times the document
length), literals of a document are stored in clear text, and nodes of a cached document have no `loc->source` and no
tokens. The cache starts empty after every deployment.""",
    ),
    'c06': dict(
        bc='no',
        show=('compile',),
        observation="""Compile time grew faster than the schema: 10× the attribute classes took about 20× as long
(100 entities 0.41 s, 1000 entities 7.86 s on `master`). An excimer profile of the 1000 entity build attributed
65 % of the time to `ConfigParserPass`, 55 % to `MetadataParser::getGraphQLFieldsFromProviders()` alone: it runs
for every `#[Type]`, walks every provider and every method of it, and instantiates the attributes each time
(types × providers × methods). `ClassesTypesMap::resolveType()` and `searchClassesMapBy()` scan the whole class map
per guessed field and per type, and `DocBlockTypeGuesser` tokenises the class file once per guessed field.""",
        hypothesis="""All of these are lookups that can be answered from an index built once. With them the parsing
should become linear in the number of classes; the generated configuration must stay identical.""",
        change="""- provider methods are read once and indexed by target type; a type only visits the providers that can contribute fields;
- class level metadata and provider methods are memoised for the duration of the parsing (dropped in `finalize()` / `reset()`);
- `ClassesTypesMap`: reverse indexes class → types and kind → types, rebuilt when a type is overwritten so the order of results is unchanged;
- `DocBlockTypeGuesser`: checks for a doc comment first and keeps the phpDocumentor context of the current class.""",
        breaking="""**No.** The fingerprint (xxh128 over all generated type classes) is identical to `master` for 100, 300
and 1000 entities, and the differential run over the bundle's attribute and annotation test apps shows no
difference. The static caches only live during a parser run.""",
    ),
    'c07': dict(
        bc='minor',
        show=('compile',),
        observation="""After the parser fix, 27 % of the remaining profile was `CompileCacheWarmer::warmUp()`. `cache:warmup` on
an empty cache runs the mandatory warmers twice in the same process (once when the kernel boots with the fresh
container, once from the command), so every type was generated and written twice. Writing is the expensive part:
on the overlay file system of a container, writing the files of 903 types took about 330 ms versus 6 ms on tmpfs
(the sampling profiler books that kernel time on `PhpFile::__toString`). In `dev`, editing one class rewrote all files, which also
invalidates all of them in OPcache.""",
        hypothesis="""Generating once per process halves the generation cost of a cold warmup. Comparing the content
before writing makes a rebuild after a small change touch one file instead of thousands; the end state of the
directory can stay exactly what the wipe-and-rewrite produced.""",
        change="""- `CompileCacheWarmer` remembers the output directories it compiled into (per instance) and skips a second run while the directory exists.
- `TypeGenerator::compile()` in write mode: no upfront wipe; `writeFile()` skips identical content; `removeStaleFiles()` deletes everything that is not a current type file or the class map (an empty schema still removes the directory). Write mode implies override.
- Since the directory is no longer wiped first, the failure cases are handled explicitly: an existing file is replaced through a temporary file and `rename()`; a directory or file that cannot be written throws a `RuntimeException`; a compilation that fails midway removes the class map, so a mix of old and new types can never be loaded; a type whose name only changed its case keeps its file on a case insensitive file system.""",
        breaking="""**Minor, observable only.** `SchemaCompiledEvent` is dispatched once per `cache:warmup` instead of twice.
Files of unchanged types keep their modification time. The directory content after a compilation is the same as
before, including after a failed one (no class map).""",
    ),
    'c08': dict(
        bc='yes by default, `generated_types_as_services: true` restores',
        show=('compile', 'attribute'),
        observation="""Every generated type was registered as a private service: a definition with a factory
(`TypeFactory::create`), an argument and a tag. At 1000 entities that is 3002 definitions the container has to
analyse, optimise and dump, plus an entry each in the locator of the type resolver. The dumped container was
12.8 MiB, more than half of it these factories, and PHP has to load that file on every `bin/console` call and on
every request without OPcache.""",
        hypothesis="""All generated types are created the same way, so the container does not need to know them
individually. One map `alias => class` handed to the type resolver, plus one closure that fetches the type factory,
carries the same information. Expected: a much smaller dumped container, less time in the compiler passes and the
dumper, and no behaviour change for type resolution.""",
        change="""- `AbstractResolver::setSolutionsFactory(callable $factory, array $ids, array $options = [])`: solutions created on first access by one factory, then cached like any other.
- `TypeResolver::setGeneratedTypes(Closure $typeFactory, array $classes)`.
- `TypeGeneratorPass` adds that single method call instead of one definition per type; `TypeTaggedServiceMappingPass` keeps generated types in front of tagged services with the same alias, as before.
- New option `definitions.generated_types_as_services` (default `false`): `true` registers the tagged services exactly as on `master`.
- The services are also registered automatically when the type resolver is decorated, replaced or overrides `addSolution()` (same rule as in commit 2).""",
        breaking="""**Yes by default, for code that looks at the container.** Generated types are no longer services: a
compiler pass that enumerates services tagged `overblog_graphql.type` does not find them,
`debug:container --tag=overblog_graphql.type` does not list them, and a generated type class can no longer be
fetched or injected as a service by its class name. `definitions.generated_types_as_services: true` restores all of
that (at the old cost). The type resolver is unchanged either way: `resolve()`, `getSolution()`, `getSolutions()`,
aliases and options (`id`, `aliases`, `alias`, `generated`) are the same, and `graphql:debug` prints the same list.""",
    ),
    'c09': dict(
        bc='no',
        show=('compile',),
        observation="""A memory timeline of the build (heap sampled per compiler pass) showed the global peak inside
`ConfigParserPass`: the Symfony config tree normalizes, merges and finalizes all types in one call, so the raw, the
normalized and the finalized configuration of the whole schema are alive at the same time (+46 MiB at 1000
entities).""",
        hypothesis="""The root node of the tree treats every type independently when the keys are plain strings
(no `-` to normalize, no `name` attribute to re-key by). Then the types can go through the tree a few at a time and
the raw configuration of a chunk can be released right after. The processors that need all types (inheritance,
builders, relay definitions) run before the tree and are not affected.""",
        change="""- `ConfigParserPass::processConfiguration()`: when all types are independent (checked before and after the pre-processors), chunks of 100 types are processed with a tree built from `new TypesConfiguration(false)`; anything else takes the previous path.
- `TypesConfiguration::__construct(bool $preProcessTypes = true)`.""",
        breaking="""**No** for valid configurations: the result is asserted to be identical to processing everything at once
(250 types with decorators and heirs, and every shape that falls back). With several invalid types the error that
is reported first can be a different one (first invalid chunk instead of all normalization errors first).""",
    ),
    'c10': dict(
        bc='yes by default, `expose_types_config_parameter: true` restores',
        show=('compile', 'attribute'),
        observation="""The processed configuration of all types (about 20 MiB as a PHP array at 1000 entities) was the container
parameter `overblog_graphql_types.config`. As a parameter it is deep-copied twice by `ParameterBag::resolve()`
(`resolveValue()`, then `unescapeValue()`) while the original is still referenced, serialized into the debug XML dump
in `dev`, and written into the dumped container as a constant array (52 % of the container file at 300 entities)
that every process loads, although only the type generator reads it.""",
        hypothesis="""If the configuration never becomes a parameter, the copies made by the parameter bag disappear from
the peak and the dumped container shrinks. The generator can receive it as an opaque string argument; packed in
independent chunks it never has to exist as a whole array again, neither in the pass nor in the generator.""",
        change="""- `TypesConfigPacker`: chunks of 100 types, each `serialize` + `gzdeflate` + base64 (plain base64 without zlib).
- `ConfigParserPass` hands the packed configuration to the `TypeGenerator` definition right away. `%parameter%` placeholders in it are resolved there, the way the parameter bag would. If one of them is not defined yet, the configuration stays a parameter and `PackTypesConfigPass` (before removing, priority −250) packs the resolved value.
- `TypeGenerator` accepts `array|string` and decodes one chunk at a time; `TypeGeneratorPass` reads the packed argument when the parameter is gone.
- New option `definitions.expose_types_config_parameter` (default `false`): `true` keeps the parameter exactly as on `master`.
- Nothing is packed either when something refers to `%overblog_graphql_types.config%` (argument, property, method call, factory, binding, autoconfiguration rule or another parameter), when the generator definition was customized, or when the configuration contains the placeholder of an environment variable (recognized by its format, whichever bag created it).""",
        breaking="""**Yes by default.** `overblog_graphql_types.config` no longer exists, neither for compiler passes that run
after `ConfigParserPass` nor in the compiled container: `getParameter()` throws `ParameterNotFoundException`.
References written as `%overblog_graphql_types.config%` are detected and keep everything as before; code calling
`$container->getParameter()` cannot be detected and needs `definitions.expose_types_config_parameter: true`.
`TypeGenerator::__construct()` now takes `array|string`.""",
    ),
    'c11': dict(
        bc='no',
        show=('compile',),
        observation="""Measured in isolation, type generation kept 15 MiB allocated after the last type at 1000 entities: the
default parser cache of the expression language (an unbounded `ArrayAdapter`) holds every parsed resolver
expression, 3002 entries, nearly all of them unique. Separately, `TypeBuilder::buildType()` parsed the type
definition string of every field again, although most fields use one of a handful of scalar definitions.""",
        hypothesis="""A small LRU keeps the few expressions that do repeat and frees the rest. Parsed nodes of built-in
scalar definitions can be shared safely because they never reference another type. (Caching all definitions was
tried first and rejected: the root type fills any cap with one-off definitions.)""",
        change="""- `ExpressionLanguage::__construct()`: default cache `new ArrayAdapter(0, true, 0, 256)`; a pool passed in (`cache_expression_language_parser`) is used as is.
- `TypeBuilder`: parsed node of built-in scalar definitions (`String`, `ID!`, `[Int!]` …) reused.""",
        breaking="""**No.** Generated classes are byte-identical. Only the default, in-memory parser cache is bounded.""",
    ),
}
