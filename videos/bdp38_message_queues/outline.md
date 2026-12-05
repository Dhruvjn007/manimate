# 38 - Message queues with Kafka / RabbitMQ basics

Vertical Reel, ~2.5 min. Running example: "order placed" fanning out to SMS, email, invoice, analytics.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Order API calls 4 services in a row; SMS provider down -> the whole order fails | 16 s |
| 2 | Queue | Producer -> queue -> consumer; order API just drops a message and replies; consumers work at their own pace | 22 s |
| 3 | Code | Producer: channel.publish("orders", msg); consumer: consume -> handle -> ack | 24 s |
| 4 | Kinds | RabbitMQ: queue, message deleted on ack, routing. Kafka: append-only log, consumers track offsets, replay | 22 s |
| 5 | Failure | Consumer crashes mid-message: no ack -> redelivered -> handlers must be idempotent; poison message -> dead-letter queue | 20 s |
| 6 | WhenNot | Needs an answer right now (price, login) -> just call it; queues add delay and moving parts | 12 s |
| 7 | Recap | Next: background jobs and workers | 10 s |
