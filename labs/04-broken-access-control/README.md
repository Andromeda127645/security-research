# Broken Access Control: IDOR and a Missing API Authorization Check

Target: OWASP Juice Shop (my own lab instance). Tool: OWASP ZAP.
Category: OWASP Top 10 A01 — Broken Access Control.

Access control is about whether you're allowed to do or see a specific thing. A system can correctly check **who you are** (authentication) and still fail to check **whether you're allowed this particular object** (authorization). I found both a working break and a correctly-secured route, which makes a useful contrast.

## Setup
- Registered a throwaway account and logged in.
- The login response returned a **JWT token** plus `"bid":6` (my basket ID) and my email. From then on, my browser sends that token on every request, and it is my identity to the app.

![Login token](01-login-token.png)
![My basket ID](02-my-basket-id.png)

## Finding 1: IDOR on /rest/basket/{id}

**How it works:** the basket is fetched at `/rest/basket/6`. I resent that request in ZAP's Requester, changing the ID to `2`.

**The request:** `GET /rest/basket/2` with my own valid token — nothing malformed, just a changed number.

**Result:** `200 OK` returning another user's basket. The server confirmed my token was valid but never checked that the basket belonged to me.

![IDOR — another user's basket](03-idor-other-basket.png)

- **Evidence it leaves:** almost none. It's a normal 200 OK from an authenticated user — no error, no failed login. That's what makes IDOR dangerous.
- **How to detect it:** look for one account requesting many sequential object IDs in a short window (6, 2, 3, 4...). That enumeration pattern is the signature. Requires application-level logging of which user accessed which object, not just web-server access logs.
- **How to prevent it:** enforce an ownership check on the server for every request — "does this basket belong to the user in this token?" — before returning data.

## Finding 2: Missing authorization on /api/Users

**How it works:** the admin page (`/#/administration`) was blocked in the browser with "you are not allowed to access this page." But the frontend blocking a page doesn't mean the API behind it is protected. I sent `GET /api/Users` directly in ZAP with my normal account's token.

**Result:** `200 OK`, 7,190 bytes — the full user list, including each user's email and **role**. It exposed that the admin account is `admin@juice-sh.op`.

![Admin page blocked in the browser](04-admin-page-blocked.png)
![API returned all users anyway](05-admin-api-users.png)

- **The lesson:** the frontend is not where security lives. Hiding a page in the UI is "security by obscurity." The server endpoint has to enforce the role check itself.
- **Evidence it leaves:** a non-admin token hitting an admin-only API endpoint and getting 200. Again, invisible unless the app logs who called which endpoint.
- **How to prevent it:** require and verify an admin role on the server for `/api/Users` and every admin endpoint, independent of what the UI shows.

## The contrast worth noting
Same app, two access-control decisions: the basket endpoint was broken, the admin **page** route was correctly guarded — but the admin **API** behind it was not. Proving a control works is as much a result as finding one that doesn't; the gap between the guarded page and the open API is exactly where real bugs hide.

## Takeaways
- Authentication ≠ authorization. Validating a token is not the same as checking permission for a specific object or action.
- Client-side restrictions (hidden pages, removed buttons) are not security. Always test the API directly.
- These attacks produce normal-looking 200s, so detection depends on object/endpoint-level logging and spotting enumeration patterns, not on error logs.
