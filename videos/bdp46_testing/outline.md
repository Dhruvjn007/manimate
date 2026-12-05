# 46 - Testing backend code: unit vs integration

Vertical Reel, ~2.4 min. Running example: a coupon discount rule and the POST /orders endpoint.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Friday deploy changes coupon math; FLAT100 now gives Rs 1000 off; nobody noticed until Monday | 14 s |
| 2 | Unit | Unit test: applyCoupon(500, "FLAT100") === 400; runs in ms, no DB | 22 s |
| 3 | Integration | Integration test: real HTTP request to POST /orders with a test DB; checks status + row saved | 26 s |
| 4 | Pyramid | Test pyramid: many unit, fewer integration, few end-to-end; speed vs confidence | 16 s |
| 5 | Fakes | Mock the payment gateway, but use a real (throwaway) Postgres in Docker for integration tests | 16 s |
| 6 | Failure | Flaky tests (shared state, time, order); testing implementation details; 100% coverage with weak asserts | 18 s |
| 7 | Recap | Next: CI/CD pipeline | 10 s |
