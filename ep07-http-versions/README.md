# Episode 7: HTTP/1.1 vs HTTP/2 vs HTTP/3

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 7. The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [HTTP/1.1 vs HTTP/2 vs HTTP/3 Explained | System Design Ki Pathshala Ep 7](https://youtu.be/rj2QsQdeYt8) (public from Wed 2 Dec 2026, 8:30 PM IST)
- PDF of these notes: [ep07-http-versions.pdf](ep07-http-versions.pdf)
- Previous episode: [Ep 6: HTTP status codes, headers and cookies](../ep06-status-headers-cookies/README.md) · Next: [Ep 8: How HTTPS works](../ep08-https/README.md)

The running example is real: on a laptop at home, in Chrome, logged out, you open **instagram.com/virat.kohli** (Virat Kohli's public Instagram profile). On Sat 28 Nov 2026 that page made **66 requests**, all over HTTP/3. Two more real sites were tested the same day: **uidai.gov.in** (the Aadhaar website, still on HTTP/1.1) and **wikipedia.org** (on HTTP/2). The TCP and TLS times to Instagram (43 ms and 45 ms) were measured with `curl` from the same home WiFi. Things marked **EXAMPLE** are made up to explain an idea: the round number of **50 ms** for one round trip and every timing built from it, the 2 KB CSS file, HPACK's row 62, the connection ID and the Jio address.

## In one minute

- One Instagram profile page = **66 requests**: 1 HTML page, 2 CSS files, 22 JavaScript files, 23 photos and 18 small data calls. Half of all mobile web pages make more than 72. The three HTTP versions differ in **how these requests share connections**.
- **HTTP/1.0 (1996)**: a new TCP connection for every request, closed after the response. With a 50 ms round trip (EXAMPLE): handshake + request = 100 ms per request, 66 in a row = **6.6 s**, half of it handshakes.
- **HTTP/1.1 (1997)**: **keep-alive** is the default, so the connection stays open and the handshake happens once. But a connection still carries **one request at a time**: 50 + 66 × 50 = **3.3 s**. So browsers open **6 connections per origin**: 66 ÷ 6 = 11 per lane, 12 × 50 = **600 ms**.
- **Head-of-line blocking at the HTTP level**: a small file waits behind a big one on the same connection (a 2 KB CSS file behind a 245 KB image).
- **HTTP/2 (2015, grown from Google's SPDY)**: **one connection**, every response cut into binary **frames**, each frame tagged with a **stream number**. Frames of many files travel mixed and are sorted back at the other end: **multiplexing**. Round trips: **100 ms** for all 66. **HPACK** shrinks repeated headers to a table number (1 byte).
- But one problem stays **in TCP**: TCP hands bytes over **only in order**, so one lost packet stalls **every** HTTP/2 stream.
- **HTTP/3 (2022)** runs on **QUIC** (said "quick", 2021), built on **UDP** because TCP lives in every operating system and the boxes on the path block anything new. QUIC does order and resend itself, **per stream**: a lost packet stops only its own stream.
- QUIC also sets up faster (transport + TLS in **one round trip** instead of two; **0-RTT** on a repeat visit within 7 days) and survives a **network change** (WiFi to 4G) with a **connection ID**.
- Chrome learns that a site speaks HTTP/3 from the **`alt-svc`** header: Instagram sends `alt-svc: h3=":443"; ma=86400`. If UDP is blocked, the page simply stays on **HTTP/2**.
- **Today in India** (Cloudflare Radar, human traffic, late Nov 2026): HTTP/2 about **57 %**, HTTP/3 about **35 %**, HTTP/1.x about **9 %**. About one request in three already goes over UDP.

## 1. One page, 66 requests

A **request** is the browser asking a server: "give me this file". Every file is its own request: the HTML page only holds the **addresses** of the photos, scripts and styles, and the browser fetches each of them separately ([RFC 9110 §3.4](https://www.rfc-editor.org/rfc/rfc9110#section-3.4)).

Open instagram.com/virat.kohli in Chrome, logged out, with **DevTools** (Developer Tools) open on the **Network** tab. On Sat 28 Nov 2026 the first load made **66 requests**:

| What | How many | What it is | From |
|---|---|---|---|
| HTML (HyperText Markup Language) | 1 | the page's structure | `www.instagram.com` |
| CSS (Cascading Style Sheets) | 2 | the design | `static.cdninstagram.com` |
| JavaScript | 22 | the page's code | `static.cdninstagram.com` |
| Photos | 23 | the posts and the profile photo | `scontent-….cdninstagram.com` |
| Data calls | 18 | 17 fetch/XHR calls + 1 log beacon | `www.instagram.com` |

![One profile page, 66 requests](diagrams/01-sixty-six-requests.svg)

The count moves a little: a reload gave 68, and DevTools' own counter at the bottom can show a few more (it also lists requests that the browser's timing list leaves out). Think "about 66".

**Not just Instagram.** HTTP Archive crawls millions of websites every year. In its July 2025 crawl of **16.2 million websites**, the median page made **77 requests on desktop and 72 on mobile** ([Web Almanac 2025, Page Weight](https://almanac.httparchive.org/en/2025/page-weight)). So half of all mobile pages make more than 72.

**The question of this episode:** do these 66 requests go one by one, or all at once? HTTP/1.1, HTTP/2 and HTTP/3 give three different answers.

![The versions on a timeline](diagrams/02-versions-timeline.svg)

## 2. HTTP/1.0 and HTTP/1.1: connections and round trips

### HTTP/1.0: a new connection for every request

In **HTTP/1.0** ([RFC 1945](https://www.rfc-editor.org/rfc/rfc1945), May 1996), every request opened a **new TCP connection** (TCP = Transmission Control Protocol): think of it as a new line drawn between the laptop and the server. As soon as the response came back, the line was closed.

Drawing that line takes a **handshake**, and the handshake costs one **round trip**: a message goes to the server and the answer comes back ([RFC 9293 §3.5](https://www.rfc-editor.org/rfc/rfc9293#section-3.5)). Only then can the request go, which costs a second round trip.

**Worked example (EXAMPLE: one round trip = 50 ms).**

- Per request: handshake 50 ms + request 50 ms = **100 ms**.
- The requests went **one after another** ([MDN, Connection management in HTTP/1.x](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Connection_management_in_HTTP_1.x)): 66 × 100 ms = **6,600 ms = 6.6 seconds**, and **half** of that was only handshakes.

Is 50 ms realistic? From a home WiFi in India, `curl` measured **43 ms** for the TCP connection to Instagram (28 Nov 2026), so 50 is a fair round number. These sums count **round trips only**: no download time, no server time, no DNS, and the HTML is treated as one of the 66 instead of being fetched first.

### HTTP/1.1: keep-alive

So **HTTP/1.1** ([RFC 2068](https://www.rfc-editor.org/rfc/rfc2068), January 1997) made **keep-alive** (persistent connections) the default: after the response, the connection **stays open**, and the next request uses it. The handshake happens **once** ([RFC 9112 §9.3](https://www.rfc-editor.org/rfc/rfc9112#section-9.3): "HTTP/1.1 defaults to the use of persistent connections").

But one rule did not change: on one connection, **one request at a time**. The next request goes only after the whole response has arrived ([RFC 9113 §1](https://www.rfc-editor.org/rfc/rfc9113#section-1): "HTTP/1.0 allowed only one request to be outstanding at a time on a given TCP connection").

- One handshake + 66 requests in a row: 50 + 66 × 50 = **3,350 ms ≈ 3.3 seconds** (EXAMPLE).

![HTTP/1.0 vs HTTP/1.1 keep-alive, counted in round trips](diagrams/03-http10-vs-keepalive.svg)

### Six connections per origin

If one connection carries one request at a time, open several. Browsers open up to **6 connections at the same time** to one **origin** (origin = `https://` + the domain + the port). Chrome's DevTools docs write the reason a request is waiting as: "There are already six TCP connections open for this origin, which is the limit. (Applies to HTTP/1.0 and HTTP/1.1 only.)" ([Chrome DevTools, Network reference](https://developer.chrome.com/docs/devtools/network/reference)).

**Why not 60?** Every connection takes **memory on the server**. The 1999 rules ([RFC 2616 §8.1.4](https://www.rfc-editor.org/rfc/rfc2616#section-8.1.4)) even said a client "SHOULD NOT maintain more than 2 connections" to a server. Today's rules set no fixed number but still warn that "each connection consumes server resources" ([RFC 9112 §9.4](https://www.rfc-editor.org/rfc/rfc9112#section-9.4)). Browsers settled on 6.

**Worked example (EXAMPLE: all 66 requests from one domain; Instagram really uses three).**

- 66 ÷ 6 = **11 requests per lane**.
- One round for the six handshakes (they happen side by side), then 11 rounds of requests: **12 × 50 = 600 ms**.

![Six connections, 11 requests in each](diagrams/04-six-connections.svg)

### A real test: uidai.gov.in vs wikipedia.org

Many sites are still on HTTP/1.1, for example the Aadhaar website, **uidai.gov.in** (UIDAI = Unique Identification Authority of India). On 28 Nov 2026 we fired **18 requests at once** from the page itself (the snippet is in section 9):

- **uidai.gov.in** (every entry `http/1.1`): 6 connections were used; **6 requests went, 12 waited** in line and left only as connections became free (33 to 175 ms later).
- **en.wikipedia.org** (every entry `h2`, HTTP/2): **all 18 left in the same millisecond** (4-5 ms), on one connection, with no new connection opened.

![The real test: 6 went and 12 waited, vs all 18 at once](diagrams/05-real-test-uidai-wikipedia.svg)

### Head-of-line blocking at the HTTP level

Now say the six connections are busy with big files, like the **245 KB** background image `backgroundServiceBottom.webp` (the biggest file on uidai.gov.in's home page, 28 Nov 2026), and behind it waits a **2 KB** CSS file (EXAMPLE). The tiny file must wait for the big one in front of it.

This is **head-of-line blocking**: the one at the head of the line is stuck, so everyone behind is stuck too. Here it happens **at the HTTP level**: HTTP's own rule (one request at a time per connection) makes the line ([RFC 9112 §9.4](https://www.rfc-editor.org/rfc/rfc9112#section-9.4): a request that transfers very large content "would block subsequent requests on the same connection").

It is the supermarket billing counter: a full trolley in front of you, and you only hold one packet of Maggi.

![Head-of-line blocking at the HTTP level](diagrams/06-hol-http11.svg)

> **Beyond the video: pipelining and domain sharding.** HTTP/1.1 did allow **pipelining**: sending several requests on one connection without waiting ([RFC 9112 §9.3.2](https://www.rfc-editor.org/rfc/rfc9112#section-9.3.2)). But the server must still send the responses **in the same order**, so one slow response still blocks the rest, and buggy proxies broke it; browsers never turned it on by default ([MDN](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Connection_management_in_HTTP_1.x)). The other old trick was **domain sharding**: spreading files over `img1.example.com`, `img2.example.com`... to get 6 connections per domain. With HTTP/2 it hurts more than it helps, because every extra domain costs its own DNS lookup, handshake and TLS set-up, and the files can no longer share one connection.

## 3. HTTP/2: one connection, many streams

In **2009** Google tried a new protocol in Chrome called **SPDY** (said "speedy") ([Chromium Blog, "A 2x Faster Web", 11 Nov 2009](https://blog.chromium.org/2009/11/2x-faster-web.html)). **HTTP/2** grew out of it and became a standard in **May 2015** ([RFC 7540](https://www.rfc-editor.org/rfc/rfc7540); today's version is [RFC 9113](https://www.rfc-editor.org/rfc/rfc9113)).

**The idea: one connection, and every request on it at the same time.**

### Frames and streams

- HTTP/2 cuts every request and response into small pieces called **frames**.
- Every frame carries a **stream number**: which request this piece belongs to. One request and its response = one **stream** ([RFC 9113 §2](https://www.rfc-editor.org/rfc/rfc9113#section-2)).
- Frames of photos, JavaScript and CSS travel **mixed** on the one connection, and the stream number sorts each one back into its own file. This is **multiplexing**: one connection, many streams.

Like one truck carrying parcels for many houses: every parcel has a house number, so they can share the truck.

![HTTP/2 frames, streams and the 9-byte frame header](diagrams/07-http2-frames.svg)

Every frame starts with a fixed **9-byte header** ([RFC 9113 §4.1](https://www.rfc-editor.org/rfc/rfc9113#section-4.1)):

| Field | Size | What it says |
|---|---|---|
| Length | 3 bytes | how many bytes of data follow |
| Type | 1 byte | what kind of frame: `HEADERS`, `DATA`, `SETTINGS`... |
| Flags | 1 byte | extra signals, such as "this is the last frame of the stream" |
| Stream ID | 4 bytes (31 bits used) | which stream the frame belongs to |

Streams opened by the browser get **odd numbers**: 1, 3, 5... ([RFC 9113 §5.1.1](https://www.rfc-editor.org/rfc/rfc9113#section-5.1.1)).

**Binary, not text.** HTTP/1.1 sends text lines like `GET /virat.kohli/ HTTP/1.1`. HTTP/2 frames are **binary**: plain numbers that a machine reads faster and with fewer mistakes ([HTTP/2 FAQ](https://http2.github.io/faq/): binary protocols "are much less error-prone"). The request line becomes the pseudo-headers `:method`, `:path`, `:authority` and `:scheme`.

**Worked example (EXAMPLE, round trips only):** one round trip for the handshake, and one in which all 66 requests go together: 50 + 50 = **100 ms**. Compare: 6.6 s (HTTP/1.0), 3.3 s (keep-alive), 600 ms (6 connections).

### HPACK: smaller headers

Some headers are almost the same on **every** request: `User-Agent` (the browser's name; Chrome's is about **125 bytes**) and `Cookie`. Sending them 66 times is waste.

**HPACK** (header compression for HTTP/2, [RFC 7541](https://www.rfc-editor.org/rfc/rfc7541)) keeps **a table on both sides**. The first time a header goes in full and both sides add it to their table. From the next request on, only its **row number** goes, which fits in **1 byte** (a row number up to 126 fits in one byte, [RFC 7541 §6.1](https://www.rfc-editor.org/rfc/rfc7541#section-6.1)).

![HPACK: both tables, row 62](diagrams/08-hpack.svg)

Rows 1 to 61 are a **fixed table** written into the RFC; for example row 2 is `:method GET` ([RFC 7541 Appendix A](https://www.rfc-editor.org/rfc/rfc7541#appendix-A)). New headers are added from row 62 on, so "row 62 = this User-Agent" is an EXAMPLE of what the first added row could be.

### Server push: tried, then switched off

HTTP/2 also let a server **push** files the browser had not asked for yet. Few sites used it: Chrome counted "only 1.25% of HTTP/2 sites" using it, and switched it off by default in **Chrome 106** (2022) ([Chrome for Developers, Removing HTTP/2 Server Push from Chrome](https://developer.chrome.com/blog/removing-push)).

> **Beyond the video: how a browser picks HTTP/2, flow control and priorities.** Browsers speak HTTP/2 only over encrypted connections. The choice is made inside the TLS handshake with **ALPN** (Application-Layer Protocol Negotiation, [RFC 7301](https://www.rfc-editor.org/rfc/rfc7301)): the browser offers `h2` and `http/1.1`, and the server picks one (curl prints `ALPN: server accepted h2`; section 9 shows it in Python). Because every stream shares one connection, HTTP/2 has its own **flow control** per stream and per connection, so one big download cannot fill a slow receiver ([RFC 9113 §5.2](https://www.rfc-editor.org/rfc/rfc9113#section-5.2)). The first HTTP/2 also had a tree of **stream priorities**; it was hard to use and is deprecated in RFC 9113 (§5.3), replaced by the simpler `Priority` header of [RFC 9218](https://www.rfc-editor.org/rfc/rfc9218). Push's practical replacement is **103 Early Hints** ([RFC 8297](https://www.rfc-editor.org/rfc/rfc8297)): the server tells the browser early which files it will need, and the browser fetches them itself.

## 4. The problem left in TCP

HTTP/2 fixed the line at the HTTP level. One problem stayed, **under** HTTP, in TCP.

- TCP sends data in **packets** (segments) and hands the bytes to the browser **only in order** ([RFC 9293 §2.2](https://www.rfc-editor.org/rfc/rfc9293#section-2.2)).
- If a packet in the middle is lost, the packets that arrived after it **wait** until the lost one is sent again ([RFC 9293 §3.10.7.4](https://www.rfc-editor.org/rfc/rfc9293#section-3.10.7.4)).
- All 66 HTTP/2 streams ride on **one** TCP connection, and TCP **knows nothing about streams**: for TCP it is one line of bytes.
- So one lost packet of a photo also holds back the JavaScript and CSS that have **already arrived**. RFC 9114 says it plainly: with HTTP/2, "a lost or reordered packet causes all active transactions to experience a stall" ([RFC 9114 §1.1](https://www.rfc-editor.org/rfc/rfc9114#section-1.1)).

The HTTP-level head-of-line blocking is gone, but **TCP-level head-of-line blocking** remains: a single-lane road where one stalled car stops every car behind it.

![One lost packet: TCP stalls all streams, QUIC only one](diagrams/09-tcp-hol-vs-quic.svg)

> **Beyond the video: HTTP/2 can lose to HTTP/1.1.** With six HTTP/1.1 connections, a lost packet stalls one of six lanes; with one HTTP/2 connection it stalls everything, and TCP's congestion control also slows the only connection there is. So on very lossy links (a weak mobile signal, a crowded WiFi) HTTP/2 can be slower than HTTP/1.1. That is part of why HTTP/3 was built.

## 5. HTTP/3: QUIC over UDP

### Why not just fix TCP?

The fix was needed in TCP itself, but:

- TCP is built into **every device's operating system**, so a change waits for every phone, laptop and server to update.
- The **firewalls** (the network's security guards) and **routers** on the way understand TCP only in its old form. When something new shows up, many block or break it.

Google's engineers wrote in 2017 that "simple protocol changes are now expected to take upwards of a decade to see significant deployment" ([Langley et al., "The QUIC Transport Protocol: Design and Internet-Scale Deployment", SIGCOMM 2017](https://research.google/pubs/the-quic-transport-protocol-design-and-internet-scale-deployment/), §2).

![Why not fix TCP](diagrams/10-why-not-fix-tcp.svg)

### QUIC: built on UDP, inside the app

So they built a new protocol on **UDP** (User Datagram Protocol), TCP's simple sibling: UDP just sends packets, with **no** promise of order or resend ([RFC 768](https://www.rfc-editor.org/rfc/rfc768)), but it gets through **almost every network**.

On top of it runs **QUIC** (said "quick"; a name, not an acronym). QUIC does the order and the resend **itself** ([RFC 9000 §2, §13](https://www.rfc-editor.org/rfc/rfc9000)), and it runs **inside the browser**, not the operating system, so it updates with Chrome. In the paper's words, the "use of UDP allows QUIC packets to traverse middleboxes" (the boxes on the path).

- **QUIC** became a standard in **May 2021** ([RFC 9000](https://www.rfc-editor.org/rfc/rfc9000)).
- **HTTP/3**, HTTP on top of QUIC, in **June 2022** ([RFC 9114](https://www.rfc-editor.org/rfc/rfc9114)).

### Gain 1: a lost packet stops only its own stream

QUIC knows the streams and keeps **a separate order for each one**. If a packet of one photo is lost, only that photo waits; the other files go straight to the browser ([RFC 9114 §2](https://www.rfc-editor.org/rfc/rfc9114#section-2): "one stream that is blocked or suffers packet loss does not prevent progress on other streams"). See the lower half of the diagram in section 4.

### Gain 2: a faster set-up

Every byte to Instagram is **encrypted** (scrambled), by **TLS** (Transport Layer Security, [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)). TLS 1.3 needs one round trip to agree on the **keys** (the secret numbers). So:

- **HTTP/2** (TCP, then TLS): **two round trips** before the first request. Measured from the home WiFi to Instagram on 28 Nov 2026: TCP **43 ms** + TLS **45 ms** (curl).
- **HTTP/3**: TLS is built **inside** QUIC, so both are done in **one round trip** ([RFC 9000 §7](https://www.rfc-editor.org/rfc/rfc9000#section-7), [RFC 9001](https://www.rfc-editor.org/rfc/rfc9001)): half the wait.
- **0-RTT** (zero round-trip time): if you connected to the **same server in the last 7 days**, the request can go **with the very first packet** ([RFC 9001 §4.6](https://www.rfc-editor.org/rfc/rfc9001#section-4.6): TLS 1.3 "sets a limit of seven days").

![Set-up round trips: TCP + TLS, QUIC, 0-RTT](diagrams/11-setup-round-trips.svg)

> **Beyond the video: why 0-RTT is used only for safe requests.** Data sent in the first packet can be **recorded and replayed** by an attacker, because the server cannot yet prove it is a fresh request ([RFC 8446 §8](https://www.rfc-editor.org/rfc/rfc8446#section-8), [RFC 9001 §9.2](https://www.rfc-editor.org/rfc/rfc9001#section-9.2)). A replayed `GET` of a profile is harmless; a replayed payment is not. So clients and servers allow 0-RTT only for safe, idempotent requests (Ep 5's words), and a server can answer `425 Too Early` to make the client wait for the full handshake ([RFC 8470](https://www.rfc-editor.org/rfc/rfc8470)). How TLS makes its keys is the next episode.

### Gain 3: the connection survives a network change

You are watching reels on the home WiFi, you walk out of the house, and the phone switches to **Jio 4G**.

- A TCP connection is defined by **four numbers**: the phone's address and port, and the server's address and port ([RFC 9293 §3.1-3.2](https://www.rfc-editor.org/rfc/rfc9293#section-3.1)). A **port** is which door on the machine: which program the data is for.
- On 4G the phone's address changes (at home it was the home router's, say `203.0.113.7`; now it is a Jio address, both EXAMPLE values). One of the four numbers changed, so for TCP this is a **new connection**: handshake again, TLS again.
- QUIC gives every connection a **connection ID** that stays the same when the address changes, so the connection keeps going. This is **connection migration** ([RFC 9000 §9](https://www.rfc-editor.org/rfc/rfc9000#section-9): it allows "connections to survive changes to endpoint addresses").

![Connection migration from WiFi to 4G](diagrams/12-connection-migration.svg)

### How does Chrome know a site speaks HTTP/3?

The first time, Chrome goes over **TCP** (HTTP/2 or 1.1), because it does not know yet. The response carries a header, **`alt-svc`** (alternative service, [RFC 7838](https://www.rfc-editor.org/rfc/rfc7838)). Instagram's, captured with curl on 28 Nov 2026:

```http
HTTP/2 200
alt-svc: h3=":443"; ma=86400
```

| Part | Meaning |
|---|---|
| `h3` | HTTP/3 is available too |
| `:443` | on port 443, over UDP |
| `ma=86400` | max age: remember this for 86,400 seconds = **1 day** |

On the next request Chrome **tries QUIC** ([RFC 9114 §3.1.1](https://www.rfc-editor.org/rfc/rfc9114#section-3.1.1)). That is why the very first load of a site can show `h2` in DevTools and a reload shows `h3`.

![alt-svc, and the fallback when UDP is blocked](diagrams/13-alt-svc-fallback.svg)

> **Beyond the video: more about QUIC.** A second way to learn about HTTP/3 is a DNS **HTTPS record** ([RFC 9460](https://www.rfc-editor.org/rfc/rfc9460)): the address lookup itself says "h3 works here", so even the first connection can use QUIC. QUIC has its own loss detection and congestion control ([RFC 9002](https://www.rfc-editor.org/rfc/rfc9002)), and since it runs in the app, they can be improved with an app update. HTTP/3 cannot use HPACK, because HPACK expects headers to arrive in order; it uses **QPACK** instead ([RFC 9204](https://www.rfc-editor.org/rfc/rfc9204)). And it is not just Google: Meta wrote in October 2020 that more than 75 % of its internet traffic used QUIC and HTTP/3, Instagram included ([Meta Engineering, "How Facebook is bringing QUIC to billions"](https://engineering.fb.com/2020/10/21/networking-traffic/how-facebook-is-bringing-quic-to-billions/)).

## 6. Who uses what today

**Cloudflare** sits in front of millions of websites and publishes what its traffic looks like on **Cloudflare Radar**. Adoption & Usage → "HTTP/1.x vs. HTTP/2 vs. HTTP/3", human traffic, the 7 days 21-27 Nov 2026, read on 28 Nov ([radar.cloudflare.com/adoption-and-usage/in](https://radar.cloudflare.com/adoption-and-usage/in)):

| Where | HTTP/1.x | HTTP/2 | HTTP/3 |
|---|---|---|---|
| India | 8.8 % | 56.6 % | 34.6 % |
| Worldwide | 8.3 % | 57.8 % | 33.9 % |

So about **one request in three** already goes over UDP. (The numbers move a little day by day: the screenshot in the video, taken on 29 Nov, shows 8.7 / 56.7 / 34.6 % for India.)

![Cloudflare Radar: who uses what](diagrams/14-today-cloudflare.svg)

**See it yourself in DevTools:** in the Network tab, **right-click a column header** and tick **Protocol** ([Chrome DevTools, Network reference](https://developer.chrome.com/docs/devtools/network/reference)). On 28 Nov 2026: instagram.com/virat.kohli showed **`h3`**, wikipedia.org **`h2`**, uidai.gov.in **`http/1.1`**. If a site shows `h2` the first time, reload: Chrome learns about h3 from `alt-svc`.

Other sites tested with curl the same day: `alt-svc` with h3 from google.com, youtube.com, india.gov.in, zomato.com, amazon.in and cloudflare.com; HTTP/2 without `alt-svc` from wikipedia.org and flipkart.com; HTTP/1.1 from uidai.gov.in, onlinesbi.sbi and indianrail.gov.in.

## 7. HTTP/1.1 vs HTTP/2 vs HTTP/3 at a glance

| | HTTP/1.1 | HTTP/2 | HTTP/3 |
|---|---|---|---|
| Year | 1997 (RFC 2068; today RFC 9112) | 2015 (RFC 7540; today RFC 9113) | 2022 (RFC 9114) |
| Runs on | TCP (+ TLS for https) | TCP + TLS | QUIC on UDP (TLS 1.3 inside) |
| Requests per connection | one at a time (keep-alive reuses it) | all at once, as streams | all at once, as streams |
| Connections per origin | up to 6 in browsers | 1 | 1 |
| Format | text lines | binary frames | binary frames |
| Header compression | none | HPACK | QPACK |
| Head-of-line blocking | at the HTTP level | at the TCP level: one lost packet stalls all streams | only the stream that lost a packet |
| Set-up before the first request | TCP + TLS: 2 round trips | TCP + TLS: 2 round trips | 1 round trip; 0-RTT on a repeat visit |
| Network change (WiFi → 4G) | new connection | new connection | connection ID: carries on |
| Example site (28 Nov 2026) | uidai.gov.in | wikipedia.org | instagram.com |

**In short.** HTTP/1.1: one request at a time per connection, so 6 connections. HTTP/2: everything together on one connection, but one lost TCP packet stops everything. HTTP/3: every stream separate, set-up in one round trip, and the connection survives a network change.

## 8. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Tagged**: an interview-prep site lists the question under that company. It does not say that anyone was asked it.
- **Common topic**: it appears on many interview preparation lists.
- **Our question**: written by us to test the idea.

The first three are the video's interview round. Try each one before you read the answer.

### From the video

**1. What is HTTP/2?**

*Reported · Tripjack · SDE-1 (Software Development Engineer 1), Delhi · Technical Round 3 · LeetCode Discuss, posted 18 Aug 2026.* The candidate lists "What is HTTP/2?" among the round's questions. [The post](https://leetcode.com/discuss/post/8467496/tripjack-sde-1-interview-experience-by-s-nqdv/)

HTTP/2 is the version of HTTP that runs **many requests at the same time on one TCP connection**. Every request is a **stream**, and the data travels in **binary frames**, each with its stream number, so frames of different files can be mixed and sorted back: **multiplexing** (section 3).

A strong answer adds the contrast and the limit:

- **vs keep-alive:** HTTP/1.1 also reuses a connection, but carries one request at a time on it, so browsers open 6 connections.
- **HPACK** shrinks repeated headers to a table index.
- **The limit:** all streams share one TCP connection, so **one lost TCP packet stalls every stream** (TCP-level head-of-line blocking). HTTP/3 fixes that.

**2. Where does head-of-line blocking happen in HTTP/1.1, HTTP/2 and HTTP/3?**

*Tagged · ByteDance · Software Engineer · Technical Screen · PracHub (an interview-prep site).* Listed in the question "gRPC vs HTTP, and HTTP/1.1 vs HTTP/2 vs HTTP/3 compared". [The question](https://prachub.com/interview-questions/grpc-vs-http-and-http-1-1-vs-http-2-vs-http-3-compared)

| Version | Where it blocks | What waits |
|---|---|---|
| HTTP/1.1 | at the **HTTP level** | a request waits for the one in front of it on the same connection |
| HTTP/2 | at the **TCP level** | one lost packet: **every** stream on the connection waits for the resend |
| HTTP/3 | only inside **one stream** | only the stream whose packet was lost; the others keep going |

(Sections 2, 4 and 5; diagrams 6 and 9.)

**3. An office network blocks UDP, and someone opens instagram.com in Chrome. What happens?**

*Tagged · ByteDance · Software Engineer · the same question's follow-up · PracHub* ("A corporate network blocks UDP. What happens to an HTTP/3 client?").

**The page opens, over HTTP/2.** The browser starts on **TCP** anyway, learns about HTTP/3 from `alt-svc`, then **tries QUIC** on UDP port 443. The QUIC packets get no answer, so the browser **stays on TCP** (HTTP/2). HTTP/3's own rules say that when QUIC cannot connect, "clients SHOULD attempt to use TCP-based versions of HTTP" ([RFC 9114 §3.1](https://www.rfc-editor.org/rfc/rfc9114#section-3.1)). Chrome in fact races QUIC against TCP + TLS and uses whichever works (QUIC paper, §3). The user sees no error; DevTools shows `h2`.

### More practice

**4. Why do browsers open 6 connections per domain, and why don't they with HTTP/2?** *Common topic.* With HTTP/1.1 one connection carries one request at a time, so parallel connections are the only way to load files side by side; 6 is the browsers' balance between speed and the memory every connection costs the server (RFC 9112 §9.4). With HTTP/2 one connection already carries all requests at once, and the limit in Chrome applies to HTTP/1.0 and 1.1 only.

**5. What is keep-alive, and what problem does it not solve?** *Common topic.* A persistent connection: it stays open after a response, so later requests skip the TCP (and TLS) handshake. It is the default since HTTP/1.1. It does not let two requests share the connection at the same time, so a slow response still blocks the next one.

**6. Why is QUIC built on UDP instead of changing TCP?** *Common topic.* TCP lives in every operating system, and firewalls and routers on the path block or break TCP they do not recognise; a TCP change takes "upwards of a decade" to spread. UDP passes almost everywhere, and QUIC on top of it runs in the app, so it can change with an app update. QUIC adds the order, resend and encryption itself.

**7. Is HTTP/2 always faster than HTTP/1.1?** *Common topic.* No. On a clean network it usually is (one handshake, no queue, smaller headers). On a lossy network, one lost packet stalls all streams on its single TCP connection, while six HTTP/1.1 connections lose only one lane; HTTP/2 can then be slower (section 4, Beyond the video).

**8. What is 0-RTT, and what is its risk?** *Our question.* On a repeat connection to the same server (within 7 days), QUIC (and TLS 1.3) can send the request in the first packet, with no wait at all. The risk is **replay**: an attacker can resend that first packet. So 0-RTT is used only for safe requests like GET, never for a payment (section 5, Beyond the video).

**9. A user on a train keeps switching between WiFi and 4G. Which HTTP version helps, and how?** *Our question.* HTTP/3. A TCP connection is tied to the four numbers (both addresses and ports), so a new address means a new connection, a new handshake and a new TLS set-up. QUIC uses a connection ID that stays the same, so the connection migrates and the download carries on.

**10. How does a browser find out that a server supports HTTP/3?** *Common topic.* From the `alt-svc` response header on an earlier TCP connection (`h3=":443"; ma=86400`: HTTP/3 on UDP 443, remember for a day), or from a DNS HTTPS record. That is why the first load can show `h2` and a reload `h3`.

**11. You moved your site to HTTP/2 and still serve images from `img1`…`img4.yoursite.com`. Keep it?** *Our question.* No. That is domain sharding, a trick for HTTP/1.1's 6-connection limit. With HTTP/2 every extra domain adds a DNS lookup, a TCP + TLS set-up and a separate connection that cannot share HPACK tables or priorities. Serve them from one origin.

## 9. Try it yourself

1. **See the protocol of every request.** Open instagram.com/virat.kohli, DevTools (F12, or Command+Option+I on a Mac) → Network → right-click a column header → tick **Protocol** → reload. Then try wikipedia.org and uidai.gov.in.

2. **Which version does a site speak?**

```bash
curl -s -o /dev/null --http2 -w '%{http_version}\n' https://en.wikipedia.org/     # 2
curl -s -o /dev/null --http2 -w '%{http_version}\n' https://uidai.gov.in/en/      # 1.1
```

   `--http2` offers HTTP/2; the server picks. curl prints `2` or `1.1`.

3. **Instagram's alt-svc header.**

```bash
curl -sI --http2 https://www.instagram.com/ | grep -i -E '^HTTP|alt-svc'
```

```text
HTTP/2 200
alt-svc: h3=":443"; ma=86400
```

4. **Time the two round trips: TCP, then TLS.**

```bash
curl -s -o /dev/null --http2 -w 'tcp %{time_connect}s   tcp+tls %{time_appconnect}s\n' https://www.instagram.com/
```

   TLS alone = the second number minus the first. On 28 Nov 2026 from a home WiFi: 43 ms and then 45 ms more. Your numbers depend on your network; run it a few times (the first run also includes the DNS lookup).

5. **Watch the server pick the protocol, in Python.** The browser offers `h2` and `http/1.1` inside the TLS handshake (ALPN), and the server chooses:

```python
import socket, ssl

for host in ["www.instagram.com", "en.wikipedia.org", "uidai.gov.in"]:
    ctx = ssl.create_default_context()
    ctx.set_alpn_protocols(["h2", "http/1.1"])                     # what we offer, best first
    with socket.create_connection((host, 443), timeout=10) as tcp:  # round trip 1: TCP
        with ctx.wrap_socket(tcp, server_hostname=host) as tls:     # round trip 2: TLS
            print(f"{host:20} {tls.selected_alpn_protocol()}  {tls.version()}")
```

```text
www.instagram.com    h2  TLSv1.3
en.wikipedia.org     h2  TLSv1.3
uidai.gov.in         http/1.1  TLSv1.3
```

   (Instagram says `h2` here because this is TCP; Chrome reaches it with `h3` over QUIC.)

6. **The 18-request test from the video.** Open `https://uidai.gov.in/en/`, then DevTools → Console, and paste:

```js
performance.clearResourceTimings();
await Promise.all(Array.from({length: 18}, (_, i) =>
  fetch('/favicon.ico?cm=' + Date.now() + '_' + i, {cache: 'no-store'})));
performance.getEntriesByType('resource')
  .map(e => [e.nextHopProtocol, Math.round(e.requestStart)])
```

   You see `http/1.1` and two groups of start times: 6 early, 12 later. On `en.wikipedia.org` use the path `/static/favicon/wikipedia.ico`: every entry is `h2` and all 18 start together.

7. **The round-trip maths in a few lines** (EXAMPLE 50 ms, round trips only):

```python
import math

rtt, n = 50, 66
http10    = n * (rtt + rtt)                  # handshake + request, every time
keepalive = rtt + n * rtt                    # one handshake, then one at a time
six_lanes = rtt + math.ceil(n / 6) * rtt     # 6 handshakes together, then 11 rounds
http2     = rtt + rtt                        # one handshake, all 66 in one round
for name, ms in [("HTTP/1.0", http10), ("HTTP/1.1 keep-alive", keepalive),
                 ("HTTP/1.1, 6 connections", six_lanes), ("HTTP/2", http2)]:
    print(f"{name:24} {ms:5} ms")
```

```text
HTTP/1.0                  6600 ms
HTTP/1.1 keep-alive       3350 ms
HTTP/1.1, 6 connections    600 ms
HTTP/2                     100 ms
```

## 10. One-page revision

- **66 requests** for instagram.com/virat.kohli (28 Nov 2026): 1 HTML (structure) + 2 CSS (design) + 22 JS (code) + 23 photos + 18 data calls. Median page 2025: 72 mobile, 77 desktop (HTTP Archive). Each file = one request.
- **HTTP/1.0 (1996, RFC 1945)**: new TCP connection per request, closed after. Handshake = 1 round trip. 50 ms RTT (EXAMPLE): 100 ms per request, 66 in a row = **6.6 s**, half handshakes.
- **HTTP/1.1 (1997, RFC 2068 → 9112)**: **keep-alive** default; handshake once; still **one request at a time** per connection: 50 + 66 × 50 = **3.3 s**.
- **6 connections per origin** (Chrome, HTTP/1.x only; RFC 2616 said 2; RFC 9112 no number; each connection costs server memory): 66 ÷ 6 = 11 → 12 × 50 = **600 ms**. uidai.gov.in test: 6 went, 12 waited.
- **HOL blocking, HTTP level**: 2 KB CSS behind a 245 KB image on the same connection. Billing counter.
- **HTTP/2 (2015, RFC 7540 → 9113, from Google's SPDY 2009)**: one connection, **binary frames** with a **stream ID** (9-byte header: length, type, flags, stream ID; client streams odd), **multiplexing**. 50 + 50 = **100 ms**. Wikipedia test: all 18 at once. **HPACK**: tables on both sides, repeated header = index, 1 byte (static rows 1-61, `:method GET` = 2). **Server push**: 1.25 % of sites, off since Chrome 106.
- **HOL blocking, TCP level**: TCP delivers in order; one lost packet stalls **all** HTTP/2 streams. Single-lane road.
- **Why not fix TCP**: it lives in the OS; middleboxes block the unknown; "upwards of a decade" (QUIC paper, 2017).
- **QUIC (RFC 9000, 2021)** on **UDP** (no order, no resend, passes almost everywhere); QUIC adds order + resend per stream + TLS 1.3, in the app. **HTTP/3 (RFC 9114, 2022)** on QUIC.
- **Gains**: (1) lost packet stops only its stream; (2) set-up 1 round trip instead of 2 (TCP 43 + TLS 45 ms to Instagram); **0-RTT** within 7 days (replay risk: safe requests only); (3) **connection ID** → **connection migration** (WiFi → Jio 4G). TCP connection = 4 numbers (2 addresses, 2 ports).
- **Discovery**: first visit over TCP; `alt-svc: h3=":443"; ma=86400` = HTTP/3 on UDP 443, remember 1 day; next request tries QUIC. UDP blocked → stays on HTTP/2 (RFC 9114 §3.1).
- **Today** (Cloudflare Radar, India, human traffic, 21-27 Nov 2026): HTTP/2 56.6 %, HTTP/3 34.6 %, HTTP/1.x 8.8 %: 1 in 3 requests on UDP. DevTools → right-click header → **Protocol**: Instagram h3, Wikipedia h2, uidai.gov.in http/1.1.
- **Short**: 1.1 = one at a time per connection, so 6 connections · 2 = all together on one connection, but one lost TCP packet stops all · 3 = every stream separate, 1-RTT set-up, survives a network change.
- Next: Ep 8. Every Instagram request is encrypted. On a café's free WiFi, on a site with no padlock that says "Not secure", what can the WiFi owner read?

## Sources

- HTTP: [RFC 9110, HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110) (§3.4) · [RFC 9112, HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112) (§9.3, §9.3.2, §9.4) · [RFC 9113, HTTP/2](https://www.rfc-editor.org/rfc/rfc9113) (§1, §2, §4.1, §5.1.1, §5.2, §5.3) · [RFC 7541, HPACK](https://www.rfc-editor.org/rfc/rfc7541) (§2.3, §6.1, Appendix A) · [RFC 9114, HTTP/3](https://www.rfc-editor.org/rfc/rfc9114) (§1.1, §2, §3.1, §3.1.1) · [RFC 9204, QPACK](https://www.rfc-editor.org/rfc/rfc9204) · [RFC 7838, Alt-Svc](https://www.rfc-editor.org/rfc/rfc7838) (§3) · [RFC 9218, Extensible Priorities](https://www.rfc-editor.org/rfc/rfc9218) · [RFC 8297, 103 Early Hints](https://www.rfc-editor.org/rfc/rfc8297) · [RFC 9460, SVCB and HTTPS records](https://www.rfc-editor.org/rfc/rfc9460) · [RFC 8470, 425 Too Early](https://www.rfc-editor.org/rfc/rfc8470)
- History: [RFC 1945, HTTP/1.0](https://www.rfc-editor.org/rfc/rfc1945) (May 1996) · [RFC 2068, HTTP/1.1](https://www.rfc-editor.org/rfc/rfc2068) (Jan 1997) · [RFC 2616](https://www.rfc-editor.org/rfc/rfc2616) (1999, §8.1.4) · [RFC 7540, HTTP/2](https://www.rfc-editor.org/rfc/rfc7540) (May 2015) · [Chromium Blog, "A 2x Faster Web"](https://blog.chromium.org/2009/11/2x-faster-web.html) (11 Nov 2009) · [MDN, Evolution of HTTP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Evolution_of_HTTP) · [MDN, Connection management in HTTP/1.x](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Connection_management_in_HTTP_1.x) · [HTTP/2 FAQ](https://http2.github.io/faq/)
- Transport and security: [RFC 9293, TCP](https://www.rfc-editor.org/rfc/rfc9293) (§2.2, §3.1-3.2, §3.5, §3.10.7.4) · [RFC 768, UDP](https://www.rfc-editor.org/rfc/rfc768) · [RFC 9000, QUIC](https://www.rfc-editor.org/rfc/rfc9000) (§2, §5.1, §7, §9, §13) · [RFC 9001, QUIC + TLS](https://www.rfc-editor.org/rfc/rfc9001) (§4.6, §9.2) · [RFC 9002, QUIC loss detection](https://www.rfc-editor.org/rfc/rfc9002) · [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) (§2, §8) · [RFC 7301, ALPN](https://www.rfc-editor.org/rfc/rfc7301) · Langley et al., [The QUIC Transport Protocol: Design and Internet-Scale Deployment](https://research.google/pubs/the-quic-transport-protocol-design-and-internet-scale-deployment/), SIGCOMM 2017 · [Meta Engineering, How Facebook is bringing QUIC to billions](https://engineering.fb.com/2020/10/21/networking-traffic/how-facebook-is-bringing-quic-to-billions/) (21 Oct 2020)
- Browsers and data: [Chrome DevTools, Network reference](https://developer.chrome.com/docs/devtools/network/reference) · [Chrome for Developers, Removing HTTP/2 Server Push from Chrome](https://developer.chrome.com/blog/removing-push) (Aug 2022) · [HTTP Archive, Web Almanac 2025, Page Weight](https://almanac.httparchive.org/en/2025/page-weight) and [methodology](https://almanac.httparchive.org/en/2025/methodology) · [Web Almanac 2024, HTTP](https://almanac.httparchive.org/en/2024/http) · [Cloudflare Radar, Adoption & Usage, India](https://radar.cloudflare.com/adoption-and-usage/in)
- Real measurements (Sat 28 Nov 2026, a Mac on home WiFi): the 66 requests of instagram.com/virat.kohli (Chrome 156, logged out, every entry `h3`); the 18-request tests on uidai.gov.in (`http/1.1`) and en.wikipedia.org (`h2`); uidai.gov.in's 245 KB `backgroundServiceBottom.webp`; `curl --http2` to www.instagram.com (TLSv1.3, `alt-svc: h3=":443"; ma=86400`, TCP 43 ms, TLS 43-48 ms over five runs).
- Interview sources: [Tripjack SDE-1, LeetCode Discuss](https://leetcode.com/discuss/post/8467496/tripjack-sde-1-interview-experience-by-s-nqdv/) (read 28 Nov 2026) · [PracHub, gRPC vs HTTP, and HTTP/1.1 vs HTTP/2 vs HTTP/3 compared](https://prachub.com/interview-questions/grpc-vs-http-and-http-1-1-vs-http-2-vs-http-3-compared) (ByteDance tag, read 28 Nov 2026)
- The 50 ms round trip and the timings built from it, the 2 KB CSS file, HPACK row 62, the connection ID `7c1e...`, the address `203.0.113.7` and the Jio address are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table (28 Nov 2026). Diagrams: `tools/diagrams_ep07.py`.
