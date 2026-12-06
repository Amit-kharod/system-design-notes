# Episode 6: HTTP Status Codes, Headers & Cookies

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 6. The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [HTTP Status Codes, Headers & Cookies Explained (System Design Ki Pathshala Ep 6)](https://youtu.be/NPbAgb-joSk) (public since Mon 30 Nov 2026, 8:30 PM IST)
- PDF of these notes: [ep06-status-headers-cookies.pdf](ep06-status-headers-cookies.pdf)
- Previous episode: [Ep 5: How HTTP Works](../ep05-http/README.md) · Next: [Ep 7: HTTP versions](../ep07-http-versions/README.md)

The running example is the same as in Ep 5: a laptop on home WiFi, Chrome, and **instagram.com/virat.kohli**. Every response shown here is real: fetched with `curl -sI` / `curl -si` on Sat 28 Nov 2026 between 9:40 and 9:55 AM IST, logged out, from Instagram, Google, Wikipedia and GitHub. The 5xx story is Cloudflare's own post-mortem of 18 Nov 2025. Things marked **EXAMPLE** are made up to explain an idea: the Instagram-like app actions with 200, 201 and 204 (Instagram's own app API is not public), the "abc" date, the parcel, token 47, the login cookie's value `8f3a...c21` and the session timeline in the interview round.

## In one minute

- Every HTTP response starts with a **status line**, and in it a **status code**: three digits (100 to 599) that say what happened to your request. **The first digit is the family.**
- **1xx** "wait, the work is going on" · **2xx** "done" · **3xx** "what you asked for is elsewhere" · **4xx** "the mistake is in the request" · **5xx** "the mistake is in the server". So **404 is your fault, 500 is theirs.**
- **2xx:** open a profile (GET) → **200 OK**; comment (POST) → **201 Created**; follow (PUT) → **204 No Content** (done, nothing to send back).
- **3xx:** the new address comes in the **`Location`** header. `instagram.com` → **301 Moved Permanently** → `www.instagram.com` (the browser remembers it). Your DMs while logged out → **302** → the login page, and back after login (not remembered).
- **4xx:** **400** badly made request · **401** "who are you?" (log in and retry) · **403** "I know you, not allowed" (logging in again won't help) · **404** not there · **429** too many requests.
- **5xx**, the restaurant: the **gateway** (Cloudflare, an AWS load balancer) is the waiter, the **app server** is the kitchen. **500** the server's own code failed · **502** the waiter got a bad answer · **503** the kitchen is not taking orders · **504** no answer in time (AWS: 60 s by default).
- **Headers** are the notes on the parcel: **`Content-Type`** (what), **`Content-Length`** (how much), **`Cache-Control`** (how to keep it: `max-age` in seconds, `no-store` = keep nothing). **`ETag`** + `If-None-Match` → **304 Not Modified**, no body downloaded again.
- **HTTP is stateless.** A **cookie** is a token: at login the server sends **`Set-Cookie`** with a **session ID**, keeps "ID → user" in its list, and the browser sends it back in a **`Cookie`** header on every request. **`Max-Age`** sets how long it lives; **`HttpOnly`**, **`Secure`** and **`SameSite`** protect it, because whoever holds it **is you** to the server.

## 1. The first line: the status code

You click an old link and the page says **404 Not Found**. That number is not decoration. The server puts a number like it in the **first line of every response**, and it says what happened to your request.

Open Virat Kohli's profile on Instagram, and the first line of the answer is (`curl -v --http1.1`, 28 Nov 2026):

```http
HTTP/1.1 200 OK
```

That is the **status line**: the version, the **status code**, and a few words for humans (Ep 5). The code ([RFC 9110 §15](https://www.rfc-editor.org/rfc/rfc9110#section-15)):

- is always **three digits**, from **100 to 599**;
- its **first digit is its family** (the RFC says "class"). The other two digits only pick a code inside the family.

![The status line and the five families](diagrams/01-status-families.svg)

| Family | Name in the RFC | In plain words | Codes in this episode |
|---|---|---|---|
| **1xx** | Informational | "wait, the work is going on" | rarely seen; `101 Switching Protocols` |
| **2xx** | Successful | "done" | 200, 201, 204 |
| **3xx** | Redirection | "what you asked for is elsewhere" | 301, 302, 304 |
| **4xx** | Client Error | "the mistake is in the request" | 400, 401, 403, 404, 429 |
| **5xx** | Server Error | "the mistake is in the server" | 500, 502, 503, 504 |

> **Beyond the video: the 471 rule, and HTTP/2's missing "OK".** A client does not need to know every code. If it gets one it has never seen, it must treat it as the **x00 of its family**: RFC 9110's own example is a `471`, which a client handles like a `400` ([RFC 9110 §15](https://www.rfc-editor.org/rfc/rfc9110#section-15)). That is why the first digit matters most. And the words after the code (the "reason phrase", like `OK`) are only for humans: clients must ignore them, and HTTP/2 and HTTP/3 do not send them at all. That is why `curl` shows `HTTP/2 200` with no `OK` ([RFC 9110 §15.1](https://www.rfc-editor.org/rfc/rfc9110#section-15.1), [RFC 9113 §8.3.2](https://www.rfc-editor.org/rfc/rfc9113#section-8.3.2)).

## 2. 2xx: it worked

Three common success codes, on three actions of an app like Instagram (EXAMPLE: this is how a REST API answers; Instagram's own app API is not public). The methods are the ones from Ep 5.

| Action | Method | Code | Meaning |
|---|---|---|---|
| Open someone's profile | `GET` | **200 OK** | it worked; the profile is in the body ([§15.3.1](https://www.rfc-editor.org/rfc/rfc9110#section-15.3.1)) |
| Comment on a post | `POST` | **201 Created** | something **new** was made: the comment ([§15.3.2](https://www.rfc-editor.org/rfc/rfc9110#section-15.3.2)) |
| Follow someone | `PUT` | **204 No Content** | done, but nothing to send back: the body is **0 bytes** ([§15.3.5](https://www.rfc-editor.org/rfc/rfc9110#section-15.3.5)) |

![Three 2xx codes on three actions](diagrams/02-success-codes.svg)

A real API that does exactly this is **GitHub's**: `GET /users/torvalds` answered `HTTP/2 200` on 28 Nov 2026; its docs give **201** for "Create an issue comment" ([docs](https://docs.github.com/en/rest/issues/comments)) and **204** for "Follow a user", `PUT /user/following/{username}` ([docs](https://docs.github.com/en/rest/users/followers)).

> **Beyond the video: 201 has a `Location` too.** A `201 Created` usually carries a `Location` header with the address of the new thing (for example the new comment's URL), so the client can go straight to it ([RFC 9110 §15.3.2](https://www.rfc-editor.org/rfc/rfc9110#section-15.3.2)). Another common 2xx is `202 Accepted`: "I took your job, but it is not done yet", used for slow work that runs in the background ([§15.3.3](https://www.rfc-editor.org/rfc/rfc9110#section-15.3.3)).

## 3. 3xx: it is somewhere else

Think of a shop that has moved. At the old place hangs a board: "now at the new address". A 3xx response is that board, and the server writes the new address in a header called **`Location`**: a header is a note stuck on the response ([RFC 9110 §10.2.2](https://www.rfc-editor.org/rfc/rfc9110#section-10.2.2)).

### 301 Moved Permanently

You type `instagram.com`, but the page really comes from `www.instagram.com`. In between, the server sent a 301:

```text
$ curl -sI https://instagram.com/
HTTP/2 301
location: https://www.instagram.com/
content-type: text/html; charset="utf-8"
content-length: 0
```

**301 = moved for good** ([§15.4.2](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.2)). Chrome hides the `www` in the address bar; click the bar and you see the full `https://www.instagram.com/`.

### 302 Found: "go there for now"

Open your Instagram **DMs** (Direct Messages) while logged out:

```text
$ curl -sI https://www.instagram.com/direct/inbox/
HTTP/2 302
location: https://www.instagram.com/accounts/login/?next=https%3A%2F%2Fwww.instagram.com%2Fdirect%2Finbox%2F%3F__coig_login%3D1
content-length: 0
```

The `Location` is the **login page**, and its `next=` part holds the address you wanted (`%3A%2F%2F` is just `://` written safely for an address). After you log in, Instagram sends you **back to your DMs**. The move is only for now, so it is a **302** ([§15.4.3](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.3)).

![301 and 302 on Instagram](diagrams/03-redirects.svg)

**Why the difference matters.** A browser **remembers a 301** and next time goes straight to the new address without asking the old one. A 302 is not remembered unless the server says so ([RFC 9110 §15.4.2-3](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.2); [MDN, Redirections in HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Redirections)). So a 301 is a promise: if you send one by mistake, browsers keep following it.

Other real redirects the same morning: `http://google.com/` → `HTTP/1.1 301` to `http://www.google.com/` with `Cache-Control: public, max-age=2592000` (remember it for 30 days); `https://github.com/settings/profile` logged out → `302` to `/login?return_to=...`, the same trick as Instagram's `next=`.

> **Beyond the video: 307 and 308.** Old browsers turned a POST into a GET when they followed a 301 or 302, and the RFC still allows it ([§15.4.2](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.2)). When the **method must not change**, servers use **307 Temporary Redirect** and **308 Permanent Redirect**: the same as 302 and 301, but the browser must repeat the same method and body at the new address ([§15.4.8](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.8), [§15.4.9](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.9)). An API that moves `POST /payments` should send 308, not 301. The third 3xx in this episode, **304 Not Modified**, is not a move at all; it is about the cache (section 6).

## 4. 4xx: the mistake is in the request

The 4 family says: **the mistake is on your side**, in the request. The 5 family says: the request was fine, **the server failed** ([RFC 9110 §15.5](https://www.rfc-editor.org/rfc/rfc9110#section-15.5), [§15.6](https://www.rfc-editor.org/rfc/rfc9110#section-15.6)). In short: **404 is your fault, 500 is theirs.**

![Your side and their side](diagrams/04-your-side-their-side.svg)

**400 Bad Request**: the request itself is badly made, for example the app sent `"abc"` in a date field (EXAMPLE) ([§15.5.1](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.1)).

**401 and 403: the office gate.**

- You walk up **without your ID card**. The guard asks: **who are you?** That is **401 Unauthorized**: the server does not know who you are, because there is no valid login ([§15.5.2](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.2)).
- You **have** your card and the guard knows you, but you are walking into the **server room**, where your card has no entry. That is **403 Forbidden**: the server knows you, but you are not allowed ([§15.5.4](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.4)).

![401 vs 403 at the office gate](diagrams/05-401-vs-403.svg)

A real 401, from GitHub's API with no login:

```text
$ curl -si https://api.github.com/user
HTTP/2 401
content-type: application/json; charset=utf-8

{ "message": "Requires authentication", "documentation_url": "https://docs.github.com/rest", "status": "401" }
```

**404 Not Found**: what you asked for does not exist. Open a Wikipedia article that was never written, such as `en.wikipedia.org/wiki/Codeman_this_page_does_not_exist_xyz`: the page says Wikipedia "does not have an article with this exact name", and the status is `HTTP/2 404` ([§15.5.5](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.5)). (Not every site does this: a made-up Instagram path came back **200**, because Instagram reads it as a username page. That is why the example is Wikipedia.)

**429 Too Many Requests**: too many requests in a short time ([RFC 6585 §4](https://www.rfc-editor.org/rfc/rfc6585#section-4)). Claude's **API** (Application Programming Interface: the road through which programs talk to Claude) has limits per minute; go over them and the answer is `429`, with the error type `rate_limit_error` ([Claude API errors](https://platform.claude.com/docs/en/api/errors), [rate limits](https://platform.claude.com/docs/en/api/rate-limits)).

> **Beyond the video: 404 instead of 403, and 400 vs 422.** GitHub answers **404**, not 403, when you ask for a private repository you cannot see: a 403 would tell a stranger that the repository exists ([GitHub docs, Troubleshooting the REST API](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api)). The RFC allows exactly this: a server that wants to hide a forbidden thing may answer 404 ([§15.5.4](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.4)). And many APIs answer the "abc" date with **422 Unprocessable Content** instead of 400: the request is well formed (valid JSON), only a value in it is wrong ([§15.5.21](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.21)). 400 is the general code; 422 is more exact. A 429 or 503 may come with **`Retry-After`**, the number of seconds to wait before trying again ([§10.2.3](https://www.rfc-editor.org/rfc/rfc9110#section-10.2.3)); a good client waits that long instead of hammering the server.

## 5. 5xx: the request was fine, the server failed

Think of a **restaurant**. The **waiter** takes your order to the **kitchen** and brings the food back.

- On the web, the waiter is the **gateway**: the server that stands **in front**. For example **Cloudflare**, which stands in front of millions of websites, or the **load balancer** of **AWS** (Amazon Web Services), which spreads requests over many servers behind it.
- The kitchen is the **app server** behind it: your code and your database.

![Where each 5xx comes from](diagrams/06-gateway-5xx.svg)

| Code | In the restaurant | What it means ([RFC 9110 §15.6](https://www.rfc-editor.org/rfc/rfc9110#section-15.6)) |
|---|---|---|
| **500 Internal Server Error** | something went wrong in the kitchen | the server's own code hit a condition it did not expect |
| **502 Bad Gateway** | the waiter got a wrong answer from the kitchen | the gateway got an invalid answer from the server behind it, or that server closed the connection mid-way |
| **503 Service Unavailable** | the kitchen says "no orders now" | too much load, or maintenance; it should pass |
| **504 Gateway Timeout** | the waiter waited, and no food came | the gateway got no answer in time. An AWS load balancer waits **60 seconds** by default, then answers 504 |

The AWS facts are from its docs: the Application Load Balancer itself generates the 502 when the server behind it sends a malformed answer or closes the connection (a TCP RST or FIN) during the request, and the 504 when nothing comes back before the idle timeout, 60 s by default ([AWS, Troubleshoot your Application Load Balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html), [load balancer attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html)). Cloudflare's docs explain its own 502 and 504 pages the same way ([Cloudflare, Error 502 or 504](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/error-502-504/)).

### A real 500: Cloudflare, 18 November 2025

That day the waiter itself broke ([Cloudflare's post-mortem](https://blog.cloudflare.com/18-november-2025-outage/)):

1. Cloudflare's **Bot Management** uses a **feature file** to catch **bots** (automatic fake visitors). It usually holds about **60** entries; the proxy's code had a **limit of 200**.
2. That day the file was built wrong and grew to **more than 200** entries.
3. The proxy's code did not expect that. It **crashed** (in Rust: `called Result::unwrap() on an Err value`), and requests got **500** errors.
4. From about **4:50 PM to 8:00 PM IST** (11:20 to 14:30 UTC, the main impact; all normal by 17:06 UTC, 10:36 PM IST), many websites behind Cloudflare, among them **X** and **ChatGPT**, showed errors ([Business Today](https://www.businesstoday.in/technology/story/major-outage-at-cloudflare-takes-down-x-chatgpt-and-other-services-502674-2025-11-18), [PCWorld](https://www.pcworld.com/article/2976097/worldwide-cloudflare-outage-disrupts-x-chatgpt-paypal-uber-and-other-sites.html)).

![Cloudflare's outage of 18 Nov 2025](diagrams/07-cloudflare-outage.svg)

> **Beyond the video: why one file broke so much.** The post-mortem traces the bad file to a change in database permissions, which made the query that builds the file return duplicate rows. The file is rebuilt every few minutes and pushed to every machine, so a bad copy spreads everywhere quickly. Two lessons for system design: **treat your own config files like user input** (check them before use, and keep the last good copy when the new one fails the check), and **a limit should fail softly** (drop the extra entries and raise an alert) instead of crashing the process. Also note the wording: a 500 "from Cloudflare" was a 500 made **inside the gateway**, not by the websites' own kitchens; from the user's side, it looks the same.

> **Beyond the video: more 5xx facts.** AWS's load balancer answers **503** by itself when no healthy server is registered behind it ([AWS troubleshooting](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html)). Claude's API uses a non-standard **529** (`overloaded_error`) when the service is overloaded ([Claude API errors](https://platform.claude.com/docs/en/api/errors)). For retries, the rule from Ep 5 still holds: a 502, 503 or 504 on a **GET** can be retried (with a growing wait), a POST only with an idempotency key.

## 6. Headers: notes on the response

**Headers** are the notes written on a response. Think of an Amazon parcel: it says **"Fragile"**, and a sticker gives the **weight** (EXAMPLE). Headers tell the same things: **what is inside, how much, and how to keep it**.

Ask for Google's logo with curl (28 Nov 2026):

```text
$ curl -sI https://www.google.com/images/branding/googlelogo/2x/googlelogo_color_272x92dp.png
HTTP/2 200
content-type: image/png
content-length: 13504
cache-control: private, max-age=31536000
last-modified: Tue, 22 Oct 2019 18:30:00 GMT
```

![Headers as the notes on a parcel](diagrams/08-headers-parcel.svg)

| Header | Here | Meaning |
|---|---|---|
| `Content-Type` | `image/png` | **what** is in the body: an image (PNG, Portable Network Graphics), not a web page ([§8.3](https://www.rfc-editor.org/rfc/rfc9110#section-8.3)) |
| `Content-Length` | `13504` | **how much**: 13,504 bytes, about 13 KB (kilobytes), so the browser knows where the body ends ([§8.6](https://www.rfc-editor.org/rfc/rfc9110#section-8.6)) |
| `Cache-Control` | `private, max-age=31536000` | **how to keep it** (below) |

**The cache.** A browser keeps a **copy** of what it has fetched; that copy is the **cache**. `Cache-Control: max-age` says for **how many seconds** the copy is fresh ([RFC 9111 §5.2.2.1](https://www.rfc-editor.org/rfc/rfc9111#section-5.2.2.1)):

> **Worked example.** 31,536,000 s ÷ 60 = 525,600 min ÷ 60 = 8,760 h ÷ 24 = **365 days**. So for a whole year the browser does not ask for this logo again. `private` means only your browser may keep it, not a shared cache on the way.

**Instagram's page says the opposite:**

```text
cache-control: private, no-cache, no-store, must-revalidate
```

**`no-store`** = keep **no copy at all** ([RFC 9111 §5.2.2.5](https://www.rfc-editor.org/rfc/rfc9111#section-5.2.2.5)), because your feed changes every time.

### ETag and 304 Not Modified

Wikipedia's homepage sits in between: it may be kept for **one hour**, and it carries an **ETag** (entity tag), a short ID for **this version** of the page ([§8.8.3](https://www.rfc-editor.org/rfc/rfc9110#section-8.8.3)):

```text
$ curl -sI -H "Accept-Encoding: gzip, br" https://www.wikipedia.org/
HTTP/2 200
cache-control: s-maxage=86400, must-revalidate, max-age=3600
etag: W/"1dd93-660f44c3396c0"
content-encoding: gzip
content-length: 29095
```

`max-age=3600` = 3,600 s = **1 hour**. After that hour, the browser does not download the page blindly. It **asks**: "has the version with this ETag changed?" It sends the ETag back in **`If-None-Match`**:

```text
$ curl -sI -H 'If-None-Match: W/"1dd93-660f44c3396c0"' https://www.wikipedia.org/
HTTP/2 304
etag: W/"1dd93-660f44c3396c0"
```

**304 Not Modified**: not changed, keep using your copy. A 304 has **no body** ([§13.1.2](https://www.rfc-editor.org/rfc/rfc9110#section-13.1.2), [§15.4.5](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.5)), so the page (29,095 bytes compressed, 122,259 unpacked) is **not downloaded again**.

![ETag, If-None-Match and 304](diagrams/09-etag-304.svg)

> **Beyond the video: the rest of the cache words.** `no-cache` does **not** mean "don't cache": it means "you may keep a copy, but ask me (revalidate) before every use" ([RFC 9111 §5.2.2.4](https://www.rfc-editor.org/rfc/rfc9111#section-5.2.2.4)). `s-maxage` is a `max-age` only for **shared caches** such as a CDN (Content Delivery Network) on the way: Wikipedia lets those keep the page a day (86,400 s), browsers only an hour. `must-revalidate` = once stale, never use it without asking. The `W/` in front of the ETag means a **weak** validator: the same meaning, maybe not byte-for-byte the same (for example compressed differently). Google's logo carries `Last-Modified` instead of an ETag; the browser can ask with `If-Modified-Since` and get the same 304. A common trick for files that live a year: put the version in the file name (`app.3f9a1c.js`), so a new version is simply a new address.

## 7. Cookies: how a stateless server remembers you

### HTTP forgets you

**HTTP is stateless**: the server looks at each request **on its own** and does not remember who sent the one before ([RFC 9110 §3.3](https://www.rfc-editor.org/rfc/rfc9110#section-3.3)). So how does Instagram know that the person opening the feed and the person liking a reel are both **you**?

**The shoe counter.** At a temple or a gurudwara you hand in your shoes and get a **token**, say **number 47** (EXAMPLE). When you come back you show the token and get your shoes. The man at the counter does not remember your face, only the token's number.

### The cookie is that token

1. You log in on instagram.com with your username and password (a POST).
2. The server checks them and sends back a header, **`Set-Cookie`**, with a long random string: the **session ID**, the token number of **this login**.
3. The server writes down **which user this ID belongs to**. The browser saves the cookie **for instagram.com**.
4. Now you open the feed, like a reel, send a DM: on **every** request the browser **adds a `Cookie` header by itself**, with the same session ID.
5. The server looks the ID up in its list and knows: **it's you** ([RFC 6265 §3](https://www.rfc-editor.org/rfc/rfc6265#section-3), [§3.1](https://www.rfc-editor.org/rfc/rfc6265#section-3.1)).

```http
HTTP/2 200
set-cookie: sessionid=8f3a...c21; Secure; HttpOnly
```

```http
GET / HTTP/2
host: www.instagram.com
cookie: sessionid=8f3a...c21
```

![Set-Cookie once, then Cookie on every request](diagrams/10-cookie-login.svg)

The value `8f3a...c21` is an EXAMPLE. The name `sessionid` is what developers report for Instagram's login cookie; Meta does not document it. You can see your own in Chrome: DevTools → **Application** → **Cookies** → `https://www.instagram.com` (never share the value).

### How long it lives, and why it must be protected

**`Max-Age`** says how many seconds a cookie lives ([RFC 6265 §4.1.2.2](https://www.rfc-editor.org/rfc/rfc6265#section-4.1.2.2)). Instagram sends **two cookies even before you log in**, and both live 400 days:

```text
$ curl -sI https://www.instagram.com/          (values cut)
set-cookie: csrftoken=...; expires=Sun, 02-Jan-2028 04:10:42 GMT; Max-Age=34560000; path=/; domain=.instagram.com; secure
set-cookie: mid=...; expires=Sun, 02-Jan-2028 04:10:42 GMT; Max-Age=34560000; path=/; domain=.instagram.com; secure; httponly
```

> **Worked example.** 34,560,000 s ÷ 86,400 s in a day = **400 days**. Sent on 28 Nov 2026, so they expire on 2 Jan 2028, exactly what `expires=` says.

So you stay logged in **until the login cookie expires or you log out**. That has a dark side: **whoever holds your session cookie is you** to the server, **without your password** ([OWASP, Session hijacking](https://owasp.org/www-community/attacks/Session_hijacking_attack)). That is why such cookies carry **flags**:

| Flag | What it does | What it stops |
|---|---|---|
| **`HttpOnly`** | the page's JavaScript cannot read the cookie ([RFC 6265 §4.1.2.6](https://www.rfc-editor.org/rfc/rfc6265#section-4.1.2.6)) | a bad script injected into the page cannot steal it ([OWASP, HttpOnly](https://owasp.org/www-community/HttpOnly)) |
| **`Secure`** | sent only over **HTTPS** (HTTP Secure, the encrypted connection) ([§4.1.2.5](https://www.rfc-editor.org/rfc/rfc6265#section-4.1.2.5)) | someone on the same WiFi reading it off plain HTTP |
| **`SameSite`** | not sent when **another website** makes a request to this site behind your back ([MDN, Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)) | a different site using your login to act for you |

![Max-Age and the three flags](diagrams/11-cookie-flags.svg)

There is another way to keep users logged in, **JWT** (JSON Web Token, [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519)), where the server does not need to keep this list. That gets its own episode later.

> **Beyond the video: Domain, Path, and the 400-day cap.** `domain=.instagram.com` sends the cookie to every subdomain of instagram.com too; `path=/` sends it for every path ([RFC 6265 §4.1.2.3-4](https://www.rfc-editor.org/rfc/rfc6265#section-4.1.2.3)). When both `Max-Age` and `Expires` are present, `Max-Age` wins (§5.3). The update of the cookie rules now being written (RFC 6265bis) lets browsers cap a cookie's life at **400 days**, and Chrome does, so 400 days is the longest a cookie can live there: Instagram asks for exactly the maximum. `SameSite` comes from that update too; its values are `Strict` (never on requests started by another site), `Lax` (only when you follow a link to the site; Chrome's default when no value is given) and `None` (always, and then `Secure` is required).

> **Beyond the video: logout, and building sessions well.** Logging out must **delete the row on the server**, not only the cookie in the browser: otherwise a stolen copy keeps working. Make session IDs long and random (at least 128 bits from a secure random generator), make a **new** ID at login (so an ID planted before login is useless), give sessions an idle timeout and an absolute timeout, and store the list somewhere every app server can reach (a database or a cache like Redis), so it does not matter which server behind the load balancer gets the request.

**Recap.** First the status code, then the headers, then the body. The first digit is the family: **2 done, 3 go elsewhere, 4 your side, 5 their side**. And the cookie tells the server on every request: **this is you**.

## 8. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Common topic**: it appears on many interview preparation lists.
- **Our question**: written by us to test the idea.

The first three are the video's interview round. Try each one before you read the answer.

### From the video

**1. What is the difference between 401 and 403?**

*Reported · Saviynt · Software Developer · on campus · Glassdoor review dated 6 Aug 2025.* The candidate was asked the "difference between 401 and 403 status codes". [The review](https://www.glassdoor.com.mx/Entrevista/Saviynt-Entrevista-E610432-RVW91807821.htm)

| | 401 Unauthorized | 403 Forbidden |
|---|---|---|
| The server... | does **not know who you are** | **knows** who you are |
| Why | no login, a wrong token, or the session expired | you have no permission for this |
| Retry with a correct login? | **works** | **changes nothing** |
| Office gate | no ID card: "who are you?" | ID card, but no entry to the server room |

A strong answer adds: the name "Unauthorized" is historical; 401 really means **unauthenticated**, and the server must send a `WWW-Authenticate` header saying how to log in ([RFC 9110 §15.5.2](https://www.rfc-editor.org/rfc/rfc9110#section-15.5.2)). And some APIs send 404 instead of 403 to hide that a private thing exists (section 4, Beyond the video).

**2. Your app has a load balancer in front. Users sometimes get 502, sometimes 504. What is the difference, and where do you look?**

*Our question · system design.*

Both codes are made **by the load balancer itself**, but the problem is in the **app server behind it**.

- **502 Bad Gateway = a bad answer**: the app server sent something invalid, or closed the connection in the middle. Look at **crashes and restarts**: out-of-memory kills, a deploy restarting servers, error logs, and keep-alive timeouts (the app server closing idle connections the load balancer still thinks are open).
- **504 Gateway Timeout = no answer in time** (AWS's default: 60 s). The server is alive but slow. Look at **slow database queries** (a database query = asking the database for data) and **slow calls** to other services; then add indexes, timeouts shorter than the load balancer's, and background jobs for slow work.

![502 vs 504 behind a load balancer](diagrams/12-502-vs-504.svg)

**3. Design a login-session system: create a session, renew it, and count how many are active.**

*Reported · Deliveroo · L6 Staff Engineer · India · May 2025 · LeetCode Discuss.* The candidate described a coding round on session-based authentication with generate, renew and count. [The post](https://leetcode.com/discuss/post/6857757/deliveroo-interview-experience-l6-staff-wmn08/). It is nearly [LeetCode 1797, Design Authentication Manager](https://leetcode.com/problems/design-authentication-manager/).

The video's puzzle (EXAMPLE numbers): every session lives **300 seconds**. Session A is made at time 0, B at 100, and A is renewed at 250. **How many are active at time 420?**

**One, only A.** B was made at 100, so it expired at 100 + 300 = **400**. A was renewed at 250, so it lives to 250 + 300 = **550**. The code needs just **one map: session ID → expiry time**: `{"A": 550, "B": 400}`.

![The session timeline](diagrams/13-session-timeline.svg)

```python
class SessionManager:
    def __init__(self, ttl):
        self.ttl = ttl
        self.expiry = {}                          # session ID -> the time it expires

    def generate(self, sid, now):
        self.expiry[sid] = now + self.ttl

    def renew(self, sid, now):
        if self.expiry.get(sid, 0) > now:         # only a live session can be renewed
            self.expiry[sid] = now + self.ttl

    def count(self, now):
        return sum(1 for t in self.expiry.values() if t > now)

m = SessionManager(300)
m.generate("A", 0); m.generate("B", 100); m.renew("A", 250)
print(m.count(420))                               # 1
```

`generate` and `renew` are O(1); this `count` is O(n). If `count` is called very often, keep the expiry times in a sorted structure (or a min-heap with lazy deletion) and remove expired ones as time passes. In LeetCode 1797 a session that expires exactly at `now` counts as expired, which is why the checks use `>`.

### More practice

**4. Why use 404 instead of 403?** *Reported · Secpod Technologies · Fullstack Developer (fresher) · on campus, round 2 · 23 Sep 2025 · Naukri Code360* (as found in the episode's research; the link was not kept). To hide that the thing exists. A 403 says "this exists, but not for you"; for a private repository or a private account, that alone leaks information. GitHub answers 404 for private repositories you cannot see, and RFC 9110 §15.5.4 allows it.

**5. 301 vs 302: which one for moving your site to a new domain, and which for "log in first"?** *Common topic.* The domain move is **301**: permanent, browsers and search engines remember it and pass the old address's value to the new one. "Log in first" is **302** (or 307): temporary, the original address must keep working after login. Careful with 301: browsers cache it, so a wrong 301 is hard to take back.

**6. What is a 304, and how does the browser get one?** *Common topic.* The browser has a copy with an `ETag` (or `Last-Modified`). When the copy is stale, it asks with `If-None-Match` (or `If-Modified-Since`). If the version has not changed, the server answers **304 Not Modified with no body**, and the browser keeps using its copy. It saves bandwidth, not the round trip.

**7. HTTP is stateless. How do websites keep you logged in?** *Common topic.* With a session cookie: at login the server makes a random session ID, stores ID → user, and sends `Set-Cookie`; the browser sends `Cookie` on every request to that site, and the server looks the ID up (section 7). The other common way is a signed token such as a JWT.

**8. What do HttpOnly, Secure and SameSite do?** *Common topic.* HttpOnly hides the cookie from JavaScript (stops theft by an injected script, XSS); Secure sends it only over HTTPS; SameSite keeps it off requests that other websites start (stops CSRF, cross-site request forgery). A session cookie should have all three.

**9. Your API returns 500 when a user sends a date like "abc". What is wrong?** *Our question.* The server's code did not expect bad input and crashed, so a **client** mistake shows up as a **server** error. Validate input and answer **400** (or 422) with a clear message. Your 5xx alerts stay meaningful only if 5xx means "our bug".

**10. A client gets 429. What should it do?** *Our question.* Slow down: wait the number of seconds in `Retry-After` if the server sent it; otherwise back off with growing, slightly random waits (exponential backoff with jitter), and stay under the published limit (Claude's API, for example, has limits per minute).

**11. Cache-Control `no-cache` vs `no-store`?** *Common topic.* `no-store`: keep no copy at all (Instagram's feed page). `no-cache`: a copy may be kept, but must be checked with the server before every use, which often ends in a cheap 304.

**12. Session cookies or JWT?** *Common topic.* Sessions: the server keeps the list, so logout and "log out everywhere" are easy, but every request needs a lookup. JWT: the token itself carries signed data, so no lookup, but a token cannot easily be taken back before it expires. That is a later episode.

## 9. Try it yourself

1. **See the status line and the family.**

```bash
curl -sI https://www.instagram.com/ | head -1                                    # 200
curl -sI https://instagram.com/ | grep -i -E '^(HTTP|location)'                  # 301
curl -sI https://www.instagram.com/direct/inbox/ | grep -i -E '^(HTTP|location)' # 302
curl -sI https://en.wikipedia.org/wiki/Codeman_this_page_does_not_exist_xyz | head -1
curl -si https://api.github.com/user                                             # 401
```

   The fourth line gives the 404. `-I` asks with HEAD (status line and headers only), `-i` shows the headers and the body. Add `-L` to make curl **follow** the redirects: `curl -sIL https://instagram.com/` shows the 301 and then the 200.

2. **Read the parcel notes.**

```bash
curl -sI https://www.google.com/images/branding/googlelogo/2x/googlelogo_color_272x92dp.png
```

3. **Make a 304 yourself.** Copy the ETag from the first answer into the second (it changes when Wikipedia changes the page); the second line answers `HTTP/2 304`:

```bash
curl -sI -H "Accept-Encoding: gzip, br" https://www.wikipedia.org/ | grep -i etag
curl -sI -H 'If-None-Match: W/"<the etag you got>"' https://www.wikipedia.org/ | head -1
```

4. **Watch a cookie being set and sent back.** `httpbin.org` is a free test service. The first command gets a `Set-Cookie` and saves it in `jar.txt`; the second sends it back and prints `{"cookies": {"sessionid": "demo123"}}`:

```bash
curl -s -c jar.txt https://httpbin.org/cookies/set/sessionid/demo123 -o /dev/null
curl -s -b jar.txt https://httpbin.org/cookies
```

5. **A whole login with sessions, in 30 lines of Python** (no libraries, runs on your own laptop):

```python
import http.server, secrets

sessions = {}                                     # the server's list: session ID -> user

class App(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        cookie = self.headers.get("Cookie", "")
        sid = cookie.removeprefix("sessionid=") if cookie.startswith("sessionid=") else None
        if self.path == "/login":                 # pretend the password was checked
            sid = secrets.token_hex(16)           # 128 random bits
            sessions[sid] = "amit"
            self.send_response(302)               # go to the feed now
            self.send_header("Location", "/feed")
            flags = "HttpOnly; SameSite=Lax; Max-Age=3600; Path=/"
            self.send_header("Set-Cookie", f"sessionid={sid}; {flags}")
        elif self.path == "/feed" and sid in sessions:
            self.send_response(200)               # the server found you in its list
            self.send_header("Content-Type", "text/plain")
            body = f"hello {sessions[sid]}, this is your feed\n".encode()
            self.send_header("Content-Length", str(len(body)))
            self.end_headers(); self.wfile.write(body); return
        elif self.path == "/feed":
            self.send_response(401)               # no valid cookie: who are you?
        else:
            self.send_response(404)
        self.send_header("Content-Length", "0")
        self.end_headers()

http.server.HTTPServer(("127.0.0.1", 8000), App).serve_forever()
```

   Run it, then in another terminal (`Secure` is left out because this test runs on plain `http`):

```bash
curl -si http://127.0.0.1:8000/feed                    # 401: no cookie
curl -si -c jar.txt http://127.0.0.1:8000/login        # 302 + Set-Cookie
curl -si -b jar.txt http://127.0.0.1:8000/feed         # 200: hello amit
curl -si http://127.0.0.1:8000/nothing                 # 404
```

   Or open `http://127.0.0.1:8000/login` in Chrome: it follows the 302 to `/feed`, and DevTools → Application → Cookies shows `sessionid` with the HttpOnly box ticked.

6. **DevTools.** Open instagram.com/virat.kohli, F12 (Command+Option+I on a Mac) → **Network** → reload. The **Status** column shows each code; a `(memory cache)` or `(disk cache)` note means the copy was used and nothing was fetched. Click a row → **Headers** to read `cache-control`, `content-type` and `set-cookie`. Then **Application → Cookies** shows every cookie the site set, with its expiry and the HttpOnly, Secure and SameSite columns.

## 10. One-page revision

- **Status line** = version + **status code** + words (`HTTP/1.1 200 OK`; HTTP/2 shows only `HTTP/2 200`). Code = 3 digits, **100-599**; **first digit = family**. Unknown code → treat as x00 of its family.
- **1xx** wait, going on (101) · **2xx** done · **3xx** elsewhere · **4xx** request's mistake (your side) · **5xx** server's mistake (their side). **404 your fault, 500 theirs.**
- **2xx** (EXAMPLE app; GitHub's real API does the same): GET profile → **200 OK** · POST comment → **201 Created** · PUT follow → **204 No Content** (0 bytes).
- **3xx**: new address in **`Location`**. `instagram.com` → **301** (permanent, browser remembers) → `www.instagram.com`. DMs logged out → **302** (temporary) → `/accounts/login/?next=...` → back after login. 307/308 = 302/301 that keep the method.
- **4xx**: **400** bad request ("abc" date; 422 = well formed, bad value) · **401** who are you? (log in, retry works; GitHub `/user`) · **403** known but not allowed (retry won't help) · **404** not there (Wikipedia) · **429** too many requests (Claude API, `rate_limit_error`, `Retry-After`).
- **5xx**, restaurant: gateway = waiter (Cloudflare, AWS load balancer), app server = kitchen. **500** unexpected in the code · **502** bad answer / connection closed mid-way · **503** no orders now (load, maintenance) · **504** no answer in time (**AWS default 60 s**). 502/504 come from the gateway, the problem is behind it.
- **Cloudflare, 18 Nov 2025**: bot feature file, usual ~60 entries, limit 200, grew past 200 → proxy panicked (`unwrap()` on an Err) → 500s on X, ChatGPT and more, ~4:50-8:00 PM IST (11:20-14:30 UTC).
- **Headers** = notes on the parcel: **`Content-Type`** what (`image/png`) · **`Content-Length`** how much (13,504 bytes ≈ 13 KB) · **`Cache-Control`** how to keep it.
- **Cache** = the browser's own copy. `max-age` in seconds: 31,536,000 = 365 days (Google's logo). **`no-store`** = keep nothing (Instagram). `no-cache` = keep but ask first. `s-maxage` = for shared caches.
- **ETag** = version ID (Wikipedia: `W/"1dd93-..."`, `max-age=3600` = 1 h). Stale → `If-None-Match` → **304 Not Modified**, no body (29 KB not downloaded again).
- **Stateless**: every request stands alone. **Cookie = the shoe-counter token** (47).
- **Login walk**: POST login → **`Set-Cookie: sessionid=...`** (random session ID) → server stores ID → user; browser stores it for instagram.com → **`Cookie:`** on every request → server finds the row: it's you.
- **`Max-Age`**: Instagram's 2 pre-login cookies (`csrftoken`, `mid`): 34,560,000 s = **400 days**. Logged in until expiry or logout. **Stolen session cookie = you, no password.**
- **Flags**: **HttpOnly** no JavaScript (XSS can't steal) · **Secure** HTTPS only · **SameSite** not on other sites' requests (CSRF). JWT = JSON Web Token, no server list: a later episode.
- **Interview**: 401 vs 403 (who are you vs not allowed) · 502 vs 504 behind a load balancer (bad answer: crashes vs no answer: slow queries) · sessions with TTL 300: A(0, renewed 250 → 550), B(100 → 400), at 420 → **1**; map ID → expiry.
- Next: Ep 7. One Instagram profile makes more than 60 requests. Do they go one by one, or together? And how does HTTP/2 send them at once on one connection?

## Sources

- HTTP: [RFC 9110, HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110) (§3.3, §8.3, §8.6, §8.8.3, §10.2.2, §10.2.3, §13.1.2, §15, §15.1, §15.3.1-3, §15.3.5, §15.4.2-3, §15.4.5, §15.4.8-9, §15.5.1-2, §15.5.4-5, §15.5.21, §15.6.1, §15.6.3-5) · [RFC 9111, HTTP Caching](https://www.rfc-editor.org/rfc/rfc9111) (§5.2.2.1, §5.2.2.4, §5.2.2.5) · [RFC 9113, HTTP/2](https://www.rfc-editor.org/rfc/rfc9113) (§5, §8.3.2) · [RFC 6585](https://www.rfc-editor.org/rfc/rfc6585) (§4, 429) · [MDN, Redirections in HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Redirections)
- Cookies and sessions: [RFC 6265, HTTP State Management](https://www.rfc-editor.org/rfc/rfc6265) (§3, §3.1, §4.1.2.2-6, §5.3) · [MDN, Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie) · [OWASP, Session hijacking attack](https://owasp.org/www-community/attacks/Session_hijacking_attack) · [OWASP, HttpOnly](https://owasp.org/www-community/HttpOnly) · [RFC 7519, JWT](https://www.rfc-editor.org/rfc/rfc7519)
- Gateways and errors: [Cloudflare, the 18 November 2025 outage](https://blog.cloudflare.com/18-november-2025-outage/) · [Cloudflare, Error 502 or 504](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-5xx-errors/error-502-504/) · [AWS, Troubleshoot your Application Load Balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) · [AWS, load balancer attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-load-balancer-attributes.html) · press: [Business Today](https://www.businesstoday.in/technology/story/major-outage-at-cloudflare-takes-down-x-chatgpt-and-other-services-502674-2025-11-18), [PCWorld](https://www.pcworld.com/article/2976097/worldwide-cloudflare-outage-disrupts-x-chatgpt-paypal-uber-and-other-sites.html)
- APIs: [Claude API errors](https://platform.claude.com/docs/en/api/errors) and [rate limits](https://platform.claude.com/docs/en/api/rate-limits) · GitHub REST docs: [issue comments](https://docs.github.com/en/rest/issues/comments), [followers](https://docs.github.com/en/rest/users/followers), [Troubleshooting the REST API](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api)
- Real captures (Sat 28 Nov 2026, 9:40-9:55 AM IST, logged out): `curl -sI` on `https://www.instagram.com/`, `https://instagram.com/`, `https://www.instagram.com/direct/inbox/`, Google's logo PNG, `https://www.wikipedia.org/` (with and without `If-None-Match`), `https://en.wikipedia.org/wiki/Codeman_this_page_does_not_exist_xyz`, `http://google.com/`, `https://github.com/settings/profile`; `curl -si https://api.github.com/user`; `curl -v --http1.1 https://www.instagram.com/virat.kohli/` (Ep 5). Cookie values and any line carrying a location were left out.
- Interview write-ups: [Saviynt Software Developer, Glassdoor](https://www.glassdoor.com.mx/Entrevista/Saviynt-Entrevista-E610432-RVW91807821.htm) · [Deliveroo L6 Staff Engineer, LeetCode Discuss](https://leetcode.com/discuss/post/6857757/deliveroo-interview-experience-l6-staff-wmn08/) · [LeetCode 1797, Design Authentication Manager](https://leetcode.com/problems/design-authentication-manager/) · Secpod Technologies, Fullstack Developer, Naukri Code360 (23 Sep 2025)
- The Instagram-like app actions, the "abc" date, the parcel, token 47, the cookie value `8f3a...c21` and the session timeline are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table of 28-29 November 2026. The diagrams are drawn by `tools/diagrams_ep06.py`.
