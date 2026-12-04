Schema: yaml. Variants compared with `baseline`: optimized, cached.

| check | status / exit code | bytes | md5 | identical |
|---|--:|--:|---|---|
| http: list (#1) | 200 | 46228 | 2a0911fd | yes |
| http: list (#2) | 200 | 46228 | 2a0911fd | yes |
| http: list (#3) | 200 | 46228 | 2a0911fd | yes |
| http: mutation (#1) | 200 | 127 | 8b247f23 | yes |
| http: mutation (#2) | 200 | 127 | 8b247f23 | yes |
| http: mutation (#3) | 200 | 127 | 8b247f23 | yes |
| http: ping (#1) | 200 | 24 | 85d474d2 | yes |
| http: ping (#2) | 200 | 24 | 85d474d2 | yes |
| http: ping (#3) | 200 | 24 | 85d474d2 | yes |
| http: product (#1) | 200 | 1234 | c6197917 | yes |
| http: product (#2) | 200 | 1234 | c6197917 | yes |
| http: product (#3) | 200 | 1234 | c6197917 | yes |
| http: introspection (#1) | 200 | 813047 | 728a91d3 | yes |
| http: introspection (#2) | 200 | 813047 | 728a91d3 | yes |
| http: introspection (#3) | 200 | 813047 | 728a91d3 | yes |
| http: typename (#1) | 200 | 31 | 8d0d7c3b | yes |
| http: typename (#2) | 200 | 31 | 8d0d7c3b | yes |
| http: typename (#3) | 200 | 31 | 8d0d7c3b | yes |
| http: type lookup (#1) | 200 | 1832 | e00c18c9 | yes |
| http: type lookup (#2) | 200 | 1832 | e00c18c9 | yes |
| http: type lookup (#3) | 200 | 1832 | e00c18c9 | yes |
| http: aliases and fragments (#1) | 200 | 43 | dc84d365 | yes |
| http: aliases and fragments (#2) | 200 | 43 | dc84d365 | yes |
| http: aliases and fragments (#3) | 200 | 43 | dc84d365 | yes |
| http: two operations (#1) | 200 | 21 | fc4bf5b2 | yes |
| http: two operations (#2) | 200 | 21 | fc4bf5b2 | yes |
| http: two operations (#3) | 200 | 21 | fc4bf5b2 | yes |
| http: error: syntax (#1) | 200 | 113 | c92c549d | yes |
| http: error: syntax (#2) | 200 | 113 | c92c549d | yes |
| http: error: syntax (#3) | 200 | 113 | c92c549d | yes |
| http: error: unknown field (#1) | 200 | 125 | 51f0f572 | yes |
| http: error: unknown field (#2) | 200 | 125 | 51f0f572 | yes |
| http: error: unknown field (#3) | 200 | 125 | 51f0f572 | yes |
| http: error: unknown argument (#1) | 200 | 148 | 3b311f30 | yes |
| http: error: unknown argument (#2) | 200 | 148 | 3b311f30 | yes |
| http: error: unknown argument (#3) | 200 | 148 | 3b311f30 | yes |
| http: error: unknown operation (#1) | 200 | 68 | 7d3ea469 | yes |
| http: error: unknown operation (#2) | 200 | 68 | 7d3ea469 | yes |
| http: error: unknown operation (#3) | 200 | 68 | 7d3ea469 | yes |
| http: error: operation name required (#1) | 200 | 93 | 9195775a | yes |
| http: error: operation name required (#2) | 200 | 93 | 9195775a | yes |
| http: error: operation name required (#3) | 200 | 93 | 9195775a | yes |
| http: error: unused variable (#1) | 200 | 129 | 198f10a5 | yes |
| http: error: unused variable (#2) | 200 | 129 | 198f10a5 | yes |
| http: error: unused variable (#3) | 200 | 129 | 198f10a5 | yes |
| http: error: undefined variable (#1) | 200 | 154 | df797201 | yes |
| http: error: undefined variable (#2) | 200 | 154 | df797201 | yes |
| http: error: undefined variable (#3) | 200 | 154 | df797201 | yes |
| http: error: unknown fragment (#1) | 200 | 97 | b83982bd | yes |
| http: error: unknown fragment (#2) | 200 | 97 | b83982bd | yes |
| http: error: unknown fragment (#3) | 200 | 97 | b83982bd | yes |
| http: error: subscription (#1) | 200 | 106 | 9667ebea | yes |
| http: error: subscription (#2) | 200 | 106 | 9667ebea | yes |
| http: error: subscription (#3) | 200 | 106 | 9667ebea | yes |
| http: error: empty query (#1) | 400 | 997 | f2331813 | yes |
| http: error: empty query (#2) | 400 | 997 | f2331813 | yes |
| http: error: empty query (#3) | 400 | 997 | f2331813 | yes |
| http: error: type definition in the document (#1) | 200 | 115 | fdfa0c5a | yes |
| http: error: type definition in the document (#2) | 200 | 115 | fdfa0c5a | yes |
| http: error: type definition in the document (#3) | 200 | 115 | fdfa0c5a | yes |
| http: error: schema extension in the document (#1) | 500 | 1017 | d72dfb15 | yes |
| http: error: schema extension in the document (#2) | 500 | 1017 | d72dfb15 | yes |
| http: error: schema extension in the document (#3) | 500 | 1017 | d72dfb15 | yes |
| http: error: fragment cycle (#1) | 200 | 144 | 23d06d74 | yes |
| http: error: fragment cycle (#2) | 200 | 144 | 23d06d74 | yes |
| http: error: fragment cycle (#3) | 200 | 144 | 23d06d74 | yes |
| http: same document, other operation (#1) | 200 | 24 | 85d474d2 | yes |
| http: same document, other operation (#2) | 200 | 24 | 85d474d2 | yes |
| http: same document, other operation (#3) | 200 | 24 | 85d474d2 | yes |
| http: document longer than the cache accepts (#1) | 200 | 28900 | f3b82f1d | yes |
| http: document longer than the cache accepts (#2) | 200 | 28900 | f3b82f1d | yes |
| http: document longer than the cache accepts (#3) | 200 | 28900 | f3b82f1d | yes |
| http: variables: unused value sent (#1) | 200 | 24 | 85d474d2 | yes |
| http: variables: unused value sent (#2) | 200 | 24 | 85d474d2 | yes |
| http: variables: unused value sent (#3) | 200 | 24 | 85d474d2 | yes |
| http: directives (#1) | 200 | 21 | fd607b28 | yes |
| http: directives (#2) | 200 | 21 | fd607b28 | yes |
| http: directives (#3) | 200 | 21 | fd607b28 | yes |
| http: directives, other variables (#1) | 200 | 21 | fc4bf5b2 | yes |
| http: directives, other variables (#2) | 200 | 21 | fc4bf5b2 | yes |
| http: directives, other variables (#3) | 200 | 21 | fc4bf5b2 | yes |
| http: error: no query (#1) | 400 | 997 | f2331813 | yes |
| http: error: no query (#2) | 400 | 997 | f2331813 | yes |
| http: error: no query (#3) | 400 | 997 | f2331813 | yes |
| http: error: invalid json (#1) | 400 | 997 | f2331813 | yes |
| http: error: invalid json (#2) | 400 | 997 | f2331813 | yes |
| http: error: invalid json (#3) | 400 | 997 | f2331813 | yes |
| http: get (#1) | 200 | 24 | 85d474d2 | yes |
| http: get (#2) | 200 | 24 | 85d474d2 | yes |
| http: get (#3) | 200 | 24 | 85d474d2 | yes |
| http: graphql content type (#1) | 200 | 24 | 85d474d2 | yes |
| http: graphql content type (#2) | 200 | 24 | 85d474d2 | yes |
| http: graphql content type (#3) | 200 | 24 | 85d474d2 | yes |
| http: batch (#1) | 200 | 194 | 9b2a8493 | yes |
| http: batch (#2) | 200 | 194 | 9b2a8493 | yes |
| http: batch (#3) | 200 | 194 | 9b2a8493 | yes |
| http: error: wrong argument type (#1) | 200 | 128 | 7109d879 | yes |
| http: error: wrong argument type (#2) | 200 | 128 | 7109d879 | yes |
| http: error: wrong argument type (#3) | 200 | 128 | 7109d879 | yes |
| http: error: missing argument (#1) | 200 | 166 | c9460c43 | yes |
| http: error: missing argument (#2) | 200 | 166 | c9460c43 | yes |
| http: error: missing argument (#3) | 200 | 166 | c9460c43 | yes |
| http: error: wrong variable (#1) | 200 | 138 | 646b696d | yes |
| http: error: wrong variable (#2) | 200 | 138 | 646b696d | yes |
| http: error: wrong variable (#3) | 200 | 138 | 646b696d | yes |
| http: error: resolver throws (#1) | 200 | 135 | 9858fb10 | yes |
| http: error: resolver throws (#2) | 200 | 135 | 9858fb10 | yes |
| http: error: resolver throws (#3) | 200 | 135 | 9858fb10 | yes |
| http: error: invalid input (#1) | 200 | 794 | 9468bf53 | yes |
| http: error: invalid input (#2) | 200 | 794 | 9468bf53 | yes |
| http: error: invalid input (#3) | 200 | 794 | 9468bf53 | yes |
| http: viewer (#1) | 200 | 75 | 0072953b | yes |
| http: viewer (#2) | 200 | 75 | 0072953b | yes |
| http: viewer (#3) | 200 | 75 | 0072953b | yes |
| http: many root fields (#1) | 200 | 642 | 10022568 | yes |
| http: many root fields (#2) | 200 | 642 | 10022568 | yes |
| http: many root fields (#3) | 200 | 642 | 10022568 | yes |
| cli: graphql:dump-schema (json) | 0 | 2503038 | 32fcb6bc | yes |
| cli: graphql:dump-schema (sdl) | 0 | 94729 | c1795a46 | yes |
| cli: graphql:debug | 0 | 45242 | 398d7ea5 | yes |
| cli: generated type classes | 0 | 1098367 | c9e2df9f | yes |
| cli: list of generated files | 0 | 6112 | 3dd2d14d | yes |

122 of 122 checks identical.
