# 42 - Docker for backend devs

Vertical Reel, ~2.4 min. Running example: a Node.js orders API.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | "Works on my machine": Node 20 on laptop, Node 16 on server, missing system lib -> crash | 14 s |
| 2 | Container | Shipping-container analogy -> image = app + runtime + libs, container = running image; VM vs container stack | 22 s |
| 3 | Dockerfile | FROM node:20-slim, WORKDIR, COPY package*.json, RUN npm ci, COPY ., EXPOSE, CMD | 26 s |
| 4 | Layers | Layer cache: deps layer reused when only code changes -> 3 s rebuild instead of 2 min | 16 s |
| 5 | Run | docker build -t orders-api . ; docker run -p 3000:3000 ; compose with Postgres + Redis | 18 s |
| 6 | Failure | Huge images, secrets baked into image, running as root, data lost when container is deleted (use volumes) | 18 s |
| 7 | Recap | Next: config and secrets | 10 s |
