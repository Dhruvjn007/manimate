# 28 - OAuth 2.0 flow visualized

Vertical Reel, ~2.5 min. Running example: a calendar app that wants to read your Google Calendar ("Continue with Google").

| # | Scene | On screen | Time |
|---|-------|-----------|------|
| 1 | Hook | Old way: app asks for your Google password -> full access to everything, forever | 14 s |
| 2 | Valet | Valet key: can drive, can't open the boot. OAuth gives a limited, expiring key | 14 s |
| 3 | Flow1 | Lifelines Browser / App / Google: redirect with client_id + scope; user logs in at Google + consents "read calendar" | 24 s |
| 4 | Flow2 | Google redirects back ?code=x; app backend swaps code + secret for access token (back channel); app calls API with token | 26 s |
| 5 | Why | Why a code first: the URL passes through the browser; the token never does. PKCE for mobile/SPA | 16 s |
| 6 | Failure | Skip the state check or allow any redirect_uri -> attackers inject their code / steal it | 16 s |
| 7 | WhenNot | OIDC adds an ID token for "log in with"; use a library, never hand-roll | 12 s |
| 8 | Recap | Next: password hashing with bcrypt | 10 s |
