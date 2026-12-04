Schema: attribute. Variants compared with `baseline`: optimized, cached.

| check | status / exit code | bytes | md5 | identical |
|---|--:|--:|---|---|
| http: attr-entity (#1) | 200 | 254 | e927f578 | yes |
| http: attr-entity (#2) | 200 | 254 | e927f578 | yes |
| http: attr-entity (#3) | 200 | 254 | e927f578 | yes |
| http: attr-list (#1) | 200 | 10958 | 493c921e | yes |
| http: attr-list (#2) | 200 | 10958 | 493c921e | yes |
| http: attr-list (#3) | 200 | 10958 | 493c921e | yes |
| http: attr-mutation (#1) | 200 | 127 | c328bd2e | yes |
| http: attr-mutation (#2) | 200 | 127 | c328bd2e | yes |
| http: attr-mutation (#3) | 200 | 127 | c328bd2e | yes |
| http: ping (#1) | 200 | 24 | 85d474d2 | yes |
| http: ping (#2) | 200 | 24 | 85d474d2 | yes |
| http: ping (#3) | 200 | 24 | 85d474d2 | yes |
| http: introspection (#1) | 200 | 1534713 | 8a56a19f | yes |
| http: introspection (#2) | 200 | 1534713 | 8a56a19f | yes |
| http: introspection (#3) | 200 | 1534713 | 8a56a19f | yes |
| http: typename (#1) | 200 | 35 | 3d16d6f0 | yes |
| http: typename (#2) | 200 | 35 | 3d16d6f0 | yes |
| http: typename (#3) | 200 | 35 | 3d16d6f0 | yes |
| http: type lookup (#1) | 200 | 13757 | 5ed344e8 | yes |
| http: type lookup (#2) | 200 | 13757 | 5ed344e8 | yes |
| http: type lookup (#3) | 200 | 13757 | 5ed344e8 | yes |
| http: aliases and fragments (#1) | 200 | 43 | dc84d365 | yes |
| http: aliases and fragments (#2) | 200 | 43 | dc84d365 | yes |
| http: aliases and fragments (#3) | 200 | 43 | dc84d365 | yes |
| http: two operations (#1) | 200 | 21 | fc4bf5b2 | yes |
| http: two operations (#2) | 200 | 21 | fc4bf5b2 | yes |
| http: two operations (#3) | 200 | 21 | fc4bf5b2 | yes |
| http: error: syntax (#1) | 200 | 113 | c92c549d | yes |
| http: error: syntax (#2) | 200 | 113 | c92c549d | yes |
| http: error: syntax (#3) | 200 | 113 | c92c549d | yes |
| http: error: unknown field (#1) | 200 | 129 | 0a42d023 | yes |
| http: error: unknown field (#2) | 200 | 129 | 0a42d023 | yes |
| http: error: unknown field (#3) | 200 | 129 | 0a42d023 | yes |
| http: error: unknown argument (#1) | 200 | 152 | 8515f163 | yes |
| http: error: unknown argument (#2) | 200 | 152 | 8515f163 | yes |
| http: error: unknown argument (#3) | 200 | 152 | 8515f163 | yes |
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
| http: error: fragment cycle (#1) | 200 | 144 | eafeb64b | yes |
| http: error: fragment cycle (#2) | 200 | 144 | eafeb64b | yes |
| http: error: fragment cycle (#3) | 200 | 144 | eafeb64b | yes |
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
| http: batch (#1) | 200 | 198 | e2e87e0a | yes |
| http: batch (#2) | 200 | 198 | e2e87e0a | yes |
| http: batch (#3) | 200 | 198 | e2e87e0a | yes |
| http: error: wrong argument type (#1) | 200 | 117 | 009bfd30 | yes |
| http: error: wrong argument type (#2) | 200 | 117 | 009bfd30 | yes |
| http: error: wrong argument type (#3) | 200 | 117 | 009bfd30 | yes |
| http: error: missing argument (#1) | 200 | 167 | f23138a1 | yes |
| http: error: missing argument (#2) | 200 | 167 | f23138a1 | yes |
| http: error: missing argument (#3) | 200 | 167 | f23138a1 | yes |
| http: error: wrong variable (#1) | 200 | 174 | 4fb4da0b | yes |
| http: error: wrong variable (#2) | 200 | 174 | 4fb4da0b | yes |
| http: error: wrong variable (#3) | 200 | 174 | 4fb4da0b | yes |
| http: error: invalid enum (#1) | 200 | 170 | d4dfa1ae | yes |
| http: error: invalid enum (#2) | 200 | 170 | d4dfa1ae | yes |
| http: error: invalid enum (#3) | 200 | 170 | d4dfa1ae | yes |
| http: error: invalid input (#1) | 200 | 234 | a0d80dfe | yes |
| http: error: invalid input (#2) | 200 | 234 | a0d80dfe | yes |
| http: error: invalid input (#3) | 200 | 234 | a0d80dfe | yes |
| http: deep (#1) | 200 | 43 | fbaa88bb | yes |
| http: deep (#2) | 200 | 43 | fbaa88bb | yes |
| http: deep (#3) | 200 | 43 | fbaa88bb | yes |
| http: many root fields (#1) | 200 | 814 | 46134b97 | yes |
| http: many root fields (#2) | 200 | 814 | 46134b97 | yes |
| http: many root fields (#3) | 200 | 814 | 46134b97 | yes |
| cli: graphql:dump-schema (json) | 0 | 4974020 | d9db6b69 | yes |
| cli: graphql:dump-schema (sdl) | 0 | 263637 | 4328c2dc | yes |
| cli: graphql:debug | 0 | 74420 | 3d23ecd7 | yes |
| cli: generated type classes | 0 | 2833658 | 0fc1df49 | yes |
| cli: list of generated files | 0 | 19248 | 998c7691 | yes |

122 of 122 checks identical.
