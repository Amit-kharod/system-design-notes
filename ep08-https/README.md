# Episode 8: How HTTPS Works

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 8. The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [How HTTPS Works: TLS Handshake & Certificates](https://youtu.be/69YapK_UNQA) (public from Fri 4 Dec 2026, 8:30 PM IST)
- PDF of these notes: [ep08-https.pdf](ep08-https.pdf)
- Previous episode: [Ep 7: HTTP/1.1 vs HTTP/2 vs HTTP/3](../ep07-http-versions/README.md) · Next: [Ep 9: OSI & TCP/IP Layers](../ep09-osi-layers/README.md)

The running example: the same laptop and Chrome as before, now in a **café on its free, open WiFi** (no password), logged in to Instagram. Everything about the real connection comes from two commands run on a Mac on **Sat 28 Nov 2026, 10:13 AM IST** (OpenSSL 3.5.5, curl 8.16.0): `curl -v https://www.instagram.com/` and `openssl s_client -connect www.instagram.com:443 -servername www.instagram.com -showcerts -msg`. The speed numbers come from `openssl speed` on the same Mac (Apple M4). Things marked **EXAMPLE** are made up to explain an idea: the network name `Cafe_Free_WiFi`, the plain-HTTP Instagram request and its cookie value, the 1 MB photo, the Holi colours (a picture only) and the leaked key.

## In one minute

- **HTTPS** = HTTP Secure = **HTTP inside TLS** (Transport Layer Security), on port **443**. SSL is TLS's old name.
- **Plain HTTP can be read by everyone on the way**: the laptop at the next table on open WiFi, the café router, the ISP (Jio, Airtel). In 2010 a Firefox add-on, **Firesheep**, picked session cookies out of café WiFi and logged you in as other people.
- **TLS has three jobs**: nobody in the middle can **read** (encryption), **change** (integrity) or **pretend** to be the site (authentication, by certificate).
- **Symmetric** encryption = one key locks and opens (AES: about 10.7 GB a second on a laptop). **Asymmetric** = a public key locks, only the private key opens (RSA: nothing secret to send, but slow: a 1 MB photo takes AES 0.098 ms and RSA about 1.44 s). So HTTPS uses asymmetric **only to agree on the key and prove who the server is**, and symmetric for **all the data**.
- **TLS 1.3 never sends the key.** Both sides build it together with **Diffie-Hellman** (X25519): each keeps a secret, sends a "mix", and both end with the same secret. New secrets on every connection give **forward secrecy**: a private key leaked later cannot open old recordings.
- **The handshake** (real, with Instagram): **ClientHello** (versions, 30 cipher suites, key share; the site name goes **in clear**, SNI) → **ServerHello** (picks `TLS_CHACHA20_POLY1305_SHA256`, its key share; from here all is encrypted) → **Certificate + CertificateVerify** (the ID card and a signature only the real server can make) → **Finished** (a check number over every message). **One round trip** (45 ms measured); TLS 1.2 needed two.
- **Certificate** = name + owner + public key + validity, signed by a **CA** (Certificate Authority) after it checks you control the domain. The browser climbs the **chain** (Instagram → DigiCert intermediate → **DigiCert Global Root G2**) to a **root already in its list**.
- A **man-in-the-middle** (the café router saying "I am Instagram") cannot get a trusted certificate for instagram.com, so Chrome shows **"Your connection is not private"**. The **padlock** means "encrypted, and really this domain", **not** "a safe site": nearly all phishing sites have it too.

## 1. Café WiFi: who can read your requests

**Firesheep, 2010.** On 24 Oct 2010 Eric Butler released **Firesheep**, a small add-on for the Firefox browser, at the ToorCon 12 conference ([his post](https://codebutler.com/2010/10/24/firesheep/)). On a café's open WiFi you pressed **Start Capturing**, and a sidebar filled with the names and photos of people around you who were logged in to sites such as Facebook and Twitter. Double-click one, and you were in their account, **without their password**.

Today that does not work, because the big sites use **HTTPS** (HTTP Secure) everywhere. Facebook made HTTPS the default for all users in July 2013 ([Facebook Engineering](https://engineering.fb.com/2013/07/31/security/secure-browsing-by-default/)), and `instagram.com` is on Chrome's built-in list of HTTPS-only sites ([hstspreload.org](https://hstspreload.org/?domain=instagram.com): "preloaded").

**What can the café WiFi read on a "Not secure" site? Everything.** In plain HTTP (HyperText Transfer Protocol), every line the browser sends is plain text: the page address, the headers, the password you type. A real site that still uses plain HTTP on purpose, `neverssl.com`, captured with curl on 28 Nov 2026:

```http
GET / HTTP/1.1
Host: neverssl.com
User-Agent: curl/8.16.0
```

Anyone on the path reads exactly these bytes. Chrome marks such pages **"Not secure"** in the address bar (since Chrome 68, July 2018, [Chromium blog](https://blog.chromium.org/2018/02/a-secure-web-is-here-to-stay.html)).

**Who is on the path?**

- **On open WiFi** (no password), the WiFi itself is not encrypted: packets travel through the air, and **any laptop nearby** can pick them up. Butler wrote that on open WiFi cookies are "basically shouted through the air".
- **Even with a WiFi password**, the **café's router** and your **ISP** (Internet Service Provider: a company like Jio or Airtel) carry every packet and can read anything that is not encrypted.

![On open café WiFi, a plain HTTP request can be read at every step](diagrams/01-cafe-wifi.svg)

**Why a cookie is enough.** When you log in, the server gives your browser a **session cookie**: a random code, for example `sessionid=8f3a...c21` (EXAMPLE value). The browser sends it with **every** request. For the server, **whoever holds that code is you** ([OWASP, Session hijacking](https://owasp.org/www-community/attacks/Session_hijacking_attack)). That is what Firesheep copied. In 2010 many sites encrypted only the login page and sent everything after it, cookie included, in plain HTTP.

If Instagram went over plain HTTP (it never does today; EXAMPLE), opening your messages would send:

```http
GET /direct/inbox/ HTTP/1.1
Host: www.instagram.com
Cookie: sessionid=8f3a...c21
```

**With HTTPS**, this same request travels inside **TLS**, **Transport Layer Security** ([RFC 8446](https://www.rfc-editor.org/rfc/rfc8446)). The router, the ISP and the next table see only scrambled bytes.

## 2. The three jobs of TLS

TLS must stop the one in the middle from doing three things ([RFC 8446 §1](https://www.rfc-editor.org/rfc/rfc8446#section-1)):

| Job | Name | What it stops |
|---|---|---|
| Can't **read** | **Encryption** (confidentiality) | the WiFi, the router and the ISP see only noise |
| Can't **change** | **Integrity** | one changed byte on the way is caught, and the connection is dropped |
| Can't **pretend** | **Authentication** | a fake server cannot pass itself off as `www.instagram.com` |

![TLS has three jobs](diagrams/02-three-jobs.svg)

**HTTPS** = **HTTP inside TLS**, on port **443** ([RFC 9110 §4.2.2](https://www.rfc-editor.org/rfc/rfc9110#section-4.2.2); plain `http` uses port 80). The HTTP lines themselves do not change at all; TLS wraps them. **SSL** (Secure Sockets Layer) is the old name: SSL 3.0 was replaced by TLS and is now forbidden ([RFC 7568](https://www.rfc-editor.org/rfc/rfc7568)), but people still say "SSL certificate".

## 3. Encryption and the symmetric key

**Encryption** = scrambling data with a **secret number**, so that nobody can read it without that number. The number is called the **key**.

**Symmetric encryption**: the **same key** locks and unlocks, like the lock and key of your house.

- The most common one is **AES**, the **Advanced Encryption Standard** ([NIST FIPS 197](https://csrc.nist.gov/pubs/fips/197/final)).
- It is **very fast**: `openssl speed -evp aes-128-gcm` on an Apple M4 Mac measured **10,668,752,900 bytes a second**, about **10.7 GB a second**, on 28 Nov 2026. Modern chips have special instructions for AES.

**The problem.** Instagram's server needs the **same key**. If the browser makes a key and sends it, the key also goes over the café WiFi, and the laptop at the next table copies it. A locked door does not help when the key is passed around in public.

## 4. The asymmetric key: a public lock and a private key

**Asymmetric encryption** uses **two different keys** that belong together:

- the **public key**, given to everyone;
- the **private key**, kept secret by its owner.

What one locks, only the other opens. Think of the red **India Post letter box**: anyone can drop a letter in through the slot (the **public key**), but only the **postman's key** opens the box (the **private key**).

So Instagram's **public key** is the letter box, open to all. A message locked with it opens only with the **private key**, which never leaves Instagram's servers.

![Symmetric: one key. Asymmetric: a public key and a private key](diagrams/03-symmetric-asymmetric.svg)

One such method is **RSA**, named after its three inventors, **Rivest, Shamir and Adleman** (MIT, 1977, [their paper](https://people.csail.mit.edu/rivest/Rsapaper.pdf)). Public-key ideas first appeared in public in 1976 (section 5).

### Worked example: why not use RSA for everything?

Say you open a **1 MB photo** (EXAMPLE) = **1,048,576 bytes**. Measured with `openssl speed` on the same Mac:

| | Speed | Time for 1 MB |
|---|---|---|
| AES-128-GCM | 10,668,752,900 bytes a second | 1,048,576 ÷ 10,668,752,900 = **0.098 ms** |
| RSA-2048 (opening = private-key operation) | 2,979 operations a second, **245 bytes** each | 1,048,576 ÷ 245 = 4,280 operations; 4,280 ÷ 2,979 = **1.44 s** |

Why 245 bytes? A 2048-bit RSA key works on 256 bytes at a time, and the classic padding takes 11 of them: 256 − 11 = 245 ([RFC 8017 §7.2.1](https://www.rfc-editor.org/rfc/rfc8017#section-7.2.1)).

RSA is about **14,600 times slower** here. So the rule of every HTTPS connection:

- **asymmetric** only at the **start**: to agree on the symmetric key, and to prove who the server is;
- **symmetric** for **all the data** after that.

![Opening a 1 MB photo: AES vs RSA](diagrams/04-speed.svg)

## 5. Making the key without sending it: Diffie-Hellman

**The older way (TLS 1.2 and before, "RSA key transport").** The browser made a symmetric key, locked it with Instagram's **public key**, and sent it. Only Instagram's private key could open it. It works, but section 5.2 shows its weakness.

**TLS 1.3 never sends the key.** Both sides **build it together**. Picture it with **Holi colours**:

1. One colour everyone knows: **yellow** (public).
2. The browser keeps a secret colour, **red**, mixes it into yellow, and sends **yellow + red**. Instagram keeps **blue** and sends **yellow + blue**.
3. The browser adds its red to Instagram's mix; Instagram adds its blue to the browser's mix. **Both now hold the same colour: yellow + red + blue.**
4. The WiFi watcher saw yellow and both mixes, but cannot pull a secret colour back out of a mix.

![Diffie-Hellman as Holi colours](diagrams/05-diffie-hellman-colours.svg)

This is **Diffie-Hellman** key exchange, named after **Whitfield Diffie and Martin Hellman**, who published it in **1976** in "New Directions in Cryptography" ([the paper](https://ee.stanford.edu/~hellman/publications/24.pdf)). It is asymmetric too: the **secret colour is a private key**, the **mix is a public key**.

**The colours are only a picture.** Real paint can be analysed in a lab; the maths cannot. In real life:

- the secret is a **random 32-byte number**;
- the mix is the result of **X25519**, an operation on an elliptic curve that is fast one way and has no known way back with today's computers ([RFC 7748 §6.1](https://www.rfc-editor.org/rfc/rfc7748#section-6.1));
- this flavour is called **ECDHE**: **Elliptic Curve Diffie-Hellman Ephemeral** (ephemeral = thrown away after one connection);
- the shared result is **not** used as the key directly: TLS feeds it through a key formula (**HKDF**) that makes **separate keys** for each direction, browser → server and server → browser ([RFC 8446 §7.1](https://www.rfc-editor.org/rfc/rfc8446#section-7.1)).

**What Instagram really used** (openssl, 28 Nov 2026): `Negotiated TLS1.3 group: X25519MLKEM768`. That is **X25519** (the mix above) **plus ML-KEM-768** (Module-Lattice Key Encapsulation Mechanism), an extra part meant to hold even against future quantum computers. Chrome has sent this kind of hybrid share since Chrome 131 ([Google Security Blog](https://security.googleblog.com/2024/09/a-new-path-for-kyber-on-web.html)).

### 5.2 Forward secrecy

Suppose someone **records** your encrypted traffic today, and years later Instagram's **private key leaks** (EXAMPLE).

- **The older way**: the symmetric key travelled locked with that public key. The leaked private key opens the recorded key, and **all the old traffic opens**.
- **TLS 1.3**: the key never travelled. The secret colours were **new for that one connection** and are gone. The private key only ever **signed** (section 6); it opens nothing. **The recording stays locked.**

This property is called **forward secrecy**. TLS 1.3 removed the old way entirely: "all public-key based key exchange mechanisms now provide forward secrecy" ([RFC 8446 §1.2](https://www.rfc-editor.org/rfc/rfc8446#section-1.2)). So the private key's only job now is to **prove it is really Instagram**.

![Forward secrecy](diagrams/06-forward-secrecy.svg)

> **Beyond the video: how hard is "no way back"?** X25519 works with numbers about 2²⁵⁵ in size. Getting the secret back from a mix is the elliptic-curve discrete logarithm problem; the best known attack on a normal computer takes about 2¹²⁸ steps, far beyond all computers on Earth together. A large quantum computer could do it much faster with Shor's algorithm, which is why the ML-KEM part is added now: traffic recorded today should stay locked even if such a computer is built later ("harvest now, decrypt later").

## 6. A real handshake, step by step

### Before TLS: DNS and TCP

On 28 Nov 2026 we connected to Instagram's server with **curl**, a free command-line tool that talks to websites (`-v` = *verbose*, show everything):

```bash
curl -v https://www.instagram.com/
```

Four steps happen, in this order:

1. **DNS** (Domain Name System) turns `www.instagram.com` into an IP address.
2. **TCP** (Transmission Control Protocol) opens a connection on **port 443**, the https port, with its three messages: **SYN, SYN-ACK, ACK** ([RFC 9293 §3.5](https://www.rfc-editor.org/rfc/rfc9293#section-3.5)).
3. The **TLS handshake**.
4. Only then the **HTTP request**.

![Four steps before the page](diagrams/07-road-to-https.svg)

### The real lines

What curl printed for step 3 (the two "change cipher spec" lines are left out: an empty compatibility message, [RFC 8446 Appendix D.4](https://www.rfc-editor.org/rfc/rfc8446#appendix-D.4); no IP address is shown):

```text
* TLSv1.3 (OUT), TLS handshake, Client hello (1):
* TLSv1.3 (IN), TLS handshake, Server hello (2):
* TLSv1.3 (IN), TLS handshake, Encrypted Extensions (8):
* TLSv1.3 (IN), TLS handshake, Certificate (11):
* TLSv1.3 (IN), TLS handshake, CERT verify (15):
* TLSv1.3 (IN), TLS handshake, Finished (20):
* TLSv1.3 (OUT), TLS handshake, Finished (20):
* SSL connection using TLSv1.3 / TLS_CHACHA20_POLY1305_SHA256 / [blank] / RSASSA-PSS
> GET / HTTP/2
> Host: www.instagram.com
< HTTP/2 200
```

`OUT` = sent by us, `IN` = received. The number in brackets is the message's type number in the TLS rules.

![The real TLS 1.3 handshake with www.instagram.com](diagrams/08-handshake.svg)

### Step 1: ClientHello

The browser's first message ([RFC 8446 §4.1.2](https://www.rfc-editor.org/rfc/rfc8446#section-4.1.2)). Here the client is curl; Chrome sends the same kind of message. Read from the real bytes (openssl, 28 Nov 2026):

| Field | Real value | Meaning |
|---|---|---|
| `supported_versions` | `03 04`, `03 03` | "I speak TLS 1.3 and TLS 1.2" |
| `cipher_suites` | 60 bytes = **30 suites** (2 bytes each): 3 for TLS 1.3, 27 older | the list of ways to encrypt it can use |
| `key_share` | X25519MLKEM768: **1,216 bytes** (32 for X25519 + 1,184 for ML-KEM), plus a plain X25519 share of 32 bytes | the browser's **mix** |
| `server_name` | `77 77 77 2e 69 6e 73 74 61 67 72 61 6d 2e 63 6f 6d` | `www.instagram.com`, **in plain text** |

Why do versions look like `03 04`? TLS kept counting from SSL 3.0 (`03 00`): TLS 1.0 = `03 01`, 1.2 = `03 03`, 1.3 = `03 04`.

**The site name goes in clear.** This field is **SNI**, **Server Name Indication** ([RFC 6066 §3](https://www.rfc-editor.org/rfc/rfc6066#section-3)). One server address can host many sites, so the server must know which site (and which certificate) you want **before** encryption starts. Decode the bytes yourself: `77` = `w`, `2e` = `.`, `69` = `i` ... 17 bytes; the byte just before them, `11`, is 17 in hex, the name's length.

So the café WiFi **does know you are on Instagram**. It does **not** see the path (`/direct/inbox/`), your messages, or your cookies.

### Step 2: ServerHello

Instagram picks **one** suite from the list and sends **its own key share** ([RFC 8446 §4.1.3](https://www.rfc-editor.org/rfc/rfc8446#section-4.1.3)). Here it chose **`TLS_CHACHA20_POLY1305_SHA256`**.

![The cipher suite, part by part](diagrams/09-cipher-suite.svg)

| Part | What it is |
|---|---|
| `CHACHA20` | the **symmetric lock** that encrypts the data ([RFC 8439](https://www.rfc-editor.org/rfc/rfc8439)) |
| `POLY1305` | the **tamper seal**: a short tag on every record that catches any changed byte (job 2, integrity) |
| `SHA256` | the **hash** (SHA = Secure Hash Algorithm) used to make the keys |

Now **both sides have the same secret** (section 5), so **everything after the ServerHello is encrypted**. Even the certificate travels encrypted in TLS 1.3. The next small message, **EncryptedExtensions**, carries settings such as "we'll speak HTTP/2".

ChaCha20 was Instagram's choice for curl on this Mac; another client, Chrome for example, may get `TLS_AES_128_GCM_SHA256` (AES in place of ChaCha20, same idea).

### Step 3: Certificate and CertificateVerify

- **Certificate**: Instagram's **ID card** (section 7): its name and its **public key**, signed by a CA.
- But an ID card can be **copied** by anyone; the certificate is public. So comes **CertificateVerify**: Instagram **signs** all the handshake messages so far with its **private key**. The browser checks the signature with the **public key from the certificate** ([RFC 8446 §4.4.3](https://www.rfc-editor.org/rfc/rfc8446#section-4.4.3)). Only the server that holds the private key can make it, and because it covers *this* handshake's messages, it cannot be replayed from an old one. In the curl line, `RSASSA-PSS` is the signature method.

### Step 4: Finished

Both sides send a short **check number** (a MAC, message authentication code) made from **every handshake message so far** ([RFC 8446 §4.4.4](https://www.rfc-editor.org/rfc/rfc8446#section-4.4.4)). If even one byte changed on the way, for example someone removed the strongest suites from the ClientHello, the numbers do not match and the connection stops.

### One round trip

With its own **Finished**, the browser sends the **first HTTP request** at once (`GET / HTTP/2`). TLS 1.3 needs **one round trip** (there and back) before the request; from this Mac that was **45 ms**. **TLS 1.2 needed two** ([RFC 5246 §7.3](https://www.rfc-editor.org/rfc/rfc5246#section-7.3)): its key exchange came only after the server's hello.

### The message sizes (openssl `-msg`, in hex and bytes)

| Message | Direction | Length | Bytes |
|---|---|---|---|
| ClientHello | → | `0609` | 1,545 |
| ServerHello | ← | `04ba` | 1,210 |
| EncryptedExtensions | ← | `0006` | 6 |
| Certificate | ← | `0bd0` | 3,024 |
| CertificateVerify | ← | `0108` | 264 |
| Finished | ← and → | `0024` | 36 each |

The ClientHello and ServerHello are big because of the 1,184-byte post-quantum share; the certificate message is the two certificates of section 8.

> **Beyond the video: 0-RTT and its catch.** A returning client can send a request in its **very first** packet ("early data", 0-RTT, [RFC 8446 §2.3](https://www.rfc-editor.org/rfc/rfc8446#section-2.3)). But an attacker can **replay** that packet, so early data must only carry requests that are safe to repeat: a client "MUST NOT send unsafe methods" there ([RFC 8470](https://www.rfc-editor.org/rfc/rfc8470)). A GET is fine; a POST payment is not. (On HTTP/3, QUIC does the TCP and TLS steps together, which saves one more round trip.)

## 7. The man-in-the-middle, and the certificate

**The biggest question.** What if the café router itself says "**I am Instagram**" and does the colour mixing with your browser?

You would have encryption, but **with the router**. It opens everything, reads it, can change it, and passes it on to the real Instagram under a second lock. This is a **man-in-the-middle** (MITM) attack.

![Man-in-the-middle](diagrams/10-man-in-the-middle.svg)

What stops it is the **certificate**. Like an **Aadhaar card**: a name, a photo, and an issuer that everyone trusts.

**Instagram's real certificate** (openssl, seen on 28 Nov 2026):

| Field | Value |
|---|---|
| Name | `*.www.instagram.com`, also `www.instagram.com` |
| Owner | Meta Platforms, Inc., Menlo Park, California, US |
| Public key | RSA, 2048 bits |
| Valid | 6 Sep 2026 00:00 → 5 Dec 2026 23:59:59 GMT = **91 days** |
| Issuer | `DigiCert Global G2 TLS RSA SHA256 2020 CA1` |

![Instagram's real certificate](diagrams/11-certificate.svg)

Days: Sep 6-30 = 25, Oct = 31, Nov = 30, Dec 1-5 = 5; total 91. That certificate has now expired: run the same command on 6 Dec 2026 and you get a newer one, valid **14 Sep → 13 Dec 2026**. Big sites replace their certificates long before they expire.

**The issuer, DigiCert, is a CA: a Certificate Authority.** A company that checks that whoever asks for a certificate **really controls the domain**, and then puts its **digital signature** on it ([CA/Browser Forum Baseline Requirements §3.2.2.4](https://github.com/cabforum/servercert/blob/main/docs/BR.md)).

**How a CA checks.** Two common ways ([Let's Encrypt, Challenge Types](https://letsencrypt.org/docs/challenge-types/)):

- **HTTP-01**: "put this file on your website" at `http://<your domain>/.well-known/acme-challenge/<token>`;
- **DNS-01**: "add this **TXT record** (a text entry) in your domain's DNS".

Someone who does not control the domain cannot do either.

**The signature** works like CertificateVerify: it is made with **DigiCert's private key** and checked with **DigiCert's public key**. Change **one letter** of the certificate, say the name or the public key, and the check **fails**.

## 8. The chain of trust

**Why should the browser trust DigiCert?** Through a **chain**:

1. Instagram's certificate is signed by a DigiCert **intermediate** certificate, `DigiCert Global G2 TLS RSA SHA256 2020 CA1` (valid 30 Mar 2021 → 29 Mar 2031).
2. That intermediate is signed by **`DigiCert Global Root G2`**, the **root**.
3. The root is **already in your phone and browser**, in a list called the **root store**.

The server sent only the **first two**; the root came from the Mac's own trust store (openssl: "depth=2 ... DigiCert Global Root G2").

The browser walks **up** the chain and checks, card by card ([RFC 5280 §6.1](https://www.rfc-editor.org/rfc/rfc5280#section-6.1)):

- the **name** matches the site (`subjectAltName: host "www.instagram.com" matched cert's "www.instagram.com"`, said curl);
- today is inside the **dates**;
- every **signature** checks out with the public key of the card above;
- the top is a **root in its own list**.

All four pass → **trust** (`SSL certificate verify ok.`).

![The chain of trust](diagrams/12-chain-of-trust.svg)

**Who keeps the root lists?** Apple, Google (Chrome), Microsoft and Mozilla each run a root program ([CCADB](https://www.ccadb.org/)). The **Chrome Root Store** had **95 roots** on 28 Nov 2026 (Chromium's `root_store.textproto`), DigiCert Global Root G2 among them.

**Why the intermediate?** Root keys are too valuable to use every day. CA rules allow a root key to sign only CA certificates, never websites ([Baseline Requirements §6.1.7](https://github.com/cabforum/servercert/blob/main/docs/BR.md)), and Let's Encrypt keeps its root "safely offline" ([Let's Encrypt, Chains of trust](https://letsencrypt.org/certificates/)). The intermediate does the daily signing; if it is ever lost, it can be replaced without touching every device in the world.

**Free certificates.** Since **2015** (first certificate on 14 Sep 2015) the non-profit **Let's Encrypt** gives certificates for **free**, automatically, to **more than 700 million websites** = **70 crore** (letsencrypt.org, read 28 Nov 2026). That is a big reason almost every site has HTTPS today.

> **Beyond the video: what the video skipped about certificates.**
> - **Revocation.** A certificate whose key was stolen must be cancelled before its end date. CAs publish lists (CRL) and answer status questions (OCSP); Instagram's certificate names both.
> - **Certificate Transparency.** Every public certificate is logged in public, append-only logs, and the certificate carries proof of it (Instagram's has 3 such stamps, SCTs). A CA that issues a certificate for `instagram.com` by mistake is caught, because Meta can watch the logs.
> - **Shorter lives.** Under the CA/B Forum rules, a certificate may live at most **200 days** since 15 Mar 2026, and the limit keeps dropping. Short lives make automation (like Let's Encrypt's) the only sane option.
> - **When a CA fails.** In 2011 the Dutch CA DigiNotar was hacked and fake certificates for Google were issued; browsers removed its root and the company went bankrupt. A root store is only as strong as the CAs in it.

## 9. Fake certificates and Chrome's warning

Back to the café. What if the router makes a **fake certificate** for `www.instagram.com`?

- **No trusted CA will sign it**: the router cannot put the file on instagram.com or edit its DNS.
- If it **signs it itself** (self-signed), the chain leads to **no root in the browser's list**: it ends nowhere.
- And without Instagram's private key it cannot make a valid **CertificateVerify** for Instagram's real certificate either.

So Chrome **stops the page**: tab title **"Privacy error"**, heading **"Your connection is not private"**, and "Attackers might be trying to steal your information from www.instagram.com (for example, passwords, messages, or credit cards)." (Chrome's real strings, [Chromium `security_interstitials_strings.grdp`](https://chromium.googlesource.com/chromium/src/+/main/components/security_interstitials_strings.grdp)).

![If the café router shows its own certificate](diagrams/13-fake-certificate.svg)

**The innocent case.** Many café and airport WiFis first show a **sign-in page** that opens as soon as you connect. Until you finish it, the WiFi answers every request itself, so the certificate does not match either. Chrome says so: "...or a Wi-Fi sign-in screen has interrupted the connection." Either way: **do not click Proceed**. Finish the WiFi sign-in, or switch to mobile data.

> **Beyond the video: HSTS, no Proceed at all.** Instagram sends `strict-transport-security: max-age=31536000; preload; includeSubDomains` (real header, 28 Nov 2026): "for one year (31,536,000 seconds), only ever reach me, and all my subdomains, over HTTPS" ([RFC 6797](https://www.rfc-editor.org/rfc/rfc6797)). `instagram.com` is also on the **preload list** built into Chrome, so even the very first visit is HTTPS. On such a site Chrome shows no Proceed link: "You cannot visit www.instagram.com right now because the website uses HSTS." The RFC calls this "No User Recourse" (§12.1): the user cannot click past it, which is exactly what stops a hurried user from walking into a man-in-the-middle.

## 10. What the padlock really means

| The padlock (or Chrome's tune icon) means | It does not mean |
|---|---|
| the connection is **encrypted** | the site is **honest** or **safe** |
| the site **really is this domain name** (the certificate matched) | the domain is the one you **meant** (`instagram-login-help.com` can have a valid certificate too) |

**Nearly all phishing sites** (fake sites that steal passwords) **use HTTPS**: a certificate only proves control of a domain, and Let's Encrypt gives one to any domain for free. Google's research found that only **11 %** of people in a study understood what the lock meant, so from **Chrome 117** (September 2023) the lock became a neutral "tune" icon, while plain HTTP stays marked **"Not secure"** ([Chromium blog, "An Update on the Lock Icon", 2 May 2023](https://blog.chromium.org/2023/05/an-update-on-lock-icon.html)).

**Recap.** The key is **made together** (Diffie-Hellman), the data goes under a **symmetric lock**, and the **certificate chain** says who is on the other side.

## 11. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Common topic**: it appears on many interview preparation lists.
- **Our question**: written by us to test the idea.

The first three are the video's interview round. Try each one before you read the answer.

### From the video

**1. What is the difference between HTTP and HTTPS, and how is HTTPS secure?**

*Reported · Safe Security · Software Engineer 3 · Round 1 (technical + managerial) · 19 Jun 2026 · LeetCode Discuss (posted 5 Jul 2026).* The candidate listed "HTTP vs HTTPS" and how HTTPS ensures secure communication. [The post](https://leetcode.com/discuss/post/8378004/safe-security-software-engineer-3-19-jun-8v8w/)

**HTTPS is HTTP inside TLS** (TLS's old name: SSL), on port 443 instead of 80. The HTTP lines are the same; TLS wraps them and gives three things:

| | HTTP | HTTPS |
|---|---|---|
| Encryption | none: the WiFi, router and ISP read everything | yes: they see only noise (and the site name, via SNI) |
| Integrity | anyone on the path can change a page | a changed byte is caught (the tag on every record, the Finished check) |
| Authentication | anyone can answer for the site | the server proves it with a **certificate** chain to a trusted root and a **signature** with its private key |
| Port | 80 | 443 |

**How:** in the handshake the **key shares** make a shared secret (Diffie-Hellman, never sent), the **server sends its certificate and signs** the handshake, both sides send **Finished**, and then all data goes under a fast **symmetric** key. One round trip in TLS 1.3.

**2. What are symmetric and asymmetric encryption? Follow-up: why does HTTPS use both?**

*Reported · HCL Technologies · SDE-1 (Software Development Engineer 1) · Round 1 (video call) · 1 Feb 2022 · Naukri Code360.* The candidate was asked "What is Symmetric and Asymmetric Encryption?" [The post](https://www.naukri.com/code360/interview-experiences/hcl-technologies/interview-experience-off-campus-feb-2022-2-2856). The follow-up is ours.

| | Symmetric | Asymmetric |
|---|---|---|
| Keys | one key locks and opens | a public key and a private key |
| Example | AES, ChaCha20 | RSA, elliptic curves (X25519, ECDSA) |
| Speed | very fast (AES: ~10.7 GB a second) | slow (RSA: ~1.44 s for 1 MB) |
| Weak point | both sides need the same key: how do you share it? | nothing secret has to be sent |

**Why both:** asymmetric only in the **handshake**, to agree on the key and to check the certificate and signature; symmetric for **all the data**. You get the safety of the first and the speed of the second.

**3. On café WiFi, Chrome says "Your connection is not private". What is the Certificate Authority's role here, and what do you do?**

*Our question.*

The certificate's **chain did not reach a trusted root**, or the **name did not match** (or the dates are wrong). A CA signs a certificate only after checking that the requester **controls the domain**, so a fake certificate for `www.instagram.com` cannot carry a trusted signature. Two likely causes: **someone is in the middle**, or the **WiFi sign-in page** got in the way. **Don't click Proceed**: finish the WiFi sign-in, or use mobile data. (For HSTS sites like Instagram, Chrome offers no Proceed at all.)

### More practice

**4. Is the site name hidden in HTTPS?** *Common topic.* No, not by default. The SNI field of the ClientHello carries `www.instagram.com` in plain text, so the server can pick the right certificate; DNS lookups can show it too. The **path, headers, cookies and body** are encrypted. (Encrypted Client Hello, ECH, hides the name on sites and browsers that support it.)

**5. What is forward secrecy, and how does TLS 1.3 give it?** *Common topic.* A leaked long-term private key must not open traffic recorded earlier. TLS 1.3 allows only (EC)DHE key exchange with fresh secrets per connection; the private key only signs. With RSA key transport (TLS 1.2 and before), the leaked key opened every recorded session.

**6. Why is TLS 1.3 faster than TLS 1.2?** *Common topic.* The client sends its key share in the very first message (it guesses the group), so the keys are ready after one round trip instead of two; old, slow options were removed. Returning clients can even use 0-RTT, for safe requests only.

**7. Why does the server send an intermediate certificate, and not the root?** *Common topic.* The root is already in the device's store; sending it adds nothing. Root keys stay offline and sign only intermediates, which do the daily signing and can be replaced if something goes wrong. A server that forgets the intermediate breaks on clients that cannot fetch it.

**8. Your company laptop can read your HTTPS traffic at the office. How, if TLS stops a man-in-the-middle?** *Our question.* The company installed **its own root** in the laptop's root store. Its proxy makes certificates for every site on the fly, signed by that root, so the chain ends at a root the laptop trusts. TLS trusts whatever is in the root store; that is why the store matters so much.

**9. What does the padlock guarantee?** *Common topic.* That the connection is encrypted and the server proved it controls that domain name. Not that the site is honest: nearly all phishing sites use HTTPS.

**10. Why is HTTPS not "slow" any more?** *Our question.* The expensive asymmetric part happens once per connection (one round trip in TLS 1.3, and connections are reused); after that, AES or ChaCha20 run at gigabytes a second, far faster than the network. The measured gap is in section 4.

## 12. Try it yourself

1. **Watch a real handshake.**

```bash
curl -v -s -o /dev/null https://www.instagram.com/
```

   Look for the `TLSv1.3 (OUT)` / `(IN)` lines, `SSL connection using ...` (the suite), and the `Server certificate:` block. Compare with a plain HTTP site, where the request lines are all there is:

```bash
curl -v -s -o /dev/null http://neverssl.com/
```

2. **Open the certificate and its chain.**

```bash
H=www.instagram.com
openssl s_client -connect $H:443 -servername $H </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName
openssl s_client -connect $H:443 -servername $H -showcerts </dev/null
```

   The first line prints the name, owner, issuer and dates (on 6 Dec 2026: `notBefore=Sep 14 00:00:00 2026 GMT`, `notAfter=Dec 13 23:59:59 2026 GMT`). The second shows the chain (`0 s:` ... `1 s:` ...), `Negotiated TLS1.3 group` and `Verification: OK`. Add `-msg` to see every handshake message in hex, and find `77 77 77 2e 69 6e 73 74 61` in the ClientHello.

3. **HTTPS in Python: the handshake, the suite, the certificate.**

```python
import socket, ssl

host = "www.instagram.com"
ctx = ssl.create_default_context()                 # your system's list of trusted roots
with socket.create_connection((host, 443)) as tcp: # DNS + the TCP handshake, port 443
    with ctx.wrap_socket(tcp, server_hostname=host) as tls:  # TLS handshake (+ SNI)
        cert = tls.getpeercert()                   # the certificate, already checked
        print(tls.version())                       # TLSv1.3
        print(tls.cipher()[0])                     # e.g. TLS_CHACHA20_POLY1305_SHA256
        print(dict(x[0] for x in cert["subject"])["commonName"])
        print(dict(x[0] for x in cert["issuer"])["commonName"])
        print(cert["notBefore"], "->", cert["notAfter"])
```

   Change `host` to `self-signed.badssl.com` or `expired.badssl.com` (test sites built to be broken) and the handshake fails with `CERTIFICATE_VERIFY_FAILED`: the same check that makes Chrome show its warning.

4. **Diffie-Hellman for real: the same secret on both sides, never sent.** Needs `pip install cryptography`.

```python
from cryptography.hazmat.primitives.asymmetric.x25519 import X25519PrivateKey

browser_secret = X25519PrivateKey.generate()   # browser's secret colour: random 32 bytes
server_secret = X25519PrivateKey.generate()    # Instagram's secret colour

browser_mix = browser_secret.public_key()      # the two mixes: these travel over the WiFi
server_mix = server_secret.public_key()

browser_result = browser_secret.exchange(server_mix)   # their mix + my secret
server_result = server_secret.exchange(browser_mix)

print(browser_result.hex())
print(server_result.hex())
print(browser_result == server_result)         # True: the same secret, never sent
```

5. **Measure the speed gap on your own machine.**

```bash
openssl speed -evp aes-128-gcm      # bytes a second; look at the 16384-byte column
openssl speed rsa2048               # "sign" per second = private-key operations
```

   Then redo the arithmetic of section 4 with your numbers:

```python
mb = 1_048_576                    # 1 MB in bytes
aes = 10_668_752_900              # AES-128-GCM bytes a second (Apple M4): put yours here
rsa_ops, rsa_chunk = 2_979, 245   # RSA-2048 private-key operations a second, bytes each
aes_s = mb / aes
rsa_s = -(-mb // rsa_chunk) / rsa_ops    # 4,280 operations (rounded up) / ops a second
print(f"AES {aes_s * 1000:.3f} ms, RSA {rsa_s:.2f} s, {rsa_s / aes_s:,.0f} times slower")
# AES 0.098 ms, RSA 1.44 s, 14,618 times slower
```

6. **In Chrome.** Click the tune icon left of the address on instagram.com → **Connection is secure** → **Certificate is valid** to see the same name, issuer, dates and chain. Then open `https://self-signed.badssl.com/` to see the "Your connection is not private" page without any risk.

## 13. One-page revision

- **HTTPS** = HTTP Secure = **HTTP inside TLS** (Transport Layer Security), port **443** (http: 80). SSL = TLS's old name.
- **Plain HTTP is readable** by the next laptop on open WiFi, the café router, the ISP (Jio, Airtel). Chrome marks it "Not secure". **Session cookie** = random code from login; whoever holds it is you. **Firesheep** (Eric Butler, 24 Oct 2010) stole these cookies on café WiFi.
- **TLS's 3 jobs**: can't read (**encryption**), can't change (**integrity**), can't pretend (**authentication**, by certificate).
- **Symmetric** = one key (AES, ~10.7 GB/s on an M4); problem: sharing the key. **Asymmetric** = public key locks, private key opens (RSA = Rivest, Shamir, Adleman, 1977; letter box). 1 MB: AES 0.098 ms vs RSA 1.44 s (245 bytes per op, 2,979 ops/s), ~14,600×. → asymmetric for the **key and identity**, symmetric for **data**.
- **Diffie-Hellman** (1976): public yellow, secret red and blue, swap the mixes, both get yellow+red+blue; the watcher can't unmix. Secret = private key (random 32 bytes), mix = public key, **X25519**; **ECDHE**. Shared secret → HKDF → separate keys per direction. Real group: **X25519MLKEM768** (+ post-quantum ML-KEM).
- **Forward secrecy**: new secrets per connection, key never sent → a private key leaked later can't open old recordings. TLS 1.3 removed RSA key transport.
- **Before TLS**: DNS (name → IP) → TCP to 443 (SYN, SYN-ACK, ACK) → TLS → HTTP.
- **Handshake (TLS 1.3)**: **ClientHello** (versions `03 04`/`03 03`, 30 suites, key share 1,216 bytes, **SNI in clear**) → **ServerHello** (suite `TLS_CHACHA20_POLY1305_SHA256`: ChaCha20 lock, Poly1305 tamper seal, SHA256 for keys; its key share) → *encrypted from here* → EncryptedExtensions → **Certificate** + **CertificateVerify** (signature over the handshake with the private key) → **Finished** both ways (check number over all messages) + first request. **1 round trip** (45 ms); TLS 1.2: 2.
- **WiFi sees** the site name (SNI), not the path, cookies or messages.
- **MITM**: router says "I am Instagram" → encrypted, but with the router. Stopped by the certificate.
- **Certificate** (Instagram, 28 Nov 2026): `*.www.instagram.com` + `www.instagram.com`, Meta Platforms, Menlo Park, RSA 2048, 6 Sep → 5 Dec 2026 (91 days), issuer DigiCert G2 TLS RSA SHA256 2020 CA1. Like Aadhaar: name, photo (= public key), trusted issuer.
- **CA** = Certificate Authority: checks domain control (file at `/.well-known/acme-challenge/`, or a DNS TXT record), then signs with its private key. One changed letter → signature fails.
- **Chain**: Instagram ← DigiCert intermediate (to 2031) ← **DigiCert Global Root G2** (in the device's root store; server sends only 2). Browser checks name, dates, signatures, trusted root → trust. Chrome Root Store: 95 roots. Roots offline, sign only intermediates. **Let's Encrypt**: non-profit, free, since 2015, 700M+ sites (70 crore).
- **Fake certificate** → no trusted CA / self-signed → "**Your connection is not private**". Or a WiFi sign-in page. Don't proceed: finish sign-in or use mobile data. **HSTS** sites: no Proceed at all.
- **Padlock** = encrypted + this domain. **Not** a safe site: nearly all phishing sites use HTTPS. Chrome 117 swapped it for the tune icon (only 11 % understood the lock).
- Next: Ep 9. IP, TCP, TLS and HTTP sit inside each other like envelopes inside envelopes: why are they called layers?

## Sources

- TLS: [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) (§1, §1.2, §2, §2.3, §4.1.2, §4.1.3, §4.2.8, §4.4.2-4.4.4, §7.1, §8, Appendix B.4, D.4) · [RFC 5246, TLS 1.2](https://www.rfc-editor.org/rfc/rfc5246) (§7.3) · [RFC 7568, SSL 3.0 deprecated](https://www.rfc-editor.org/rfc/rfc7568) · [RFC 8470, early data](https://www.rfc-editor.org/rfc/rfc8470) · [RFC 6066 §3, SNI](https://www.rfc-editor.org/rfc/rfc6066#section-3) · [RFC 6797, HSTS](https://www.rfc-editor.org/rfc/rfc6797) · [RFC 2818, HTTP over TLS](https://www.rfc-editor.org/rfc/rfc2818) · [RFC 9110 §4.2.2](https://www.rfc-editor.org/rfc/rfc9110#section-4.2.2) · [RFC 9112](https://www.rfc-editor.org/rfc/rfc9112) · [RFC 9293 §3.5, TCP handshake](https://www.rfc-editor.org/rfc/rfc9293#section-3.5)
- Cryptography: [NIST FIPS 197, AES](https://csrc.nist.gov/pubs/fips/197/final) · [Rivest, Shamir, Adleman, the RSA paper](https://people.csail.mit.edu/rivest/Rsapaper.pdf) · [RFC 8017, PKCS #1](https://www.rfc-editor.org/rfc/rfc8017) (§7.2.1) · [Diffie and Hellman, "New Directions in Cryptography" (1976)](https://ee.stanford.edu/~hellman/publications/24.pdf) · [RFC 7748, X25519](https://www.rfc-editor.org/rfc/rfc7748) · [RFC 8439, ChaCha20 and Poly1305](https://www.rfc-editor.org/rfc/rfc8439) · [Google Security Blog, ML-KEM in Chrome (13 Sep 2024)](https://security.googleblog.com/2024/09/a-new-path-for-kyber-on-web.html)
- Certificates: [RFC 5280 §6.1, path validation](https://www.rfc-editor.org/rfc/rfc5280#section-6.1) · [RFC 9525, names](https://www.rfc-editor.org/rfc/rfc9525) · [CA/Browser Forum Baseline Requirements](https://github.com/cabforum/servercert/blob/main/docs/BR.md) (§3.2.2.4, §6.1.7) · [CCADB](https://www.ccadb.org/) · Chromium `net/data/ssl/chrome_root_store/root_store.textproto` (95 trust anchors, read 28 Nov 2026) · [Let's Encrypt](https://letsencrypt.org/) · [Challenge Types](https://letsencrypt.org/docs/challenge-types/) · [Chains of trust](https://letsencrypt.org/certificates/) · [Ten years of Let's Encrypt](https://letsencrypt.org/2025/12/09/10-years/)
- Firesheep and the web moving to HTTPS: [Eric Butler, Firesheep (24 Oct 2010)](https://codebutler.com/2010/10/24/firesheep/) · [Computerworld, Oct 2010](https://www.computerworld.com/article/2750725/new-firefox-add-on-hijacks-facebook--twitter-sessions.html) · [Facebook Engineering, Secure browsing by default (31 Jul 2013)](https://engineering.fb.com/2013/07/31/security/secure-browsing-by-default/) · [hstspreload.org](https://hstspreload.org/) · [OWASP, Session hijacking](https://owasp.org/www-community/attacks/Session_hijacking_attack)
- Chrome: [A secure web is here to stay (2018)](https://blog.chromium.org/2018/02/a-secure-web-is-here-to-stay.html) · [An Update on the Lock Icon (2 May 2023)](https://blog.chromium.org/2023/05/an-update-on-lock-icon.html) · warning-page strings: [Chromium `security_interstitials_strings.grdp`](https://chromium.googlesource.com/chromium/src/+/main/components/security_interstitials_strings.grdp)
- Real captures (Sat 28 Nov 2026, 10:13 AM IST, a Mac with OpenSSL 3.5.5 and curl 8.16.0): `curl -v https://www.instagram.com/`; `openssl s_client -connect www.instagram.com:443 -servername www.instagram.com -showcerts -msg`; `curl -v -s -o /dev/null http://neverssl.com/` (10:21 AM); `openssl speed` (AES-128-GCM, RSA-2048, Apple M4). The certificate check of 6 Dec 2026 is `openssl x509` as in section 12. IP addresses are left out on purpose.
- Interview write-ups: [Safe Security Software Engineer 3, LeetCode Discuss](https://leetcode.com/discuss/post/8378004/safe-security-software-engineer-3-19-jun-8v8w/) · [HCL Technologies SDE-1, Naukri Code360](https://www.naukri.com/code360/interview-experiences/hcl-technologies/interview-experience-off-campus-feb-2022-2-2856)
- The network name `Cafe_Free_WiFi`, the plain-HTTP Instagram request and its `sessionid` value, the 1 MB photo, the Holi colours and the leaked key are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table of 28 November 2026. The diagrams are drawn by `tools/diagrams_ep08.py`.
