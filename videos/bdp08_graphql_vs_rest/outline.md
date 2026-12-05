# 08 - GraphQL vs REST

Vertical Reel, ~2.3 min. Running example: a Swiggy restaurant screen (name, rating, top 3 dishes, delivery ETA).

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Phone screen with 4 widgets; REST needs 3 round trips, data comes back bloated (40 fields used 4) | 16 s |
| 2 | REST | Three GET calls drawn as arrows; responses fat; "over-fetching" and "under-fetching" chips | 20 s |
| 3 | GraphQL | One POST /graphql; query code block shaped like the screen; response JSON mirrors it | 26 s |
| 4 | Schema | Schema with types; resolvers fetch each field from DB/services behind the server | 16 s |
| 5 | Failure | Cost: one innocent query fans out to N+1 resolver calls; HTTP caching harder (all POST to one URL); deep queries need limits | 22 s |
| 6 | WhenNot | Simple CRUD, public cacheable APIs, file uploads: REST. Many clients with different screens: GraphQL | 14 s |
| 7 | Recap | REST: many URLs, fixed shapes; GraphQL: one URL, client picks fields. Next: gRPC | 10 s |
