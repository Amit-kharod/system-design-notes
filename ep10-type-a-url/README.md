# Episode 10: What Happens When You Type a URL?

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 10, the last episode of Module 1. The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [What Happens When You Type a URL? (System Design Ki Pathshala Ep 10)](https://youtu.be/uF2A3ME6sBM), public from Tue 8 Dec 2026, 8:30 PM IST
- PDF of these notes: [ep10-type-a-url.pdf](ep10-type-a-url.pdf)
- Previous episode: [Ep 9: OSI Model & TCP/IP Layers](../ep09-osi-layers/README.md) · Next: [Ep 11: Latency & Throughput](../ep11-latency-throughput/README.md)

The running example is real: on a laptop on home WiFi, you type **instagram.com/virat.kohli** (Virat Kohli's public Instagram profile, without `www`, as people type it) and press Enter. Every time in these notes comes from **one real page load**, measured on **Sat 28 Nov 2026, 10:28 AM IST** with Chrome 145 (Chrome for Testing 145.0.7632.6) and a brand-new, empty profile, logged out, timed by Chrome's own network timing (the numbers DevTools' Timing tab shows) and the page's Navigation and Paint Timing. **HTTP/3 was switched off** for that load, so that TCP and TLS show up as separate steps; the same load with HTTP/3 on gives the QUIC numbers of section 6. `curl`, `dig` and `ping` on the same Mac cross-check every step. The headers come from `curl` that morning, the certificate from `openssl` on 7 Dec 2026. Server addresses are left out on purpose. Things marked **EXAMPLE** are made up to explain an idea: the +3 letter shift, the small numbers of the key share (2, 13, the secrets 4 and 5), the attacker and its key share 7, the replayed signature, the `sessionid` cookie value and the 200 ms average at the end.

## In one minute

- **Before anything is sent**, Chrome decides two things on its own: `instagram.com` has a known ending (.com), so it is an **address**, not a search; and Instagram is on Chrome's **HSTS** list (HTTP Strict Transport Security), so it goes to **https**, never http.
- **DNS** (Domain Name System) turns the name into an **IP address** (Internet Protocol address): Chrome's cache → the operating system's → the **resolver** (your ISP's). Only if nobody remembers: **root server → .com servers → Instagram's own name servers**. Every answer has a **TTL** (Time To Live): `.com`'s list 2 days, Instagram's address only **60 s**. This load: from the resolver's memory, **5 ms**.
- **TCP** (Transmission Control Protocol) opens a connection on **port 443** with **SYN, SYN-ACK, ACK**: one round trip, **40 ms**, to a Meta server in **Chennai**.
- **TLS 1.3** (Transport Layer Security) locks it, in **one round trip, 43 ms**. The key is **never sent**: each side sends a **key share** and builds the same key (small numbers: public 2 and 13, secrets 4 and 5, shares 3 and 6, key **9**; real TLS: X25519). The **certificate** says who the server is (signed by **DigiCert**, a Certificate Authority) and the **digital signature**, made with the **private key** and checked with the **public key**, proves it.
- **HTTP/3** runs on **QUIC**, which does the TCP and TLS work together: **43 ms instead of 83**.
- **The request** `GET /virat.kohli` with its headers (and your cookie) travels as an HTTP letter in a TLS lock in a TCP/IP box. It reaches Meta's **edge server** in Chennai, then a **data center**, a **load balancer** and the **app server** that builds the page.
- **The answers**: first a **301** (Moved Permanently) to `www.instagram.com`, which costs **253 ms** only because `www` was not typed; then **200 OK** with `no-store` and the HSTS header, and **806 KB of HTML sent as 133 KB** (compressed).
- **The browser draws**: HTML → **DOM**, CSS → **CSSOM** (CSS is render-blocking), both → **render tree** → **layout** → **paint**. **First paint at 1.06 s.**
- **Where the second goes**: DNS + TCP + TLS = **88 ms, 8 %**. Request → whole HTML = **647 ms, 61 %**: the first byte after **301 ms** (40 on the network, **about 260 inside Instagram**), then **346 ms** of download.

## 1. Press Enter: address or search, and https

You type `instagram.com/virat.kohli` in Chrome on a laptop and press Enter. About **one second** later (1.06 s in our load), Virat Kohli's profile starts to appear. The big question of this episode: **most of that second does not go into the connection handshakes. So where does it go?**

![One Enter, about one second: the whole road](diagrams/01-the-road.svg)

**Address or search?** The first thing Chrome does is not network work at all: it reads what you typed. `instagram.com` ends in a known ending, **.com**, so it is an **address**. Had you typed `virat kohli` (with a space and no .com), Chrome would have opened a Google search. Chromium's address-bar code says it in so many words: "If the host has a known TLD or a port, it's probably a URL", and with a space in the host "we assume this is a search" ([Chromium `autocomplete_input.cc`](https://chromium.googlesource.com/chromium/src/+/main/components/omnibox/browser/autocomplete_input.cc)). (TLD = top-level domain, the last part of a name, such as .com.)

**The URL.** The whole address is a **URL**, a **Uniform Resource Locator** ([RFC 3986 §3](https://www.rfc-editor.org/rfc/rfc3986#section-3)). The computer that sends the page is the **server**. Chrome reads two parts:

| Part | Here | Means |
|---|---|---|
| host | `instagram.com` | **which server** to talk to |
| path | `/virat.kohli` | **which page** on it |
| scheme | `https://` | you never typed it; Chrome adds it |

**HTTP and HTTPS.** Chrome and the server talk in **HTTP**, the **HyperText Transfer Protocol** ([RFC 9110](https://www.rfc-editor.org/rfc/rfc9110)). In plain HTTP everything travels as **plain text**: anyone on the way can read it. **HTTPS** (HTTP Secure) sends the same HTTP **encrypted**, that is, scrambled, so nobody on the way can read it.

**https without typing it.** You did not type `https`, yet Chrome never goes to `http`. `instagram.com` is on Chrome's **HSTS** list, **HTTP Strict Transport Security**: "always open this site over https" ([RFC 6797](https://www.rfc-editor.org/rfc/rfc6797); [hstspreload.org](https://hstspreload.org/?domain=instagram.com) shows it as "preloaded").

So, after Enter and **before asking Instagram anything**, Chrome has decided two things: it is an address, and it must use https.

![Before anything is sent](diagrams/02-url-and-https.svg)

> **Beyond the video: what the measured load really logged.** In our run, Chrome turned `http://instagram.com/virat.kohli` into `https://...` with an internal redirect (status 307, reason `HttpsUpgrades`) that never touched the network; the first network step, DNS, came after it. The reason said `HttpsUpgrades`, not `HSTS`, although instagram.com is preloaded. `HttpsUpgrades` is Chrome's newer rule that tries https first for **every** site ([Chromium Blog, "Towards HTTPS by default", 16 Aug 2023](https://blog.chromium.org/2023/08/towards-https-by-default.html)); the likely reason it won here (not verified) is that this test build of Chrome only enforces its built-in preload list when the build is recent. Either way, no request went out over http. On the **second** visit the reason was `HSTS`: Chrome had learnt it from the first answer's `strict-transport-security` header (section 8).

## 2. DNS: finding the address

On the internet, data reaches a machine by its **address**, not its name: the **IP address** (Internet Protocol address). Turning the name into the address is the job of **DNS**, the **Domain Name System**: the internet's contact list ([RFC 1034](https://www.rfc-editor.org/rfc/rfc1034)).

### The memories first

1. **Chrome's own cache**, a memory of addresses it found recently (you can see and clear it at `chrome://net-internals/#dns`).
2. **The operating system's cache** (Windows or macOS): it keeps a similar memory (`ipconfig /displaydns` on Windows).
3. **The resolver**: a server that finds the address for you, usually your **ISP's** (Internet Service Provider, such as Jio or Airtel). The WiFi router told your laptop its address ([RFC 2132 §3.8](https://www.rfc-editor.org/rfc/rfc2132#section-3.8)).

### The full walk, only when nobody remembers

If the resolver does not know either, it asks from the top ([RFC 1034 §5.3.3](https://www.rfc-editor.org/rfc/rfc1034#section-5.3.3)):

1. **A root server** (`a.root-servers.net` to `m.root-servers.net`). It does not keep every name; it only says: names ending in .com are listed with **the .com servers**.
2. **The .com servers** (run by Verisign): "instagram.com? Ask **Instagram's own name servers**", `a.ns.instagram.com` to `d.ns.instagram.com`. A **name server** is a server that keeps the addresses for a domain's names.
3. **Instagram's name server** (run by Meta) gives the final address.

![DNS: the memories first](diagrams/03-dns.svg)

### TTL: how long to remember

This walk happens only now and then, because **every answer comes with a TTL**, a **Time To Live**: how long it may be remembered ([RFC 1035 §3.2.1](https://www.rfc-editor.org/rfc/rfc1035#section-3.2.1)). Real rows from `dig` on 28 Nov 2026:

| Row | TTL | In plain words |
|---|---|---|
| `com.  NS` (the list of .com servers) | 172,800 s | **2 days** |
| `instagram.com.  A` (Instagram's address) | 60 s | **60 seconds** |

Why only 60 seconds? So that **Meta**, Instagram's company, can choose **every minute** which server to hand you. In those same minutes, four lookups gave four different servers; three of their names were `...-maa3.fbcdn.net`, `...-maa5.fbcdn.net` and `...-hyd1.fbcdn.net` (MAA and HYD are the airport codes of **Chennai** and **Hyderabad**). Using DNS this way to spread users over servers is called **DNS load balancing**.

**This time** Chrome got its answer from the resolver's memory in **5 ms** (4.7). One second has 1,000 milliseconds; a blink takes about 100-150 ms ([Wikipedia, Blinking](https://en.wikipedia.org/wiki/Blinking)). So DNS finished faster than a blink.

**Recap.** Chrome's and the laptop's memory, then the resolver, and only if needed the root server, the .com servers and Instagram's name server. Most of the time the answer comes from some memory, in a few milliseconds.

> **Beyond the video: the walk, timed.** We asked every server ourselves with `dig +norec` (28 Nov 2026, 10:18 AM). The nearest root servers answered in **5 ms** (e and f; the slowest 264 ms), the nearest .com server in **25 ms**, and Instagram's fastest name server in **4 ms**. Root and .com servers are each copied in many places (anycast, Ep 3), which is why some answer so fast. Two more real details: `www.instagram.com` is a **CNAME** (an alias, TTL 3,600 s) for `z-p42-instagram.c10r.instagram.com`, whose address again has a 60 s TTL; and `instagram.com` publishes a DNS **HTTPS record** (type 65) that says "I speak `h2` and `h3`". That record is why a brand-new Chrome went straight to HTTP/3 when QUIC was allowed, without first learning it from an `alt-svc` header (Ep 7).

## 3. Connect: TCP on port 443

The address is known. But on the internet data does not travel in one piece: it goes in small pieces called **packets**. On the way a packet can be **lost**, or packets can arrive **out of order**.

So first a **TCP** connection is made: **Transmission Control Protocol**. TCP numbers the packets, has lost ones sent again, and puts everything back in order: a "reliable, in-order, byte-stream service" ([RFC 9293 §2.2](https://www.rfc-editor.org/rfc/rfc9293#section-2.2)).

**Port 443.** The connection is made to **port 443**. A port says **which program** on that server should get the data. Think of the building's address (the IP address) and the **flat number** (the port): the https program lives at flat **443** ([RFC 9110 §4.2.2](https://www.rfc-editor.org/rfc/rfc9110#section-4.2.2)).

**The TCP handshake** ([RFC 9293 §3.5](https://www.rfc-editor.org/rfc/rfc9293#section-3.5)):

1. The laptop sends the first packet, **SYN** (Synchronize): "I want to connect."
2. The server answers **SYN-ACK**. ACK = **Acknowledgement**, "got it", so SYN-ACK means "got it, yes, come."
3. The laptop sends **ACK**: "OK."

These three messages are the **TCP handshake**. It takes one **round trip** (from the laptop to the server and back): here **40 ms** (40.2).

**The road.** The SYN left the home WiFi router, crossed the ISP's network and Meta's network, and reached an Instagram server in **Chennai**: the server's name was `instagram-p426-shv-01-maa5.fbcdn.net` (MAA = Chennai's airport code; read on 7 Dec 2026).

![TCP: three messages on port 443](diagrams/04-tcp.svg)

**So far:** DNS gave the address in 5 ms, and the TCP connection on port 443 took 40.

> **Beyond the video: no NAT on this road, and the curl cross-check.** This load went over **IPv6**, where the home router does no NAT (Network Address Translation, Ep 2). Over IPv4, `curl` from the same Mac gave the same picture: the TCP handshake took about 41 ms on its own, and `ping` to an Instagram server gave 41.0 / 42.1 / 45.4 ms (min / average / max). A round trip of about 40 ms is simply the time light in fibre and the routers on the way need for the trip to the server and back.

## 4. Lock, part 1: a key that is never sent

On this connection everything would still travel as **plain text**. So comes a second handshake: **TLS**, **Transport Layer Security**, which puts a **lock** on the connection ([RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)).

**Lock = encryption**: scrambling data with a **secret number** so that nobody can read it without that number.

**A tiny example (EXAMPLE).** Say the secret number is **3**: move every letter 3 places ahead in the alphabet. "HI" becomes "KL". Whoever knows the 3 moves each letter 3 back and reads "HI" again. This secret number is called the **key**. Real keys are very large numbers (AES keys are 128, 192 or 256 bits, [NIST FIPS 197](https://csrc.nist.gov/pubs/fips/197/final)), and the scrambling is far harder than a shift.

![Encryption with a key](diagrams/05-a-key.svg)

**The problem.** Chrome and Instagram both need **the same key**. If one side sends it, the key goes over the same road where anyone can read it.

### The key share, with small numbers

So **TLS never sends the key**: both sides **build it together**. With small numbers (EXAMPLE; the real maths is in the box below):

1. Two numbers are fixed in advance and known to all: **2** and **13**. Anyone on the road may see them.
2. Chrome picks a secret number it will tell no one: **4**. It is not the key, just Chrome's own secret.
3. Chrome takes **2 to the power 4**: 2 × 2 × 2 × 2 = **16**.
4. It divides 16 by 13 and keeps only the **remainder**, what is left after dividing: 13 goes into 16 once, and **3** is left.
5. Chrome sends that **3** to Instagram. This is its **key share**.
6. Instagram's secret is **5**. 2 to the power 5 = 32; 32 ÷ 13 leaves **6**. Instagram sends its key share, **6**, to Chrome.
7. Now each side takes **the other's key share to the power of its own secret**, then the remainder after 13:
   - Chrome got 6: 6⁴ = 1,296 = 99 × 13 + **9**.
   - Instagram got 3: 3⁵ = 243 = 18 × 13 + **9**.
8. Both now hold the **same number, 9**: that is their key.

| | Chrome | On the road (anyone can see) | Instagram |
|---|---|---|---|
| public | 2, 13 | 2, 13 | 2, 13 |
| secret | **4** | (never) | **5** |
| key share | 2⁴ = 16 → remainder **3** | 3 → and ← 6 | 2⁵ = 32 → remainder **6** |
| key | 6⁴ = 1,296 → remainder **9** | (never) | 3⁵ = 243 → remainder **9** |

Someone on the road saw 2, 13, 3 and 6. The secrets 4 and 5 never travelled, and without one of them 9 cannot be made.

![The key share with small numbers](diagrams/06-key-share.svg)

**With such small numbers**, though, the watcher simply tries every power of 2: 2¹ → 2, 2² → 4, 2³ → 8, 2⁴ → 16 → **3**. Found: 4. In **real TLS** the secret is a number of about **77 digits**, and the maths is the same idea, only **on a curve** (X25519, [RFC 7748 §6.1](https://www.rfc-editor.org/rfc/rfc7748#section-6.1)). To find a number that big by trying, all the world's computers together would need far more than crores of years.

**Recap.** Only the key shares travelled, never the secrets. Each side made the key on its own, and both made the same one: it was **never sent**. In TLS terms, the ClientHello and ServerHello each carry "a set of Diffie-Hellman key shares" ([RFC 8446 §4.2.8](https://www.rfc-editor.org/rfc/rfc8446#section-4.2.8)); Ep 8 showed the same idea with Holi colours.

> **Beyond the video: from the small numbers to the real ones.** The small-number method is **Diffie-Hellman** (Whitfield Diffie and Martin Hellman, 1976): 2 is the base, 13 the "modulus", 4 and 5 the private keys, 3 and 6 the public keys. X25519 does the same on an elliptic curve: an X25519 private key is a number around 2²⁵⁴ (77 decimal digits, [RFC 7748 §5](https://www.rfc-editor.org/rfc/rfc7748#section-5)), and the best known attack needs about 2¹²⁵ steps. Two real details: the shared result is not used as the key directly, but fed through a key formula (HKDF) that makes separate keys for each direction ([RFC 8446 §7.1](https://www.rfc-editor.org/rfc/rfc8446#section-7.1)); and our load's real key exchange was `X25519MLKEM768`: X25519 plus ML-KEM-768, a part meant to hold against future quantum computers (Ep 8). The data itself was locked with AES-128-GCM.

## 5. Lock, part 2: who is on the other side?

**How does Chrome know the 6 came from Instagram?** Say an attacker sits on the road (EXAMPLE). He says "I'm Instagram" and sends his own key share, 7. Chrome would then build its key **with the attacker**, who could read everything. This is a **man-in-the-middle** attack ([RFC 8446 Appendix E.1](https://www.rfc-editor.org/rfc/rfc8446#appendix-E.1)).

![Who sent the 6?](diagrams/07-attacker.svg)

### The certificate: a digital Aadhaar card

So Instagram also sends its **certificate**, its digital Aadhaar card. Read with `openssl` on 7 Dec 2026:

| Field | Value |
|---|---|
| Name | `*.instagram.com`; its list of names (SAN, Subject Alternative Name) also has `instagram.com` |
| Owner | Meta Platforms, Inc. |
| Issued by | DigiCert (`DigiCert Global G2 TLS RSA SHA256 2020 CA1`) |
| Valid | 15 Sep → 14 Dec 2026 (it is replaced long before you read this) |
| Public key | in the certificate, for everyone |

The `*` stands for exactly **one** label, so `*.instagram.com` covers `www.instagram.com` but not the bare `instagram.com`; that is why `instagram.com` is listed on its own ([RFC 9525 §6.3](https://www.rfc-editor.org/rfc/rfc9525#section-6.3)).

Companies like DigiCert are **Certificate Authorities** (CA). The government issues Aadhaar; a CA issues certificates, **after checking** that whoever asks really controls `instagram.com` ([CA/Browser Forum Baseline Requirements §3.2.2.4](https://github.com/cabforum/servercert/blob/main/docs/BR.md)).

### The private key: the phone that gets the OTP

But the certificate is **sent to every browser** in every handshake ([RFC 8446 §4.4.2](https://www.rfc-editor.org/rfc/rfc8446#section-4.4.2)), so anyone can keep a copy: like a **photocopy of your Aadhaar**.

At the bank you still prove the card is yours, because the **OTP** (One Time Password) comes only to **your phone**. The server's phone is its **private key**: a secret number that lives only on Instagram's servers and never leaves them.

### The digital signature: a company stamp

Using the private key is like giving the OTP: the server **signs**. Picture a company putting its **stamp** on a letter.

- Instagram's server makes the sign with its **private key** over **all the handshake messages so far**: "A signature over the entire handshake using the private key corresponding to the public key in the Certificate message" ([RFC 8446 §4.4.3](https://www.rfc-editor.org/rfc/rfc8446#section-4.4.3)). In TLS this message is called **CertificateVerify**.
- This is a **digital signature**: only the private key can make it.

**How does Chrome check it?** With the **public key**: the private key's partner number, printed on the certificate for everyone ([RFC 5280 §4.1.2.7](https://www.rfc-editor.org/rfc/rfc5280#section-4.1.2.7)). It is like a **sample of the company's stamp** that everyone holds: anyone can compare a stamp with it, and the maths is such that the public key **cannot make a new sign**.

**The check, step by step:** Chrome takes Instagram's public key from the certificate → checks the sign on the messages with it → **match**. So the sign really was made with Instagram's private key.

![The certificate says who; the signature proves it](diagrams/08-certificate-signature.svg)

| | Private key | Public key |
|---|---|---|
| Who has it | only Instagram's servers | everyone (it is on the certificate) |
| Picture | the phone that gets the OTP; the company's stamp | the stamp's sample |
| Does | **makes** the signature | **checks** the signature, cannot make one |
| Makes the data key? | no | no: the data key comes from the key shares (section 4) |

### Three attacks that fail

1. **The attacker copies the certificate.** He has the card, not the private key, so he **cannot make the signature**, and Chrome **closes the connection** ("If the verification fails, the receiver MUST terminate the handshake", RFC 8446 §4.4.3).
2. **He replays yesterday's sign** (EXAMPLE), recorded from an earlier connection. But Chrome sends a **new random number** on every connection, one never used before ("32 bytes generated by a secure random number generator", [RFC 8446 §4.1.2](https://www.rfc-editor.org/rfc/rfc8446#section-4.1.2)), and it is part of the signed messages. So the old sign does not match today: like an old OTP.
3. **He makes his own certificate** for instagram.com, with his own public key. There is a second sign to pass: **DigiCert's own sign on the certificate**, added when DigiCert issued it ([RFC 5280 §4.1.1.3](https://www.rfc-editor.org/rfc/rfc5280#section-4.1.1.3)). Chrome has a **list of trusted companies** with DigiCert's public key in it, and checks the certificate's sign with that. DigiCert would never issue an instagram.com certificate to him, so the check fails and Chrome stops the page: **"Your connection is not private"** (Chrome's real heading, [Chromium strings](https://chromium.googlesource.com/chromium/src/+/main/components/security_interstitials_strings.grdp)).

![Three attacks that fail](diagrams/09-three-attacks.svg)

(Simplified: Instagram's certificate is signed by a DigiCert **intermediate**, `DigiCert Global G2 TLS RSA SHA256 2020 CA1`, which is signed by the **root** `DigiCert Global Root G2`, and that root is the one in the list ([RFC 5280 §6.1](https://www.rfc-editor.org/rfc/rfc5280#section-6.1)). Ep 8 walks the whole chain.)

### TLS in one round trip

**Recap.** Chrome sent its key share; Instagram answered with **its key share, its certificate and its signature, all together**. The key shares made the secret key; the certificate and the signature showed that it really is Instagram. In TLS 1.3, the version in use today, all of it takes **one round trip**: **43 ms** (42.5) in our load ([RFC 8446 §2](https://www.rfc-editor.org/rfc/rfc8446#section-2)).

![TLS 1.3 in one round trip](diagrams/10-tls-round-trip.svg)

> **Beyond the video: what else the handshake checks.** Chrome also checks that the certificate's **name** matches the site and that today is inside its **dates**; a failure on either gives the same warning. Both sides then send **Finished**, a check number over every handshake message, so a message changed on the way (say, a removed option) is caught ([RFC 8446 §4.4.4](https://www.rfc-editor.org/rfc/rfc8446#section-4.4.4)). In Ep 8's capture Instagram's server signed with RSA (`RSASSA-PSS`); that signature maths is different from the key-share maths above, but it rests on the same idea of a private and a public key.

## 6. A shortcut: HTTP/3 on QUIC

Instagram also speaks **HTTP/3**, the newest version of HTTP ([RFC 9114](https://www.rfc-editor.org/rfc/rfc9114)); its answers carry `alt-svc: h3=":443"`. HTTP/3 runs on **QUIC** (a name, said "quick") instead of TCP: a newer way to make a connection, in which **TCP's and TLS's work happen together** ("a combined cryptographic and transport handshake", [RFC 9000 §7](https://www.rfc-editor.org/rfc/rfc9000#section-7)).

QUIC's **first message** carries both the "let's connect" and the **key share**. So instead of TCP's round trip plus TLS's round trip, **one** round trip. In our test the connection was ready in **43 ms instead of 83** (QUIC 42.1-44.2 ms in runs 1-4; TCP + TLS 82.7 ms in run 7).

![TCP + TLS vs QUIC](diagrams/11-tcp-tls-vs-quic.svg)

The rest of the timings here have HTTP/3 off, so that TCP and TLS show up as separate steps.

> **Beyond the video: connection reuse and 0-RTT.** The fastest handshake is the one you skip.
>
> - **Connection reuse.** Once a connection is open, later requests ride on it. In our load the request for `www.instagram.com` went on the **same** connection that was opened for `instagram.com` (Chrome logged `connectionReused: true`): HTTP/2 lets a connection serve another host name when the server is the same and its certificate covers that name ([RFC 9113 §9.1.1](https://www.rfc-editor.org/rfc/rfc9113#section-9.1.1)). Browsers also keep idle connections open for a while, which is why the second visit in question 3 needs no handshake at all.
> - **0-RTT.** A client that has talked to the server before can keep a resumption secret (a pre-shared key, PSK) and send its request in its **very first** flight, as "early data" ([RFC 8446 §2.3](https://www.rfc-editor.org/rfc/rfc8446#section-2.3)). Over QUIC that means no waiting at all before the request ([RFC 9001 §4.6](https://www.rfc-editor.org/rfc/rfc9001#section-4.6)); over TCP the TCP round trip is still paid. The catch: an attacker can **replay** early data, so it must only carry requests that are safe to repeat, such as a GET, never a payment; servers can answer `425 Too Early` ([RFC 8470](https://www.rfc-editor.org/rfc/rfc8470)).

## 7. The request and its wrappers

Only now does the **first HTTP request** go out ([RFC 9110 §9.3.1](https://www.rfc-editor.org/rfc/rfc9110#section-9.3.1)):

```http
GET /virat.kohli
Host: instagram.com
Cookie: sessionid=8f3a...c21
```

- `GET /virat.kohli` means "give me this page".
- Below it come a few notes called **headers**. `Host: instagram.com` says which website ([RFC 9110 §7.2](https://www.rfc-editor.org/rfc/rfc9110#section-7.2)).
- **If you are logged in**, Instagram had Chrome keep a small slip at login: a **cookie**. On it is a long random code, the **session ID**, and Chrome sends it with every request in the `Cookie` header, so Instagram knows it is you ([RFC 6265 §3](https://www.rfc-editor.org/rfc/rfc6265#section-3)). The value shown is an EXAMPLE; our measured load was logged out, so it sent no session cookie.

(On HTTP/2, which this load used, the first line is sent as separate fields, `:method GET` and `:path /virat.kohli`, and Host as `:authority`; the meaning is the same.)

**The wrappers.** Think of the request as a **letter**: the GET line and the headers are its top lines.

1. The letter is first shut inside **TLS's lock**.
2. That goes into a **box** whose label says **Instagram's IP address and port 443**: the work of TCP and IP.
3. **Routers**, the machines on the way that pass packets on, read only the address on the label. Nobody can read the letter inside the lock.

Inside out: the **HTTP letter**, the **TLS lock** around it, the **TCP/IP box** outside. Wrappers one inside another are called **layers** (Ep 9).

![The request travels wrapped](diagrams/12-wrappers.svg)

## 8. Inside Meta, and the two answers

### The road inside Meta

The Chennai server does not build the page itself. It is Meta's **edge server**: a server placed near the users (a **PoP**, Point of Presence). The TCP and TLS handshakes only go **this far**, which is why each took only about **40 ms**.

From there the request travels on **Meta's own network** to a big **data center** with thousands of servers. There it first meets **load balancers**: servers that spread incoming requests over many servers. They hand the request to one **app server**, the server that **builds your page**. Meta describes exactly this path: "proxies at an Edge PoP (point-of-presence) terminate user connections and forward the request to the upstream data centre", where "proxies at data centres forward the requests to the corresponding application servers" ([APNIC Blog, Usama Naseer, 29 Mar 2021](https://blog.apnic.net/2021/03/29/how-facebook-achieves-disruption-free-updates-with-zero-downtime/); [Naseer et al., SIGCOMM 2020](https://dl.acm.org/doi/10.1145/3387514.3405885)).

**The request's road:** Chrome → the Chennai edge server → Meta's data center → load balancer → app server.

![Where the request goes inside Meta](diagrams/13-inside-meta.svg)

### Answer 1: 301, go to www

Every answer starts with a line holding a 3-digit number, the **status code**: what happened to the request ([RFC 9110 §15](https://www.rfc-editor.org/rfc/rfc9110#section-15)). Instagram's **first** answer was not the page (real, `curl`, 28 Nov 2026):

```http
HTTP/2 301
location: https://www.instagram.com/virat.kohli
content-length: 0
```

**301 = Moved Permanently**, a **redirect**: "this page lives at `www.instagram.com`, for good" ([RFC 9110 §15.4.2](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.2)). It arrived at 341 ms. Chrome sent the `www` request at 355 ms on **the same connection**: same server, and the certificate is valid for both names, so **no new handshake**.

### Answer 2: 200, here is the page

```http
HTTP/2 200
content-encoding: zstd
cache-control: private, no-cache, no-store, must-revalidate
strict-transport-security: max-age=31536000; preload; includeSubDomains
content-type: text/html; charset="utf-8"
```

- **200 OK**: "here is the page".
- `no-store`: **keep no copy** of this page ([RFC 9111 §5.2.2.5](https://www.rfc-editor.org/rfc/rfc9111#section-5.2.2.5)). Your profile page is personal and changes all the time.
- `strict-transport-security`: the same **HSTS** rule as in section 1, sent as a header: https only for the next **31,536,000 s = 365 days** ([RFC 6797 §6.1.1](https://www.rfc-editor.org/rfc/rfc6797#section-6.1.1)).
- (Two `set-cookie` lines and other headers are left out here; cookie values are cut.)

After the headers comes the page's **HTML**, **HyperText Markup Language**: the code the page is built from ([MDN](https://developer.mozilla.org/en-US/docs/Web/HTML)). It was **806 KB** (kilobytes; 806,072 bytes). But Instagram **compresses** it like a zip file (`content-encoding: zstd`), so only **133 KB** (133,496 bytes) travelled: about one sixth.

![The two answers](diagrams/14-two-answers.svg)

**So far:** Chrome asked for the page, the Chennai edge sent the request on to a data center, the page was built there, and about 133 KB of HTML came back.

## 9. Drawing the page: DOM, CSSOM, layout, paint

The browser does **not wait** for the whole HTML: "Once the browser receives the first chunk of data, it can begin parsing" ([MDN, How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work)). This drawing work is called the **critical rendering path** ([MDN](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path)).

1. **DOM.** From the HTML it builds a tree, the **DOM**, **Document Object Model**: every part of the page is a box, with boxes inside boxes. On Virat's profile: the biggest box is the page; inside it, at the top, the profile header box with the photo, the name and the Follow button; below, the posts grid, with a box for each post.
2. **More files.** While reading, the browser finds the addresses of two more kinds of files:
   - **CSS**, **Cascading Style Sheets**: the page's design, such as which text is bold and the Follow button's colour;
   - **JavaScript** (JS): the code that runs the page, such as what happens when you tap Follow;
   - and the photos' addresses. All these requests go out side by side: **more than 60** for the whole page (76 in our load: 45 found in the HTML, 28 made later by JavaScript, 3 others).
3. **CSSOM.** From the CSS comes a second tree, the **CSSOM**, **CSS Object Model**: each box's colour, size and font. Until the CSS arrives the browser **draws nothing**; otherwise you would first see the page without its design. This is called **render-blocking** ("CSS is render blocking", MDN).
4. **Render tree.** DOM + CSSOM = the **render tree**: everything that is shown, with its style. Things that are not shown, such as a hidden menu, are left out ("The render tree only captures visible content", MDN).
5. **Layout.** The browser measures every box: where on the screen, and how big. For example, three photos in each row of the posts grid.
6. **Paint.** Last, every pixel gets its colour.

**From Enter to the first paint: 1.06 s** (1,064 ms). This moment is called **First Contentful Paint** (FCP, [web.dev](https://web.dev/articles/fcp)).

![From HTML to pixels](diagrams/15-render.svg)

**Recap.** HTML → DOM; CSS → CSSOM; both → render tree; then layout and paint.

> **Beyond the video: the preload scanner, scripts and the paint after the first.**
>
> - **The preload scanner.** While the main parser builds the DOM, a second, lighter parser runs ahead through the HTML that has arrived and **requests important files early**: CSS, JavaScript, fonts, images ([MDN, How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work); [web.dev, Don't fight the browser preload scanner](https://web.dev/articles/preload-scanner)). In our load the first photo requests had already left before the last bytes of the HTML arrived. Files that only JavaScript asks for later (the 28 above) cannot be found this way, which is one reason pages list key files in the HTML itself (`<link rel="preload">`).
> - **Scripts block too, unless told not to.** A plain `<script src>` stops the parser until it is fetched and run. `defer` fetches it in parallel and runs it after the document is parsed; `async` runs it as soon as it arrives ([MDN, `<script>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/script)).
> - **First paint is not the end.** The biggest element on the screen (on this page, a post image) appeared later: **Largest Contentful Paint** was 1.45 s in our load, and the browser's load event came at 1,334 ms ([web.dev, LCP](https://web.dev/articles/lcp)).

## 10. Where the second goes

Put the whole second on one line (run 7, ms after Enter):

| Step | Took | Ends at |
|---|---|---|
| https decision (inside Chrome) | ~0 | 0 |
| DNS (from the resolver's memory) | 4.7 | 4.7 |
| TCP handshake | 40.2 | 44.9 |
| TLS handshake | 42.5 | **87.4: connected** |
| the 301 redirect (request → answer) | 253 | 341 |
| request for `www` sent, on the same connection | | 355 |
| **waiting for the first byte** (TTFB) | **301** | 656 |
| **HTML download** | **346** | 1,002 |
| parsing, CSS, render tree, layout, paint | 62 | **1,064: first paint** |

![Where the second goes, to scale](diagrams/16-where-the-second-goes.svg)

- **DNS + TCP + TLS: 5 + 40 + 43 ≈ 88 ms** (87.4): **under 10 %** of the second (8.2 %). Not the handshakes.
- **The biggest part is the page coming from Instagram**: from sending the request to the whole HTML, **about 650 ms** (1,001.9 − 354.9 = 647 ms, **61 %**).
- **The first byte**, the start of the answer, came **about 300 ms** (300.9) after the request. The **round trip** is only 40 ms, so **about 260 ms** went **inside Instagram**: from the edge to the data center, and building your page. (Time To First Byte, TTFB, "includes 1 round trip of latency and the time the server took to prepare the response", [Chrome DevTools Network reference](https://developer.chrome.com/docs/devtools/network/reference).)
- Then the **whole HTML** took **346 ms** to arrive.
- And **253 ms** went into the **301**, only because `www` was not typed.

**See these bars yourself:** in Chrome open **DevTools** (Developer Tools), go to the **Network** tab, click the page's request, and open the **Timing** tab. It shows DNS Lookup, Initial connection, SSL (the TLS part), Waiting for server response (TTFB) and Content Download.

**In short:** after Enter: https, DNS, TCP, TLS, then the HTTP request, the server, the response, and render. Every episode of Module 1 is in that one Enter: IP addresses (Ep 1), subnets and NAT (Ep 2), DNS (Ep 3), TCP (Ep 4), HTTP (Ep 5), status codes and cookies (Ep 6), HTTP versions (Ep 7), HTTPS (Ep 8) and layers (Ep 9).

> **Beyond the video: why 346 ms for 133 KB?** A new TCP connection does not send at full speed at once: it starts with a small **congestion window** and doubles it every round trip while nothing is lost ("slow start", [RFC 5681 §3.1](https://www.rfc-editor.org/rfc/rfc5681#section-3.1)). Instagram's header reported pieces of 1,380 bytes; with a starting window of 10 pieces (13,800 bytes; [RFC 6928](https://www.rfc-editor.org/rfc/rfc6928) allows 10), 133,496 bytes need 4 flights (13,800 + 27,600 + 55,200 + more), about 3 extra round trips, about **120 ms** at 40 ms each. That is only about a third of the 346 ms: the rest is the server still sending the page as it builds it. So slow start is a part of the download, not its main reason.

## 11. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Common topic**: it appears on many interview preparation lists.
- **Our question**: written by us to test the idea.

The first three are the video's interview round. Try each one before you read the answer.

### From the video

**1. What happens when you hit a URL like google.com in the browser?**

*Reported · BrowserStack · SDE 2 (Software Development Engineer 2) · Round 1 · LeetCode Discuss, posted 21 May 2025.* The candidate was asked what happens when you hit a URL like google.com in the browser. [The post](https://leetcode.com/discuss/post/6767900/browserstack-interview-experience-sde-2-ahnuu/). The same question, with amazon.com, came up in an **Amazon** System Development Engineer on-campus interview (Oct 2022, round 3; LeetCode Discuss, posted 21 Mar 2023): "What happens when we type amazon.com in the URL?" [The post](https://leetcode.com/discuss/post/3324914/system-development-engineer-amazon-on-ca-7pg5/)

In order, with our measured numbers:

1. **Address or search**: a known ending (.com), so an address.
2. **https**: the HSTS list (or Chrome's https upgrade); nothing goes out over http.
3. **DNS**: Chrome's cache, the OS cache, the resolver; if nobody remembers, root server → .com servers → Google's name server. TTLs decide how long answers are kept (5 ms from a cache in our load).
4. **TCP** handshake on **port 443**: SYN, SYN-ACK, ACK, one round trip (40 ms).
5. **TLS 1.3** handshake, one round trip (43 ms): **key shares** make a secret key that is never sent; the **certificate** (signed by a CA, checked up to a trusted root) and the **signature** made with the private key prove it really is Google.
6. With **HTTP/3**, QUIC does steps 4 and 5 together in one round trip.
7. **GET** with the headers and **cookies**, wrapped in TLS, TCP and IP.
8. The server side: edge → data center → load balancer → app server; maybe a **redirect** first; then **200** with the HTML.
9. The browser: **DOM, CSSOM** (CSS is render-blocking), more requests for CSS, JS and images, **render tree, layout, paint**.

A strong answer adds **where the time goes** (the handshakes were under 10 %; the server's answer was 61 %) and what is **cached** on a second visit (question 3).

**2. The page is slow. Where do you look first?**

*Our question* (a follow-up to question 1).

**Measure first.** Open DevTools' Timing tab (or the Network waterfall) and start with the **longest bar**:

| Longest bar | Fix |
|---|---|
| **waiting for the server** (TTFB) | **caching**: keep data that is needed again and again ready in memory, so the page is not built from scratch every time; faster queries |
| files coming **from far away** | a **CDN** (Content Delivery Network): copies of the files on edge servers near the users ([MDN, CDN](https://developer.mozilla.org/en-US/docs/Glossary/CDN)) |
| a **redirect** | link the final address directly ([Lighthouse, Avoid multiple page redirects](https://developer.chrome.com/docs/lighthouse/performance/redirects)) |
| long **handshakes** | HTTP/3, a nearer edge server, reused connections |
| a late **first paint** | fewer and smaller CSS and JavaScript files; `defer` or `async` on scripts |

In our load the waiting bar (301 ms, about 260 of it inside Instagram) and the download (346 ms) were the big ones; the 301 redirect (253 ms) was the cheapest to remove.

**3. You open the same profile again within a minute. Which steps are skipped, and which still happen?**

*Our question* (from this episode's own measurement: the same browser, 48 s after the first visit).

- **https**: straight from Chrome's HSTS rule (learnt from the first answer's header), 0.1 ms inside Chrome.
- **The 301**: from Chrome's **cache**, in 0.2 ms, because a 301 is permanent and may be cached ([RFC 9110 §15.4.2](https://www.rfc-editor.org/rfc/rfc9110#section-15.4.2): "heuristically cacheable").
- **DNS, TCP and TLS**: skipped. The connection is still open and is reused.
- **The photos**: from Chrome's cache too. Photos that took **more than 50 ms** on the first visit (50.9-160.8 ms) came in **under 4 ms**.
- **Still happens: the HTML.** The server builds it again, because it said `no-store`. The first byte came at 320 ms.

Result: the first paint came at **0.6 s instead of 1.06 s** (604 ms vs 1,064 ms): a little more than half the time (57 %).

![The second visit](diagrams/17-second-visit.svg)

### More practice

**4. Why does Instagram give its address a TTL of only 60 seconds, while .com's list lives 2 days?** *Our question.* A short TTL lets Meta change which server each user gets every minute (DNS load balancing, moving users away from a busy or broken site). The .com server list hardly ever changes, so caching it for 2 days saves almost every root and .com query. The cost of a short TTL: more DNS queries reach Instagram's name servers.

**5. How can two sides agree on a key over a road where everyone listens?** *Common topic.* With Diffie-Hellman: public 2 and 13; secrets 4 and 5; key shares 2⁴ mod 13 = 3 and 2⁵ mod 13 = 6 cross the road; each side computes the other's share to the power of its own secret, mod 13: 6⁴ mod 13 = 3⁵ mod 13 = 9. The secrets never travel. Real TLS 1.3 uses X25519, where the secret is about 77 digits, so it cannot be found by trying.

**6. What stops a man-in-the-middle in HTTPS?** *Common topic.* The certificate and the signature. The attacker can copy the certificate but cannot sign the handshake without the private key; an old signature fails because Chrome's random number changes every connection; a self-made certificate has no trusted CA's signature, so Chrome shows "Your connection is not private".

**7. What is the critical rendering path? What is render-blocking?** *Common topic.* The steps from bytes to pixels: HTML → DOM, CSS → CSSOM, render tree, layout, paint. CSS is render-blocking: the browser waits for it before painting, to avoid a page without its design. Plain scripts block the parser; `defer` and `async` stop that.

**8. What is TTFB, and what does it include?** *Common topic.* Time To First Byte: from sending the request to the first byte of the answer. It includes one network round trip plus the server's time to prepare the answer. Ours was 301 ms: 40 on the network, about 260 inside Instagram.

**9. Why is a 301 cached by the browser but a 302 usually not?** *Common topic.* 301 means "moved permanently", so RFC 9110 lets it be cached by default (heuristically cacheable); a 302 is temporary ("found"), so it is cached only if headers say so. That is why our second visit got the 301 from Chrome's cache in 0.2 ms.

**10. Why did HTTP/3 save 40 ms?** *Common topic.* TCP needs one round trip and then TLS 1.3 needs one more. QUIC puts the connection setup and the TLS key share in the same first messages, so the connection is ready after one round trip: 43 ms instead of 83. With 0-RTT a returning client can even send its request in the very first flight.

## 12. Try it yourself

1. **Time every step with curl.**

```bash
F='dns        %{time_namelookup}\ntcp done   %{time_connect}\ntls done   %{time_appconnect}\n'
F+='first byte %{time_starttransfer}\ntotal      %{time_total}\n'
curl -s -o /dev/null -w "$F" https://www.instagram.com/virat.kohli/
```

   The times are in seconds **from the start**, so TCP's own share is `tcp done − dns`, and TLS's is `tls done − tcp done`. On 28 Nov 2026 over IPv4: DNS 2-6 ms (from the OS cache), TCP about 41 ms, TLS about 45-49 ms, the first byte about 330 ms after TLS. Run it 3 times: the first run is often slower.

2. **Walk DNS yourself, and see the TTLs.**

```bash
dig +trace +nodnssec www.instagram.com A
dig instagram.com A
```

   The first command asks the root servers, then the .com servers, then `a.ns ... d.ns.instagram.com`, and prints the time each took. In the second, the number after the name is the TTL left: 60 or less.

3. **The key share with small numbers, in Python** (no network needed):

```python
g, p = 2, 13                      # public: fixed in advance, anyone may see them
a, b = 4, 5                       # secrets: Chrome's and Instagram's, never sent

A = pow(g, a, p)                  # Chrome's key share:    2**4 = 16 -> remainder 3
B = pow(g, b, p)                  # Instagram's key share: 2**5 = 32 -> remainder 6
print("on the road:", g, p, A, B)                 # 2 13 3 6

print("Chrome's key:   ", pow(B, a, p))           # 6**4 = 1296 -> remainder 9
print("Instagram's key:", pow(A, b, p))           # 3**5 = 243  -> remainder 9

# the watcher knows g, p and A, and tries every secret: easy with small numbers
for x in range(1, p):
    if pow(g, x, p) == A:
        print("the watcher finds Chrome's secret:", x)  # 4
        break

print("digits in a real X25519 secret:", len(str(2**254)))   # 77
```

4. **A digital signature, and a replayed one.** Needs `pip install cryptography`. Ed25519 is used here for short code; Instagram's certificate uses RSA, with the same idea.

```python
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.exceptions import InvalidSignature

private_key = Ed25519PrivateKey.generate()   # stays on the server
public_key = private_key.public_key()        # printed on the certificate

today = b"ClientHello random=7f3c... | ServerHello ... | Certificate ..."
sign = private_key.sign(today)               # only the private key can make this

public_key.verify(sign, today)               # raises an error if it does not match
print("today's sign: match")

tomorrow = today.replace(b"7f3c", b"a91e")   # a new connection: a new random number
try:
    public_key.verify(sign, tomorrow)        # the attacker replays the old sign
except InvalidSignature:
    print("old sign on new messages: no match")
```

5. **Where the second goes, from our numbers** (put in your own from DevTools):

```python
dns, tcp, tls = 4.7, 40.2, 42.5          # ms, run 7; the TCP handshake = one round trip
request, first_byte, html_done = 354.9, 655.8, 1001.9
paint = 1064                             # first paint

hs = dns + tcp + tls
whole = html_done - request
wait = first_byte - request
print(f"DNS + TCP + TLS      : {hs:.1f} ms = {hs / paint:.1%}")          # 87.4 ms = 8.2%
print(f"request -> whole HTML: {whole:.1f} ms = {whole / paint:.1%}")    # 647.0 ms = 60.8%
print(f"wait for first byte  : {wait:.1f} ms")                           # 300.9 ms
print(f"  inside Instagram   : {wait - tcp:.1f} ms")                     # 260.7 ms
print(f"HTML download        : {html_done - first_byte:.1f} ms")         # 346.1 ms
print(f"second visit         : {604 / paint:.0%} of the time")           # 57%
```

6. **DevTools Timing and the page's own clock.** Open DevTools → **Network**, tick "Disable cache", reload, click the `virat.kohli` row → **Timing**. Then, in the **Console**:

```js
const n = performance.getEntriesByType('navigation')[0];
console.table({
  waiting: n.responseStart - n.requestStart,     // the first byte (TTFB)
  download: n.responseEnd - n.responseStart,     // the rest of the HTML
});
for (const p of performance.getEntriesByType('paint'))
  console.log(p.name, Math.round(p.startTime), 'ms');   // first-contentful-paint ...
```

   If you typed `instagram.com` without `www`, the page's own DNS and connect times show 0: the connection was opened for the redirect, and a redirect from another host name is hidden from the page.

7. **The second visit.** Untick "Disable cache" and open the profile again within a minute. In the Network tab the redirect shows "(disk cache)", the photos show "(memory cache)" or "(disk cache)", and the Timing tab of the page has no DNS, connection or SSL row.

8. **See the certificate.** In Chrome, click the icon left of the address → Connection is secure → Certificate is valid. Or:

```bash
openssl s_client -connect instagram.com:443 -servername instagram.com </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
```

## 13. One-page revision

- **Press Enter**: known ending (.com) → address, not search (Chromium's address-bar rule). URL = Uniform Resource Locator: host `instagram.com` (which server) + path `/virat.kohli` (which page). HTTP = HyperText Transfer Protocol (plain text); HTTPS = HTTP Secure (encrypted). **HSTS** (HTTP Strict Transport Security) list → https, decided inside Chrome before anything is sent.
- **DNS** (Domain Name System) = contact list, name → IP address (Internet Protocol). Chrome cache → OS cache → **resolver** (ISP: Jio, Airtel) → only if needed **root → .com (Verisign) → Instagram's name servers** (`a.ns`-`d.ns.instagram.com`). **TTL** (Time To Live): `com.` NS 172,800 s = 2 days; `instagram.com` A **60 s** → Meta picks your server every minute (Chennai, Hyderabad). This load: **5 ms** from the resolver's memory.
- **TCP** (Transmission Control Protocol): packets numbered, lost ones resent, put in order. **Port 443** = the https program's flat number. **SYN** (Synchronize) → **SYN-ACK** (Acknowledgement) → **ACK**: 1 round trip, **40 ms**, to `...-maa5.fbcdn.net` (Chennai).
- **TLS** (Transport Layer Security) = the lock. Encryption = scramble with a secret number, the **key** (+3: HI → KL). The key can't be sent → **key shares**: public **2, 13**; secrets **4, 5**; shares **2⁴ mod 13 = 3**, **2⁵ mod 13 = 6**; key **6⁴ mod 13 = 3⁵ mod 13 = 9**, never sent. Small numbers can be tried; real **X25519** secrets are ~77 digits. Real group: X25519MLKEM768, data lock AES-128-GCM.
- **Who is it?** Attacker sends key share 7 ("I'm Instagram"). **Certificate** = digital Aadhaar: `*.instagram.com` + `instagram.com`, Meta Platforms, issued by **DigiCert** (CA = Certificate Authority, checks domain control). Everyone gets a copy (photocopy). **Private key** = the OTP phone (One Time Password), never leaves the servers; **signature** (CertificateVerify) = company stamp over all handshake messages; **public key** = the stamp's sample, checks, can't make.
- **Attacks that fail**: copied certificate → no signature → connection closed · replayed sign → new **random number** each time → no match · self-made certificate → no DigiCert sign (Chrome's trusted list; intermediate → DigiCert Global Root G2) → "Your connection is not private".
- **TLS 1.3**: key share + certificate + signature in one flight: **1 round trip, 43 ms**.
- **HTTP/3** on **QUIC**: TCP + TLS together → **43 ms instead of 83**. Rest of the numbers: HTTP/3 off.
- **Request**: `GET /virat.kohli`, headers (`Host: instagram.com`), **cookie** with the session ID. Letter (HTTP) → lock (TLS) → box (TCP/IP, IP + port 443); routers read only the label = **layers**.
- **Meta**: Chennai **edge server** (PoP, Point of Presence; handshakes end here) → Meta's network → **data center** → **load balancer** → **app server** (builds the page).
- **301** (Moved Permanently) → `www.instagram.com`, **253 ms** for not typing www; same connection, no new handshake. **200 OK**: `no-store` (keep no copy), `strict-transport-security: max-age=31536000` (365 days). **HTML** (HyperText Markup Language) **806 KB → 133 KB** with zstd.
- **Render**: parse as it arrives → **DOM** (Document Object Model, boxes in boxes) · **CSS** (Cascading Style Sheets) → **CSSOM** (CSS Object Model), **render-blocking** · JavaScript, photos: **60+ requests** (76) · **render tree** (visible only) → **layout** → **paint** → **First Contentful Paint 1.06 s**.
- **Where the second goes**: DNS 5 + TCP 40 + TLS 43 = **88 ms (8 %)**. Request → whole HTML **647 ms (61 %)**: first byte after **301 ms** (TTFB; 40 network + **~260 inside Instagram**) + **346 ms** download. 301: **253 ms**. DevTools → Network → request → **Timing**.
- **Second visit (48 s later)**: https (HSTS), 301 (cache, 0.2 ms), DNS/TCP/TLS (reused connection), photos (50+ ms → under 4 ms) skipped; HTML rebuilt (no-store). Paint **1.06 → 0.6 s** (57 %).
- **Slow page**: measure, fix the longest bar: server wait → caching; far files → CDN (Content Delivery Network); redirect → link the final URL; handshakes → HTTP/3, nearer edge; first paint → less CSS/JS, `defer`/`async`.
- Next: Ep 11, the start of Module 2. An app's average response time is 200 ms, yet users say it is slow: what does the average hide?

## Sources

- The address bar, URLs and HSTS: Chromium [`autocomplete_input.cc`](https://chromium.googlesource.com/chromium/src/+/main/components/omnibox/browser/autocomplete_input.cc) (read 7 Dec 2026) · [RFC 3986, URI syntax](https://www.rfc-editor.org/rfc/rfc3986) (§3) · [RFC 9110, HTTP semantics](https://www.rfc-editor.org/rfc/rfc9110) (§4.2.2, §7.2, §9.3.1, §15, §15.4.2) · [RFC 6797, HSTS](https://www.rfc-editor.org/rfc/rfc6797) (§6.1.1) · [hstspreload.org](https://hstspreload.org/?domain=instagram.com) · Chromium Blog, [Towards HTTPS by default](https://blog.chromium.org/2023/08/towards-https-by-default.html) (16 Aug 2023)
- DNS: [RFC 1034](https://www.rfc-editor.org/rfc/rfc1034) (§2, §5.3.3) · [RFC 1035](https://www.rfc-editor.org/rfc/rfc1035) (§3.2.1) · [RFC 2132 §3.8](https://www.rfc-editor.org/rfc/rfc2132#section-3.8) · Wikipedia, [Blinking](https://en.wikipedia.org/wiki/Blinking) · Wikipedia, [Chennai International Airport](https://en.wikipedia.org/wiki/Chennai_International_Airport) (MAA)
- TCP and QUIC: [RFC 9293, TCP](https://www.rfc-editor.org/rfc/rfc9293) (§2.2, §3.4, §3.5) · [RFC 5681, congestion control](https://www.rfc-editor.org/rfc/rfc5681) (§3.1) · [RFC 6928, initial window](https://www.rfc-editor.org/rfc/rfc6928) · [RFC 9000, QUIC](https://www.rfc-editor.org/rfc/rfc9000) (§7) · [RFC 9001, QUIC-TLS](https://www.rfc-editor.org/rfc/rfc9001) (§4.6) · [RFC 9114, HTTP/3](https://www.rfc-editor.org/rfc/rfc9114) · [RFC 9113, HTTP/2](https://www.rfc-editor.org/rfc/rfc9113) (§9.1.1)
- TLS, keys and certificates: [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) (§2, §2.3, §4.1.2, §4.2.8, §4.4.2-4.4.4, §7.1, Appendix E.1) · [RFC 8470, early data](https://www.rfc-editor.org/rfc/rfc8470) · [RFC 7748, X25519](https://www.rfc-editor.org/rfc/rfc7748) (§5, §6.1) · [NIST FIPS 197, AES](https://csrc.nist.gov/pubs/fips/197/final) · [RFC 5280, certificates](https://www.rfc-editor.org/rfc/rfc5280) (§4.1.1.3, §4.1.2.7, §6.1) · [RFC 9525, names in certificates](https://www.rfc-editor.org/rfc/rfc9525) (§6.3) · [CA/Browser Forum Baseline Requirements](https://github.com/cabforum/servercert/blob/main/docs/BR.md) (§3.2.2.4) · [CCADB](https://www.ccadb.org/) · Chromium [`security_interstitials_strings.grdp`](https://chromium.googlesource.com/chromium/src/+/main/components/security_interstitials_strings.grdp)
- Requests, cookies and caching: [RFC 6265, cookies](https://www.rfc-editor.org/rfc/rfc6265) (§3, §5.4) · [RFC 9111, HTTP caching](https://www.rfc-editor.org/rfc/rfc9111) (§5.2.2.5) · [RFC 1122 §1.1.3, layers](https://www.rfc-editor.org/rfc/rfc1122#section-1.1.3)
- Meta's edge and data centers: APNIC Blog, Usama Naseer, [How Facebook achieves disruption-free updates with zero downtime](https://blog.apnic.net/2021/03/29/how-facebook-achieves-disruption-free-updates-with-zero-downtime/) (29 Mar 2021) · Naseer et al., [Zero Downtime Release, SIGCOMM 2020](https://dl.acm.org/doi/10.1145/3387514.3405885)
- Rendering and performance: MDN, [How browsers work](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/How_browsers_work) · [Critical rendering path](https://developer.mozilla.org/en-US/docs/Web/Performance/Guides/Critical_rendering_path) · [HTML](https://developer.mozilla.org/en-US/docs/Web/HTML) · [`<script>`](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/script) · [CDN](https://developer.mozilla.org/en-US/docs/Glossary/CDN) · web.dev, [First Contentful Paint](https://web.dev/articles/fcp) · [Largest Contentful Paint](https://web.dev/articles/lcp) · [Don't fight the browser preload scanner](https://web.dev/articles/preload-scanner) · [Optimize resource loading](https://web.dev/learn/performance/optimize-resource-loading) · Chrome DevTools, [Network features reference](https://developer.chrome.com/docs/devtools/network/reference) · Lighthouse, [Avoid multiple page redirects](https://developer.chrome.com/docs/lighthouse/performance/redirects)
- Real measurements (a Mac on home WiFi, Sat 28 Nov 2026): seven Chrome for Testing 145.0.7632.6 loads of `instagram.com/virat.kohli` with a new profile each, logged out, timed through the Chrome DevTools Protocol and the page's Navigation / Paint Timing (runs 1-4 with HTTP/3, runs 5-7 without; run 7 at 10:28 AM IST is the one in these notes, with its second visit 48 s later) · `curl -4 -w` (10:17 AM) · `dig +trace` and `dig +norec` per server (10:18 AM) · `ping` (10:17 AM) · `curl -D -` headers (10:22 AM, cookie values cut). On 7 Dec 2026: `openssl s_client -connect instagram.com:443` (the certificate) and `dig -x` (the Chennai server's name). Server addresses are left out on purpose.
- Interview write-ups: [BrowserStack SDE 2, LeetCode Discuss](https://leetcode.com/discuss/post/6767900/browserstack-interview-experience-sde-2-ahnuu/) · [Amazon System Development Engineer, LeetCode Discuss](https://leetcode.com/discuss/post/3324914/system-development-engineer-amazon-on-ca-7pg5/)
- The +3 letter shift, the small numbers of the key share, the attacker and its key share 7, the replayed signature, the `sessionid` value and the 200 ms average are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table of 7-8 December 2026. The diagrams are drawn by `tools/diagrams_ep10.py`.
