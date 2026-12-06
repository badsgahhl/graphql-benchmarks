## Review and risk assessment

After the first version of this branch, four independent reviews were run against it, each by a separate
Claude agent (request path, document cache, container compilation, upgrade risk). Each review wrote scripts
that run the same
scenario against `master` and against the branch. Everything they found is fixed in the commit it
belongs to, the branch was rebuilt afterwards and the numbers above were measured again.

| Area | Found | What was done |
|---|---|---|
| Resolvers (commits 2, 8) | A resolver service that is decorated, replaced by a class only implementing `FluentResolverInterface`, or that overrides `addSolution()` failed or was bypassed. Two tags mapped to one resolver lost the first set. Registration order differed from `master`. | Fallback to one `addSolution()` call per solution for every resolver that is not an unmodified class of the bundle; registrations are merged; last registration wins as on `master`. Tests with a decorator and a subclass through the real compiler passes. |
| Lazy fields (commit 3) | A type instance loaded twice handed closures to `graphql.type_loaded` listeners. Generators with numeric keys, a `name` set to `null` and non-iterable results were mishandled. | Original closure restored before listeners run; only plain config arrays are deferred. |
| Document cache (commit 5) | Namespace did not cover the code of the schema. An entry is about 30 times the document. With `public` expressions a cached validation result is not valid for every user. Documents with type system definitions failed on a hit. Errors of schema rules and request rules were not reported together. A failing pool failed the request. Several configuration forms were rejected or silently ignored. | Namespace is `container.build_id`. Stored on second sighting only. Validation caching decides itself from the types (`validation: ~`). Only operation and fragment documents are stored; everything that cannot be stored takes the unchanged code path. Lazy pool, failures are logged and skipped. Configuration fixed, custom executor refused. |
| Type generation (commit 7) | Writes were not checked and not atomic. A compilation failing midway left old and new types loadable together. Case-only renames on case insensitive file systems. | `rename()` of a temporary file, exceptions on failure, class map removed on failure, case handled. |
| Packed configuration (commit 10) | An environment variable placeholder created by another bag was packed unresolved (wrong output without an error). References to the parameter in bindings, autoconfiguration rules and other parameters were not detected. Whether compiler passes saw the parameter depended on a `%` in the schema. | Placeholders are recognized by their format; all references are detected; the configuration is always packed early, with `%parameter%` resolution done there. |
| Upgrade | Two default-on changes break extensions that look at the container; `UPGRADE.md` was missing. | Second option added so that both can be switched back, `UPGRADE.md` section "1.10 to 1.11". See the decision below. |

Rejected: adding `symfony/cache` to `composer.json` (it is a requirement of `symfony/framework-bundle` and
is already used on `master`). Accepted as is: `unserialize()` of the packed configuration without
`allowed_classes` (the input only ever comes from the compiled container).

**Remaining risks**

- Extensions that read the container (tagged generated types, the types configuration parameter, the
  `addSolution` calls of a resolver definition) see something different with the defaults of this branch.
- The document cache trusts `container.build_id`: a schema that differs between requests of the same
  build in another way than `public` expressions needs `validation: false` (documented).
- Lazy fields: code calling `$type->config['fields']()` after the type was loaded gets closures.
- Not run: other PHP / Symfony versions and the lowest dependencies (see "Not covered").
