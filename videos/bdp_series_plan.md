# Backend Dev Playlist: series plan

Format: vertical 9:16 Reels (1080x1920@30), ~2 min narration (~300 words), burned-in
captions, local Kokoro voice, Indian examples. Same Reel conventions as the system design
playlist (`T.apply(vertical=True)`, stage y in [-1.9, 5.1], x in ±3.6).
Sources: `videos/bdpNN_slug/`. Published: `backend dev playlist/NN - Title.mp4` + `.srt`.
Gates on every video: outline -> script -> preview -> final.

| # | Slug | Title | Code on screen |
|---|------|-------|----------------|
| 01 | bdp01_type_a_url | What happens when you type a URL | - |
| 02 | bdp02_request_lifecycle | Client-server and the request lifecycle | - |
| 03 | bdp03_http_deep_dive | HTTP deep dive: methods, status codes, headers | raw HTTP request |
| 04 | bdp04_http_versions | HTTP/1.1 vs HTTP/2 vs HTTP/3 | - |
| 05 | bdp05_stateless | Stateless vs stateful | - |
| 06 | bdp06_rest | What makes an API RESTful | Express/FastAPI routes |
| 07 | bdp07_endpoint_design | Designing good endpoints | naming, versioning, pagination |
| 08 | bdp08_graphql_vs_rest | GraphQL vs REST | same query both ways |
| 09 | bdp09_grpc | gRPC and Protocol Buffers | .proto file |
| 10 | bdp10_realtime | WebSockets vs polling vs SSE | client code |
| 11 | bdp11_idempotency | Idempotency and retries | idempotency key |
| 12 | bdp12_threads_vs_event_loop | Threads vs event loop | - |
| 13 | bdp13_node_event_loop | Node.js event loop visualized | async ordering puzzle |
| 14 | bdp14_blocking_io | Blocking vs non-blocking I/O | Python asyncio |
| 15 | bdp15_middleware | Middleware and the request pipeline | middleware chain |
| 16 | bdp16_layered_architecture | MVC and layered architecture | folder structure |
| 17 | bdp17_sql_vs_nosql | SQL vs NoSQL | - |
| 18 | bdp18_btree_indexes | How indexes work (B-trees) | EXPLAIN |
| 19 | bdp19_transactions_acid | Transactions and ACID | BEGIN/COMMIT/ROLLBACK |
| 20 | bdp20_isolation_levels | Isolation levels and race conditions | - |
| 21 | bdp21_normalization | Normalization vs denormalization | - |
| 22 | bdp22_n_plus_one | The N+1 query problem | ORM before/after |
| 23 | bdp23_orms | What ORMs hide from you | ORM vs raw SQL |
| 24 | bdp24_connection_pooling | Connection pooling | - |
| 25 | bdp25_migrations | Database migrations | migration file |
| 26 | bdp26_authn_vs_authz | Authentication vs authorization | - |
| 27 | bdp27_sessions_vs_jwt | Sessions vs JWT | JWT sign/verify |
| 28 | bdp28_oauth | OAuth 2.0 flow visualized | - |
| 29 | bdp29_password_hashing | Password hashing with bcrypt | bcrypt |
| 30 | bdp30_cors | CORS explained properly | headers |
| 31 | bdp31_common_attacks | SQL injection, XSS, CSRF | vulnerable vs fixed |
| 32 | bdp32_rate_limiting | Token bucket and sliding window | limiter code |
| 33 | bdp33_caching_layers | Caching layers | cache-aside |
| 34 | bdp34_cache_invalidation | Cache invalidation strategies | - |
| 35 | bdp35_load_balancing | Load balancing algorithms | - |
| 36 | bdp36_scaling | Horizontal vs vertical scaling | - |
| 37 | bdp37_replication_sharding | Replication and sharding | - |
| 38 | bdp38_message_queues | Message queues (Kafka/RabbitMQ) | producer/consumer |
| 39 | bdp39_background_jobs | Background jobs and workers | Celery/BullMQ |
| 40 | bdp40_monolith_microservices | Monolith vs microservices | - |
| 41 | bdp41_gateway_discovery | API gateway and service discovery | - |
| 42 | bdp42_docker | Docker for backend devs | Dockerfile |
| 43 | bdp43_config_secrets | Config and secrets management | .env |
| 44 | bdp44_observability | Logging, monitoring and tracing | - |
| 45 | bdp45_error_handling | Error handling and graceful failures | global error handler |
| 46 | bdp46_testing | Unit vs integration tests | API test |
| 47 | bdp47_cicd | CI/CD pipeline visualized | GitHub Actions YAML |
| 48 | bdp48_shortener_api_db | URL shortener 1: API and database | routes + schema |
| 49 | bdp49_shortener_cache_limits | URL shortener 2: cache and rate limiting | cache-aside + limiter |
| 50 | bdp50_shortener_deploy | URL shortener 3: deploy | Dockerfile + CI |
