# Episode 5: How HTTP Works

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 5. The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [How HTTP Works: Request, Response & Methods (System Design Ki Pathshala Ep 5)](https://youtu.be/eHdgR6WDYsI) (public from Sun 29 Nov 2026, 8:30 PM IST)
- PDF of these notes: [ep05-http.pdf](ep05-http.pdf)
- Previous episode: [Ep 4: TCP vs UDP](../ep04-tcp-udp/README.md) · Next: [Ep 6: status codes, headers and cookies](../ep06-status-headers-cookies/README.md)

The running example is real: on a laptop at home, in Chrome, you open **instagram.com/virat.kohli** (Virat Kohli's public Instagram profile). The request and response lines below are the real ones, captured with `curl` 8.16.0 on Sat 28 Nov 2026 between 9:41 and 9:46 AM IST, logged out. For the methods we stay on **Instagram's app**, as the video does: open a profile, comment, follow, edit your bio, delete a comment. Instagram's app API (Application Programming Interface) is not public, so the paths and bodies of those requests are **EXAMPLES** in the usual REST style; the methods are the point. Things marked **EXAMPLE** are made up to explain an idea: the Instagram request paths, bodies and the `Allow` answer, the GraphQL query, the ₹499 payment, the lift, the profile with name, bio and location, the comment text and the idempotency key.

## In one minute

- **HTTP** (HyperText Transfer Protocol) is the language your browser or app uses to talk to a server. TCP delivers the bytes whole and in order; HTTP decides what those bytes say. Tim Berners-Lee wrote the first version at CERN, Geneva, in 1991.
- The client always starts: a **request** ("I want this"), then the server's **response** (the answer). Before the first HTTP line: DNS finds the address, TCP opens a connection on port **443**, TLS encrypts it.
- **A request** = a **request line** (`GET /virat.kohli/ HTTP/1.1`: method, path, version), **headers** (`Host`, `User-Agent`, `Accept`: name, colon, value), an **empty line**, and a **body** (empty for a GET).
- **A response** has the same shape: a **status line** (`HTTP/1.1 200 OK`: version, three-digit status code, meaning), about 30 headers (`Content-Type`, `Date`, `Set-Cookie`...), an empty line, and the body (here 726,480 bytes of HTML). The HTML only holds the addresses of photos, scripts and fonts, so one profile page made **73 requests**.
- **Methods:** **GET** reads (open a profile), **POST** creates (a comment, a new post), **PUT** puts exactly this at this place (follow), **PATCH** changes a part (your bio), **DELETE** removes (a comment; unfollow). **HEAD** = GET without the body, **OPTIONS** = which methods work here.
- **GraphQL** (opened by Facebook in 2015) uses **one address**, and the question goes in the **body**, so Instagram's page sends **POST** even when it only reads.
- **Four confusing pairs:** bio = PATCH, not PUT (PUT replaces the whole thing) · follow = PUT, not POST (POST makes a new one every time) · new post = POST, not PUT (the server makes the ID) · archive = PATCH, not DELETE (the post is only hidden).
- **Safe** = nothing changes on the server (GET, HEAD, OPTIONS). **Idempotent** = once or ten times, the same result on the server (the safe ones plus PUT and DELETE). **POST is not idempotent**; PATCH is not guaranteed to be.
- **Why it matters:** after a network failure, an idempotent request can simply be sent again. A POST sent again can make a **second payment**. That is one big reason payment pages say "Please do not refresh this page", and why payment APIs take an **idempotency key**: one unique ID per payment, so the server never makes the same payment twice.

## 1. The language between browser and server

Your phone and your laptop already know how to send bytes: TCP (Transmission Control Protocol, Ep 4) delivers them **whole and in order**. But TCP does not care what the bytes mean. Something must say: "this is what I want", "here it is", "that page does not exist". That something is **HTTP**.

- **HTTP** = **HyperText Transfer Protocol** ([RFC 9110 §1](https://www.rfc-editor.org/rfc/rfc9110#section-1)).
- **Hypertext** is text with **links** in it, like a web page: you click a word and another page opens.
- **Protocol** = **rules** that both sides follow.

The first rules were written in **1991** by **Tim Berners-Lee** at **CERN** (the European Organization for Nuclear Research, a physics lab in Geneva), the same person who made the web ([W3C, "The Original HTTP as defined in 1991"](https://www.w3.org/Protocols/HTTP/AsImplemented.html); [CERN, The birth of the web](https://home.cern/science/computing/the-birth-of-the-web/)). That first version had one method: **GET**.

**Who starts?** Always the **client**: the browser or the app. It sends a **request** ("give me this"), and the server sends back a **response** (the answer) ([RFC 9110 §3.3](https://www.rfc-editor.org/rfc/rfc9110#section-3.3)). The server never starts a conversation on its own in plain HTTP.

![Request and response, and the steps before the first line](diagrams/01-request-response.svg)

**What happens after you press Enter** on `instagram.com/virat.kohli`, on the same home WiFi as Ep 1 to 4:

1. **DNS** (Domain Name System) turns `www.instagram.com` into an IP address.
2. **TCP** opens a connection to that address on **port 443**, the port of `https` (plain `http` uses port 80; [RFC 9110 §4.2](https://www.rfc-editor.org/rfc/rfc9110#section-4.2)).
3. An **encryption handshake** (TLS, Transport Layer Security, [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)) sets up the secret keys, so nobody on the way can read what follows.
4. Only now does the **HTTP request** go out on that connection: a few lines of text.

## 2. The request, line by line

### See it yourself, two ways

- **Chrome DevTools** (Developer Tools): press **F12** (or Ctrl+Shift+I) on Windows, **Command+Option+I** on a Mac ([Chrome docs](https://developer.chrome.com/docs/devtools/open)). Open the **Network** tab and reload the page. The first row is the profile page itself, `virat.kohli/`. Click it: under **Headers → General** you see **Request Method: GET** and **Status Code: 200 OK**.
- **curl**, a free command-line tool, shows the lines exactly as they were sent. `-v` means *verbose*: show everything. Lines starting with `>` are what curl **sent**, lines with `<` what it **received**. `--http1.1` asks for HTTP/1.1, the version that is plain text.

```bash
curl -v --http1.1 https://www.instagram.com/virat.kohli/
```

On the wire these lines travel **encrypted** (scrambled), because the address is `https`. curl prints them before it encrypts and after it decrypts, so you can read them.

### The real request (28 Nov 2026)

```http
GET /virat.kohli/ HTTP/1.1
Host: www.instagram.com
User-Agent: curl/8.16.0
Accept: */*

```

![The real request, labelled](diagrams/02-request-anatomy.svg)

**The request line** (the first line) has three parts, separated by spaces ([RFC 9112 §3](https://www.rfc-editor.org/rfc/rfc9112#section-3)):

| Part | Here | Meaning |
|---|---|---|
| Method | `GET` | what you want the server to do: "give me this" |
| Path | `/virat.kohli/` | which thing: the part of the address after the domain |
| Version | `HTTP/1.1` | which version of the rules; 1.1 is written as plain text |

**Headers** come next: one per line, a **name**, a **colon**, and a **value**. They are extra notes stuck on the request.

| Header | Here (curl) | What Chrome sends | Meaning |
|---|---|---|---|
| `Host` | `www.instagram.com` | the same | which website: one server can host many websites ([RFC 9110 §7.2](https://www.rfc-editor.org/rfc/rfc9110#section-7.2)) |
| `User-Agent` | `curl/8.16.0` | `Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/... Safari/537.36` | who is asking: the client software ([RFC 9110 §10.1.5](https://www.rfc-editor.org/rfc/rfc9110#section-10.1.5)) |
| `Accept` | `*/*` (anything) | `text/html,application/xhtml+xml,...` (a web page first) | which kinds of reply are fine ([RFC 9110 §12.5.1](https://www.rfc-editor.org/rfc/rfc9110#section-12.5.1)) |

Chrome actually sends **more than ten** such headers on a page load (we counted 11 on a test page, without cookies).

**Then an empty line.** It is the signal to the server: "the notes are over".

**Then the body**: data sent along with the request. In a GET it is **empty**: a GET's body has no defined meaning, and clients should not send one ([RFC 9110 §9.3.1](https://www.rfc-editor.org/rfc/rfc9110#section-9.3.1)). When you post a comment, its text goes in the body.

**HTTP/2 and HTTP/3.** In Chrome the page usually loads over HTTP/3 (DevTools shows `h3` in the Protocol column). These newer versions send the same information in a **binary** format, and the request line becomes **pseudo-headers**: `:method GET`, `:path /virat.kohli/`, `:authority www.instagram.com` (taking the place of `Host`) and `:scheme https` ([RFC 9113 §8.3.1](https://www.rfc-editor.org/rfc/rfc9113#section-8.3.1)). If DevTools shows names with a colon in front, that is the request line in the new format.

> **Beyond the video: the exact format.** Every line ends with two invisible characters, CR LF (carriage return, line feed), written `\r\n`. The empty line is just `\r\n` on its own. In HTTP/1.1 the `Host` header is required: a request without it gets `400 Bad Request` ([RFC 9112 §3.2](https://www.rfc-editor.org/rfc/rfc9112#section-3.2)). Header names are not case-sensitive (`host` = `Host`); HTTP/2 and 3 always write them in lowercase. The receiver knows where a body ends from `Content-Length` (the number of bytes) or from `Transfer-Encoding: chunked` (the body comes in pieces, each with its size, [RFC 9112 §6](https://www.rfc-editor.org/rfc/rfc9112#section-6)).

## 3. The response

The server's answer has **the same shape**: one line on top, headers, an empty line, and a body.

```http
HTTP/1.1 200 OK
Set-Cookie: csrftoken=...; ... domain=.instagram.com; secure; SameSite=None
Cache-Control: private, no-cache, no-store, must-revalidate
X-Frame-Options: DENY
Strict-Transport-Security: max-age=31536000; preload; includeSubDomains
Content-Type: text/html; charset="utf-8"
Date: Sat, 28 Nov 2026 04:14:24 GMT
Connection: keep-alive
...                          (29 header lines in all)

<!DOCTYPE html><html class="_9dls _ar44" lang="en" dir="ltr"><head> ...   (726,480 bytes)
```

![The real response, labelled](diagrams/03-response-anatomy.svg)

**The status line** ([RFC 9112 §4](https://www.rfc-editor.org/rfc/rfc9112#section-4)): the **version** (`HTTP/1.1`), a **three-digit status code** (`200`), and its **meaning** in words (`OK`). **200 OK** = all good, here is your thing ([RFC 9110 §15.3.1](https://www.rfc-editor.org/rfc/rfc9110#section-15.3.1)).

**The headers**, the server's notes. Two to know now:

- `Content-Type: text/html; charset="utf-8"`: what is in the body. Here a web page; for an API it is often `application/json`.
- `Date`: when the response was sent, in GMT (Greenwich Mean Time). 04:14 GMT is 9:44 AM in India.

There were **29** header lines in all. One of them, `Set-Cookie`, is how a site remembers you between requests: that is Ep 6.

**The body** is the page's **HTML** (HyperText Markup Language): the code from which the browser builds the page, about 710 KB of it.

### One page, many requests

The photos are **not inside** the HTML. The HTML only holds their **addresses**. For every photo, script, style sheet and font, the browser sends **one more request** ([MDN, Overview of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview)). Scroll the DevTools list to the bottom: opening one profile (logged out, 28 Nov 2026) made **73 requests**, the page plus 72 more. The number changes with login and scrolling, so think "more than 60".

![One profile page, more than 60 requests](diagrams/04-one-page-many-requests.svg)

> **Beyond the video: the status code families.** The first digit tells the family ([RFC 9110 §15](https://www.rfc-editor.org/rfc/rfc9110#section-15)): **1xx** informational, **2xx** success (200 OK, 201 Created, 204 No Content), **3xx** go elsewhere (301, 304), **4xx** the client's mistake (400, 401, 403, 404 Not Found), **5xx** the server's mistake (500, 502, 503). Why 404 is your fault and 500 is the server's is the next episode.

## 4. Methods: what you want the server to do

The **method** is the first word of the request line. It says what you want done.

The methods arrived as the rules grew:

![The methods, as the rules grew](diagrams/05-methods-timeline.svg)

- **1991**: the first HTTP (later called HTTP/0.9) had only `GET`.
- **1996**: HTTP/1.0 ([RFC 1945 §5.1.1](https://www.rfc-editor.org/rfc/rfc1945#section-5.1.1)) defined `GET`, `HEAD` and `POST`.
- **1997**: HTTP/1.1 ([RFC 2068 §5.1.1](https://www.rfc-editor.org/rfc/rfc2068#section-5.1.1)) added `PUT`, `DELETE`, `OPTIONS` and `TRACE`.
- **2010**: `PATCH` ([RFC 5789](https://www.rfc-editor.org/rfc/rfc5789)).

### A surprise in DevTools: POST, just to read

Type `graphql` in the Network filter: Instagram's page sends `POST` requests to `/api/graphql` (seven or eight of them, all `200`, in our captures of 28 Nov 2026), although you only **opened** a profile. Why POST, if nothing is being created?

![GraphQL: one address, the question in the body](diagrams/06-graphql.svg)

**GraphQL** is another way to build an API: a **query language for APIs**, made at Facebook and opened to everyone in **2015** ([Facebook Engineering, 2015](https://engineering.fb.com/2015/09/14/core-infra/graphql-a-data-query-language/)).

- In a **normal API** (often called a REST API), every thing has its **own address**: the profile at one, the posts at a second, the followers at a third. Three things, three requests.
- In **GraphQL** there is **one address**. The app writes in the **body** exactly which fields it wants, for example only the name, the photo and the follower count, and gets just those back.
- The question travels in the **body**, so the request is a **POST**, even when the work is only reading ([graphql.org, Serving over HTTP](https://graphql.org/learn/serving-over-http/)).

So the method in DevTools does not always tell you what the request *does*. With that out of the way, here are the methods as a normal API uses them.

### The methods on Instagram's app

An **API** (Application Programming Interface) is the road through which apps get data from a service. Instagram's app API is not public, so the paths below are **EXAMPLES**, written the way a REST API usually names things. The methods are what such an API would use.

**GET: read, change nothing.** You open someone's profile or a post; the app needs its information:

```http
GET /users/virat.kohli HTTP/1.1
Host: api.instagram.com
```

```http
HTTP/1.1 200 OK
Content-Type: application/json

{"username": "virat.kohli", "full_name": "Virat Kohli", "followers": 270000000, ...}
```

(EXAMPLE request and body; the real app uses GraphQL. About 270 million followers is what the public profile showed on 28 Nov 2026.)

This time the body is not HTML but **JSON** (JavaScript Object Notation, [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259)): a list of names and values, such as `"username"`, `"full_name"` and `"followers"`. The app draws its own screen; it needs only this data, not a page.

![The methods on Instagram's app](diagrams/07-methods-instagram.svg)

| Method | Meaning | Instagram example (EXAMPLE paths) | Body |
|---|---|---|---|
| `GET` | read, change nothing | open a profile: `GET /users/virat.kohli` | none |
| `POST` | create something new | comment on a post: `POST /posts/{post_id}/comments`; uploading a new post is a POST too | `{"text": "Great shot!"}` |
| `PUT` | put exactly this at this place; replace what was there | follow someone: `PUT /users/me/following/virat.kohli` | none |
| `PATCH` | change one part | edit your bio: `PATCH /users/me` | `{"bio": "..."}`, only the new bio; the rest of the profile stays |
| `DELETE` | remove it | delete your comment: `DELETE /comments/{comment_id}`; unfollow: `DELETE /users/me/following/virat.kohli` | none |

`{post_id}` and `{comment_id}` stand for the real IDs: every post and comment has one, made by the server.

**And two small ones.**

- **HEAD** = a GET without the body: only the status line and the headers ([RFC 9110 §9.3.2](https://www.rfc-editor.org/rfc/rfc9110#section-9.3.2)). Useful to check whether something exists or how big it is, without downloading it.
- **OPTIONS** = asking the server "which methods work here?" ([RFC 9110 §9.3.7](https://www.rfc-editor.org/rfc/rfc9110#section-9.3.7)). An answer could be `Allow: GET, POST, PUT, PATCH, DELETE` (EXAMPLE).

### Four pairs that confuse everyone

POST, PUT, PATCH and DELETE are the four that get mixed up most. Each example below asks "why this method, and not that one?"

![Four confusing pairs](diagrams/08-four-pairs.svg)

1. **Changing your bio: why not PUT?** PUT means "replace the whole thing with what I send". Send a PUT with only the bio, and the name, photo and link can be wiped. To change one field, use **PATCH**.
2. **Following someone: why not POST?** POST creates something **new every time**: sent twice, it can make two follows. PUT says "I follow him": state it once or ten times, there is still **one** follow. So follow is a **PUT**.
3. **Uploading a new post: why not PUT?** With PUT you must already **know the address** where the thing goes. A new post's ID does not exist yet: the **server** makes it. So a new post is a **POST** (`POST /posts`, and the answer carries the new ID). Your **profile photo** is different: its place is fixed, so changing it can be a PUT (`PUT /users/me/profile_pic`).
4. **Archiving a post: is that a DELETE?** No. An archived post is not removed, only **hidden**; one field changed (`{"archived": true}`), so it is a **PATCH**. DELETE is for when the post is really gone.

The rule under all four: **POST** = "make a new one, the server picks the ID"; **PUT** = "this exact thing at this exact address"; **PATCH** = "change only these fields"; **DELETE** = "this is gone".

> **Beyond the video: a real public API with the same methods.** Instagram's app API is not public, but GitHub's REST API is, and its docs name the method of every action: read a profile with `GET /users/{username}`, comment with `POST .../issues/{issue_number}/comments`, follow with `PUT /user/following/{username}` and unfollow with `DELETE` on the same path, edit your bio with `PATCH /user` ([users](https://docs.github.com/en/rest/users/users), [followers](https://docs.github.com/en/rest/users/followers), [issue comments](https://docs.github.com/en/rest/issues/comments)). The same choices as above. Asked with OPTIONS on 28 Nov 2026, `api.github.com/users/torvalds` answered `access-control-allow-methods: GET, POST, PATCH, PUT, DELETE`.

> **Beyond the video: `Allow` vs `access-control-allow-methods`.** HTTP's own header for "these methods work here" is `Allow` ([RFC 9110 §10.2.1](https://www.rfc-editor.org/rfc/rfc9110#section-10.2.1)); a server must send it with `405 Method Not Allowed`. The header GitHub sends is a **CORS** header (Cross-Origin Resource Sharing): browsers send an OPTIONS "preflight" before some requests from other websites, to ask whether they are allowed ([Fetch standard](https://fetch.spec.whatwg.org/#http-cors-protocol)). Most OPTIONS requests you will see in DevTools are these preflights. `TRACE` and `CONNECT` also exist; `CONNECT` opens a tunnel through a proxy, and `TRACE` is usually switched off.

## 5. Safe and idempotent: why paying twice is possible

Two words decide what happens when a request is sent **again**.

**Safe**: the method changes **nothing** on the server. GET, HEAD and OPTIONS are safe (and TRACE) ([RFC 9110 §9.2.1](https://www.rfc-editor.org/rfc/rfc9110#section-9.2.1)). Open a profile a hundred times: nothing on Instagram's server changes.

**Idempotent**: send the same request **once or ten times**, and the **result on the server is the same** ([RFC 9110 §9.2.2](https://www.rfc-editor.org/rfc/rfc9110#section-9.2.2)). The responses may differ; the state of the server may not.

- **PUT** twice: the follow `PUT /users/me/following/virat.kohli` went twice, and you still follow him **once**. That is exactly why follow is a PUT and not a POST.
- **DELETE** twice: the second time the server says "no such comment" (404 Not Found). The response differs, but the **result** is the same: the comment is gone.
- **Every safe method is idempotent**: if nothing changes, ten times nothing is still nothing.
- **POST is not**: the same comment POSTed twice makes **two comments**.
- **PATCH has no guarantee** ([RFC 5789 §2](https://www.rfc-editor.org/rfc/rfc5789#section-2)): "set the bio to X" twice is harmless, but "add one more item to the cart" twice makes **two items**.

![Safe and idempotent, method by method](diagrams/09-safe-idempotent.svg)

| Method | Safe | Idempotent |
|---|---|---|
| GET | yes | yes |
| HEAD | yes | yes |
| OPTIONS | yes | yes |
| PUT | no | yes |
| DELETE | no | yes |
| POST | no | no |
| PATCH | no | not guaranteed |

### The double payment (EXAMPLE)

A payment is a **new** thing, so payment APIs create it with **POST**: Razorpay creates an order with `POST /v1/orders` ([Razorpay docs](https://razorpay.com/docs/api/orders/create/)), Stripe a payment with `POST /v1/payment_intents` ([Stripe docs](https://docs.stripe.com/api/payment_intents/create)).

1. You press **Pay** for ₹499. The request reaches the server and the **payment is made**.
2. The response is on its way back, but you are in a **lift**, and the network drops. The response is lost.
3. The app does not know: did the payment happen or not?
4. If the request were **idempotent**, the app could just send it again; HTTP's rules allow exactly that ([RFC 9110 §9.2.2](https://www.rfc-editor.org/rfc/rfc9110#section-9.2.2)).
5. But it is a **POST**. For the server, a second POST is a **new payment**. ₹499 is taken **twice**.

So the rules say a client **should not** resend a non-idempotent request by itself (RFC 9110 §9.2.2). Chrome follows this: refresh a page that came from a POST and it asks **"Confirm Form Resubmission"**: "Returning to that page might cause any action you took to be repeated" ([Chromium's strings](https://chromium.googlesource.com/chromium/src/+/HEAD/components/dialog_strings.grdp)). And that is one big reason a payment page says **"Please do not refresh this page."**

![A retried POST, with and without an idempotency key](diagrams/11-double-payment.svg)

### The fix: an idempotency key

How can a retry be made safe? With an **idempotency key**: the app makes **one unique ID for each payment** and sends it with the request. If the server sees the same ID again, it does **not** make a new payment; it sends back the result of the first one.

Stripe does exactly this with an `Idempotency-Key` header ([Stripe docs, Idempotent requests](https://docs.stripe.com/api/idempotent_requests)):

```http
POST /v1/customers HTTP/1.1
Host: api.stripe.com
Idempotency-Key: KG5LxwFBepaKHyUD
...
```

What Stripe's docs say about it (API v1):

- The client makes the key; a **V4 UUID** (a random 128-bit ID) is suggested. Keys are up to 255 characters.
- Stripe saves the **status code and body** of the first request with that key; retries with the same key get the **saved response**, even if it was an error.
- If a retry sends **different parameters** with the same key, Stripe returns an error, so a key cannot be reused by mistake.
- Keys may be removed once they are at least **24 hours** old; after that the same key makes a new request.
- Every **POST** accepts a key; GET and DELETE do not need one, because they are idempotent already.

**Recap.** Request and response have the same shape: a line on top, headers, an empty line, a body. **GET reads, POST creates, PUT puts, PATCH changes, DELETE removes.**

> **Beyond the video: building it yourself.** On the server, store each key with the result in a table that has a **unique** constraint on the key, and write the payment and the key in the **same database transaction**. Then two retries that arrive at the same moment cannot both succeed: the second insert fails, and you return the stored result. Also store a hash of the request body, to reject a reused key with different data (Stripe does the same). The IETF (the group that writes the internet's standards) is turning this header into a standard: [draft-ietf-httpapi-idempotency-key-header](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/). Making PATCH idempotent is another trick: send `If-Match` with the version you read, so a repeated change fails with `412 Precondition Failed` ([RFC 9110 §13.1.1](https://www.rfc-editor.org/rfc/rfc9110#section-13.1.1)).

## 6. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Common topic**: it appears on many interview preparation lists.
- **Our question**: written by us to test the idea.

The first three are the video's interview round. Try each one before you read the answer.

### From the video

**1. What is the difference between GET and POST?**

*Reported · VOIS (Vodafone Intelligent Solutions) · Graduate Engineer Trainee · Technical Round 2 · 2022 · GeeksforGeeks.* The candidate was asked to "discuss the differences between the GET and POST methods in HTTP". [The post](https://www.geeksforgeeks.org/vodafone-intellectual-solution-interview-experience-for-get/)

| | GET | POST |
|---|---|---|
| Job | asks for data | creates something new (a comment, a payment) |
| Server state | nothing changes: **safe** | changes |
| Idempotent | **yes** | **no**: sent twice, two things may be created |
| Where the data goes | no body; anything you send goes **in the address**, like `google.com/search?q=http` | in the **body** |
| Retry after a failure | fine | dangerous without an idempotency key |

A strong answer adds: data in the address shows up in browser history and server logs, so passwords never go in a GET; and GET responses can be cached, POST responses usually are not.

**2. What is the difference between GET, POST, PUT and PATCH? The tricky part: PUT vs PATCH.**

*Reported · Capgemini · Java Developer (experienced) · Round 1 · 21 Dec 2024 · Naukri Code360.* The candidate was asked "Explain the difference between GET, POST, PUT and PATCH". [The post](https://www.naukri.com/code360/interview-experiences/capgemini-technology-private-limited/capgemini-interview-experience-by-rohit-lakra-java-developer-dec-2024-exp-0-2-years)

**PUT replaces the whole thing; PATCH changes only the part you send** ([RFC 9110 §9.3.4](https://www.rfc-editor.org/rfc/rfc9110#section-9.3.4), [RFC 5789 §2](https://www.rfc-editor.org/rfc/rfc5789#section-2)). Say a profile has a name, a bio and a location (EXAMPLE). A PUT says "the profile is now exactly this": if you send only the bio, the name and the location are gone. With PATCH you send just the new bio, and the rest stays. That is why editing only your Instagram bio is a PATCH (section 4, pair 1).

![PUT vs PATCH on one profile](diagrams/10-put-vs-patch.svg)

```http
PUT /profile           {"bio": "Code Man"}   ->  {"bio": "Code Man"}
PATCH /profile         {"bio": "Code Man"}   ->  {"name": "Amit", "bio": "Code Man", "location": "Delhi"}
```

(GET reads and POST creates, as in question 1. PUT is idempotent; PATCH is not guaranteed to be.)

**3. What does idempotent mean, and which HTTP methods are idempotent?**

*Reported · Capgemini · the same round · Naukri Code360* ("and What's Idempotent?").

A request is **idempotent** if sending it once or ten times leaves the server in the **same state**. **GET, HEAD, OPTIONS, PUT and DELETE** are idempotent. **POST is not**, and **PATCH is not guaranteed**. Why it matters: when the network fails, an idempotent request can be sent again without fear; a POST sent again can make **two payments**, which is why payment APIs use idempotency keys (section 5).

### More practice

**4. DELETE returns 204 the first time and 404 the second. Is it still idempotent?** *Common topic.* Yes. Idempotence is about the **state of the server**, not the response. After one DELETE or two, the comment is gone.

**5. Why should a GET never change data?** *Our question.* Because everyone treats GET as safe: browsers prefetch links, search engine crawlers follow every link, caches repeat responses, and clients retry GETs freely. A "delete" link done with GET could be clicked by a crawler.

**6. You build a "like" button. POST, PUT or DELETE?** *Our question.* Like = `PUT /posts/{id}/likes/me` (idempotent: two taps, still one like, just like the follow in the video); unlike = `DELETE` on the same path. A `POST /like` toggle would turn a retry into an unlike.

**7. Instagram's page reads a profile with POST. Does that break the rules?** *Our question.* No. GraphQL sends every query to one address and puts the question in the body, and a GET should not carry a body, so it uses POST. The cost: the method no longer marks the request as safe and idempotent, so browsers and caches will not repeat or store it on their own; GraphQL servers make up for that with their own caching (many also accept simple queries as a GET with the query in the address).

**8. Can a GET request have a body?** *Common topic.* The format allows it, but the body has no defined meaning, many servers and proxies drop or reject it, and clients should not send one (RFC 9110 §9.3.1). Put the data in the address (`?q=...`), or use POST, as GraphQL does.

**9. When would you use HEAD?** *Common topic.* To learn about something without downloading it: whether a file exists, its `Content-Length`, or whether it changed (`Last-Modified`, `ETag`) before a big download.

**10. What happens when you type a URL and press Enter?** *Common topic.* DNS finds the IP address, TCP connects to port 443, TLS sets up encryption, the browser sends `GET /path HTTP/...` with `Host` and other headers, the server answers with a status line, headers and the HTML, and the browser sends one more request for every image, script, style sheet and font in it (sections 1 to 3).

**11. Your payment API times out. The client retries. How do you make sure the customer is charged once?** *Our question.* An idempotency key: the client makes one unique ID per payment and sends it on every retry; the server stores the key and its result (with a unique constraint, in the same transaction as the payment) and returns the stored result for a repeated key (section 5, Beyond the video).

## 7. Try it yourself

1. **Read a real request and response.**

```bash
curl -v --http1.1 https://www.instagram.com/virat.kohli/ -o /dev/null
```

   `-o /dev/null` throws the 700 KB body away so you see only the lines. `>` lines are sent, `<` lines received.

2. **An API that answers in JSON.** Instagram's app API is not public, so use GitHub's public one:

```bash
curl -v --http1.1 https://api.github.com/users/torvalds
```

3. **HEAD and OPTIONS.**

```bash
curl -I https://api.github.com/users/torvalds                  # HEAD: status line and headers, no body
curl -sI -X OPTIONS https://api.github.com/users/torvalds      # which methods work here
```

4. **A POST with a body.** `httpbin.org` is a free test service that sends back what it got:

```bash
curl -s -X POST https://httpbin.org/post -H "Content-Type: application/json" -d '{"text": "Great shot!"}'
```

   The answer shows `"method": "POST"`, your `Content-Type`, a `Content-Length` of 23 and your JSON under `"json"`.

5. **HTTP is just text: write a request by hand in Python.** No HTTP library, only a TCP connection and encryption:

```python
import socket, ssl

host = "api.github.com"
tcp = socket.create_connection((host, 443))                                 # the TCP connection on port 443
tls = ssl.create_default_context().wrap_socket(tcp, server_hostname=host)   # the encryption handshake
request = (
    "GET /users/torvalds HTTP/1.1\r\n"      # request line: method, path, version
    "Host: api.github.com\r\n"              # headers: name, colon, value
    "User-Agent: code-man-notes\r\n"        # GitHub's API rejects requests without a User-Agent
    "Accept: application/json\r\n"
    "Connection: close\r\n"
    "\r\n"                                  # the empty line: end of the headers (a GET has no body)
)
tls.sendall(request.encode())
reply = b""
while chunk := tls.recv(4096):
    reply += chunk
head, _, body = reply.partition(b"\r\n\r\n")
print(head.decode().splitlines()[0])        # the status line: HTTP/1.1 200 OK
print(len(head.decode().splitlines()) - 1, "header lines")
print(body[:80])
```

6. **An idempotency key in 20 lines** (a toy server, no network):

```python
import uuid

payments, seen = [], {}                      # the bank's payments, and the keys it has seen

def post_payment(amount, key=None):
    if key in seen:                          # a retry with the same key: send back the first result
        return seen[key]
    payments.append(amount)                  # a new payment
    result = {"status": 201, "payment_id": len(payments)}
    if key:
        seen[key] = result
    return result

post_payment(499); post_payment(499)         # no key: the retry pays again
print(payments)                              # [499, 499]

payments.clear()
k = str(uuid.uuid4())                        # one key per payment, made by the app
post_payment(499, k); post_payment(499, k)   # the retry carries the same key
print(payments)                              # [499]
```

7. **DevTools.** Open instagram.com/virat.kohli logged out, F12 → Network → reload. Right-click the header row to add the **Method** column; type `graphql` in the filter to see the POSTs; read the request count at the bottom. Right-click the first row → **Copy → Copy as cURL** to see every header Chrome sent.

## 8. One-page revision

- **HTTP** = HyperText Transfer Protocol: the rules for what the bytes say. TCP delivers them; HTTP gives them meaning. 1991, Tim Berners-Lee, CERN. Hypertext = text with links; protocol = rules.
- **Client starts**: request ("I want this") → response (the answer). Before it: DNS → TCP on port 443 (http: 80) → TLS encryption → the HTTP request.
- **Request** = request line `GET /virat.kohli/ HTTP/1.1` (**method, path, version**) + headers (`Host` which site, `User-Agent` who asks, `Accept` what reply is fine; name: value) + **empty line** + body (empty in GET). Chrome sends 10+ headers. Lines end in `\r\n`.
- **See it:** DevTools (F12 / Cmd+Option+I) → Network; `curl -v --http1.1 <url>` (`>` sent, `<` received). On the wire it is encrypted.
- **HTTP/2 and 3**: binary; the request line becomes `:method`, `:path`, `:authority`, `:scheme`.
- **Response** = status line `HTTP/1.1 200 OK` (**version, 3-digit code, meaning**) + headers (`Content-Type`, `Date`, `Set-Cookie`; 29 here) + empty line + body (726,480 bytes of HTML). 200 OK = all good. 2xx success, 3xx elsewhere, 4xx client's fault, 5xx server's fault.
- **One page, many requests**: the HTML holds only addresses; each photo, script and font is its own request. One profile: 73.
- **Methods**: GET read · POST create · PUT put exactly this (replace) · PATCH change a part · DELETE remove · HEAD = GET without body · OPTIONS = which methods work. 1991 GET; 1996 POST, HEAD; 1997 PUT, DELETE, OPTIONS; 2010 PATCH.
- **GraphQL** (Facebook, open since 2015): one address, the question in the body, so POST even to read. That is why Instagram's page shows `POST /api/graphql`.
- **On Instagram's app** (EXAMPLE paths): open a profile `GET /users/virat.kohli` (JSON back) · comment or new post = POST · follow = `PUT /users/me/following/virat.kohli` · edit bio = `PATCH /users/me` · delete a comment or unfollow = DELETE.
- **Four pairs**: bio → PATCH not PUT · follow → PUT not POST · new post → POST not PUT (the server makes the ID; a profile photo can be PUT) · archive → PATCH not DELETE.
- **Safe** (nothing changes): GET, HEAD, OPTIONS. **Idempotent** (once = ten times): safe ones + PUT + DELETE. **POST no, PATCH not guaranteed.** Safe ⇒ idempotent. DELETE twice: 404 the second time, same result.
- **PUT vs PATCH**: PUT replaces everything (what you leave out is gone); PATCH changes only what you send.
- **Double payment**: payment = POST; response lost in a lift; a resent POST = a second payment. Don't auto-retry POST (RFC 9110); Chrome's "Confirm Form Resubmission"; "Please do not refresh this page".
- **Idempotency key**: one unique ID per payment (UUID) in `Idempotency-Key`; the server stores it and returns the first result for a repeat (Stripe: up to 255 characters, kept at least 24 hours, every POST).
- Next: Ep 6. If every request stands alone, how does Instagram remember you are logged in? And why is 404 your fault but 500 theirs?

## Sources

- HTTP: [RFC 9110, HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110) (§1, §3.3, §4.2, §7.2, §9.2.1, §9.2.2, §9.3.1-9.3.7, §10.1.5, §10.2.1, §12.5.1, §13.1.1, §15) · [RFC 9112, HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112) (§2.1, §3, §4, §6, §9) · [RFC 9113, HTTP/2](https://www.rfc-editor.org/rfc/rfc9113) (§4, §8.3.1) · [RFC 9114, HTTP/3](https://www.rfc-editor.org/rfc/rfc9114) · [RFC 5789, PATCH](https://www.rfc-editor.org/rfc/rfc5789) · history: [RFC 1945, HTTP/1.0](https://www.rfc-editor.org/rfc/rfc1945) (May 1996), [RFC 2068, HTTP/1.1](https://www.rfc-editor.org/rfc/rfc2068) (Jan 1997), [W3C, The Original HTTP as defined in 1991](https://www.w3.org/Protocols/HTTP/AsImplemented.html), [CERN, The birth of the web](https://home.cern/science/computing/the-birth-of-the-web/)
- TCP and TLS: [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293) · [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) · JSON: [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259) · HTML: [MDN glossary](https://developer.mozilla.org/en-US/docs/Glossary/HTML) · [MDN, Overview of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Overview) · CORS: [Fetch standard](https://fetch.spec.whatwg.org/#http-cors-protocol)
- Tools: [Chrome DevTools, open](https://developer.chrome.com/docs/devtools/open) · [Network reference](https://developer.chrome.com/docs/devtools/network/reference) · Chrome's resubmission dialog: [Chromium `components/dialog_strings.grdp`](https://chromium.googlesource.com/chromium/src/+/HEAD/components/dialog_strings.grdp) · GraphQL: [Serving over HTTP](https://graphql.org/learn/serving-over-http/), [Facebook Engineering, GraphQL: A data query language (2015)](https://engineering.fb.com/2015/09/14/core-infra/graphql-a-data-query-language/)
- APIs: GitHub REST docs (for Beyond the video and Try it yourself): [users](https://docs.github.com/en/rest/users/users), [followers](https://docs.github.com/en/rest/users/followers), [issue comments](https://docs.github.com/en/rest/issues/comments) · Razorpay, [Create an order](https://razorpay.com/docs/api/orders/create/) · Stripe, [Create a PaymentIntent](https://docs.stripe.com/api/payment_intents/create) and [Idempotent requests](https://docs.stripe.com/api/idempotent_requests) · IETF draft, [The Idempotency-Key HTTP Header Field](https://datatracker.ietf.org/doc/draft-ietf-httpapi-idempotency-key-header/)
- Real captures (28 Nov 2026, curl 8.16.0, logged out): `curl -v --http1.1 https://www.instagram.com/virat.kohli/` (9:41-9:44 AM IST), `curl -v --http1.1 https://api.github.com/users/torvalds` (9:46 AM IST), `curl -sI -X OPTIONS https://api.github.com/users/torvalds`; request count from the browser's Performance API (73).
- Interview write-ups: [VOIS Graduate Engineer Trainee, GeeksforGeeks](https://www.geeksforgeeks.org/vodafone-intellectual-solution-interview-experience-for-get/) · [Capgemini Java Developer, Naukri Code360](https://www.naukri.com/code360/interview-experiences/capgemini-technology-private-limited/capgemini-interview-experience-by-rohit-lakra-java-developer-dec-2024-exp-0-2-years)
- The Instagram app request paths, bodies and the `Allow` answer, the GraphQL query, the ₹499 payment, the lift, the EXAMPLE profile, the comment text and the idempotency key `8f3a...` are made up to explain the ideas (Instagram's app API is not public); the facts come from the pages above, checked against the script's fact-check table on 28 November 2026. The diagrams are drawn by `tools/diagrams_ep05.py`.
