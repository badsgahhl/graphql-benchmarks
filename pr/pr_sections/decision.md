## Decision for the maintainers: which defaults

Commits 8 and 10 are the two changes that are visible to application code, and each has an option:

| Option (under `overblog_graphql.definitions`) | Default on this branch | Old behaviour |
|---|---|---|
| `generated_types_as_services` | `false`: generated types are not services | `true` |
| `expose_types_config_parameter` | `false`: no `overblog_graphql_types.config` parameter | `true` |

With these defaults the branch is a minor release with two documented behaviour changes for code that
inspects the container, or it belongs into a major. The alternative is to ship both options with the
old behaviour as default (`true`) and flip them in the next major: nothing breaks, and the gain on the
compile path (container size, memory) is only there for those who opt in. The request path gains of
commits 1 to 4 do not depend on either option. Flipping the defaults is a two line change in
`Configuration.php` plus the documentation; the tests cover both settings.
