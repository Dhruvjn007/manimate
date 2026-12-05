# 31 - Common attacks: SQL injection, XSS, CSRF

Vertical Reel, ~2.6 min. Running example: a shop's login form, product reviews, and "change email" endpoint.

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Three attacks, one root cause: treating user input as code, or trusting the browser blindly | 12 s |
| 2 | SQLi | Vulnerable: string-concatenated query; input ' OR '1'='1 turns WHERE into always-true -> logged in as admin | 24 s |
| 3 | SQLiFix | Parameterised query with $1 placeholders: input stays data | 14 s |
| 4 | XSS | Review text <script>steal(document.cookie)</script> rendered as HTML runs in every visitor's browser | 22 s |
| 5 | XSSFix | Escape output (textContent / template auto-escaping), HttpOnly cookies, CSP header | 16 s |
| 6 | CSRF | Logged into shop; evil page auto-submits a form to /change-email; browser sends the cookie along | 22 s |
| 7 | CSRFFix | SameSite=Lax cookies + CSRF token checked on every write | 16 s |
| 8 | Recap | Next: rate limiting | 10 s |
