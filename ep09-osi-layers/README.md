# Episode 9: OSI Model & TCP/IP Layers

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 9. The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: OSI Model & TCP/IP Layers Explained (System Design Ki Pathshala Ep 9), public from Sun 6 Dec 2026, 8:30 PM IST · *link added when the episode is published*
- PDF of these notes: [ep09-osi-layers.pdf](ep09-osi-layers.pdf)
- Previous episode: [Ep 8: How HTTPS Works](../ep08-https/README.md) · Next: Ep 10, what happens when you type a URL and press Enter

The running example is real: on a laptop on home WiFi, the free tool `curl` asks for **instagram.com/virat.kohli** (Virat Kohli's public Instagram profile). The request lines, the encryption cipher (`TLS_CHACHA20_POLY1305_SHA256`), Instagram's server address (shown as `57.144.x.x`) and the laptop's port (57534) come from a real run of `curl -4 -v --http1.1` (curl 8.16.0) on Sat 28 Nov 2026, 10:16 AM IST. Every wrapper is counted at its **minimum** size from its standard. Things marked **EXAMPLE** are made up to explain an idea: the courier, the laptop's address 192.168.1.10, the home router's addresses, the MAC addresses (taken from the range RFC 7042 reserves for documentation, `00:00:5e:00:53:xx`), the `/reels` and `/direct` server groups, the firewall rule and the login form. The outage is real: **Facebook, Instagram and WhatsApp on 4 October 2021**.

## In one minute

- **Layers**: the internet is built like a courier. Every layer does **one job** and trusts the layer below to do its own. So you can change one layer (WiFi for a cable) and nothing above it changes.
- **Encapsulation**: on the way out, every layer puts its own **label (header)** around what it got from above. Our request is **93 bytes**. TLS (Transport Layer Security) encrypts it and adds **22** bytes (115). TCP (Transmission Control Protocol) adds a **20**-byte header with the ports (135, a **segment**). IP (Internet Protocol) adds **20** bytes with both IP addresses (155, a **packet**). The link adds a **frame** with **MAC** (Media Access Control) addresses; on an Ethernet cable that is 14 + 4 = **18** bytes. At least **173 bytes** travel; your request is 93 of them.
- **Hop by hop**: every router takes the frame off and builds a **new frame** with new MAC addresses. The **IP packet stays the same** end to end (only the home router's **NAT**, Network Address Translation, changes the sender's address and port). So **MAC changes every hop, IP stays**.
- **De-encapsulation**: at the server it runs backwards. Each layer reads only its own label and hands the rest up, until the web server gets the same 93 bytes.
- **TCP/IP model** (what the internet runs on, 4 layers): **Link** (inside one network: WiFi, Ethernet, MAC), **Internet** (between networks: IP, routers), **Transport** (app to app: TCP, UDP, ports), **Application** (HTTP, DNS, and TLS).
- **OSI model** (Open Systems Interconnection, ISO, 1984, 7 layers): 1 **Physical**, 2 **Data Link**, 3 **Network**, 4 **Transport**, 5 **Session**, 6 **Presentation**, 7 **Application**. "Please Do Not Throw Samosa Pakoda Away." OSI 1-2 = Link, 3 = Internet, 4 = Transport, 5-7 = Application. Interviews say "layer 4" and "layer 7" in OSI numbers.
- **In practice**: an **L4 load balancer** reads only IP and port (fast, blind to the page); an **L7** one opens TLS and reads the HTTP request (AWS: Network Load Balancer = L4, Application Load Balancer = L7). A normal **firewall** checks IP and port (layers 3-4); a **WAF** (Web Application Firewall) reads the request (layer 7) and stops attacks like SQL injection. **Debugging** goes layer by layer: on 4 Oct 2021 the error showed in DNS, but the cause was lower down, in routing.

## 1. Why layers: a night in 2021 and a courier

**4 October 2021, around 9 PM in India.** WhatsApp, Instagram and Facebook all stopped working at the same time, and stayed down for about six hours (about 9:10 PM to 2:58 AM IST; [Cloudflare's write-up](https://blog.cloudflare.com/october-2021-facebook-outage/)). Yet the WiFi icon on your phone was full, and YouTube still played. So where was the problem?

Engineers answer a question like this by looking at the internet **in layers**. We will come back to that night in section 8, with the layers in hand.

### A courier (EXAMPLE)

You send a rakhi from Jaipur to your brother in Bengaluru by Speed Post.

1. The **letter** goes into an **envelope** with your brother's name on it.
2. Everything goes into a **box**, and the box gets the full **address**.
3. The box rides a **van** to the sorting office, then a **train or flight** to Bengaluru, then the delivery person's **bike**. Every vehicle only goes to the **next stop**, but the address on the box never changes.
4. Everyone does **only their own job**. The van driver does not open the box, and you do not care which vehicles carried it.

![A courier: everyone does one job](diagrams/01-courier.svg)

**The internet is built the same way.** Every layer does one job and assumes the layer below will do its own ([RFC 1122 §1.1.3](https://www.rfc-editor.org/rfc/rfc1122#section-1.1.3) describes the internet's layers this way). The big win: **change one layer, and the others stay the same**. Plug in a cable instead of WiFi, and Chrome's request does not change by a single byte.

![Change one layer, the others stay the same](diagrams/02-swap-a-layer.svg)

This also answers the question at the end of Ep 8: IP, TCP, TLS and HTTP sit **inside each other like envelopes**, and each envelope is one layer.

## 2. One real request: 93 bytes

**HTTP** (HyperText Transfer Protocol) is the language of the web. **curl** is a free tool that talks to websites from the terminal. With it we ask for Virat Kohli's profile:

```bash
curl -4 -v --http1.1 -o /dev/null https://www.instagram.com/virat.kohli/
```

The request curl sends is four lines and an empty line:

```http
GET /virat.kohli/ HTTP/1.1
Host: www.instagram.com
User-Agent: curl/8.16.0
Accept: */*

```

| Line | Means | Bytes |
|---|---|---|
| `GET /virat.kohli/ HTTP/1.1` | give me this page | 26 + 2 = 28 |
| `Host: www.instagram.com` | which website | 23 + 2 = 25 |
| `User-Agent: curl/8.16.0` | who is asking | 23 + 2 = 25 |
| `Accept: */*` | what kind of reply is OK (`*/*` = anything) | 11 + 2 = 13 |
| (empty line) | the end of the headers | 0 + 2 = 2 |
| **total** | | **93** |

Every letter and space is **one byte**. Every line ends with **two invisible characters**, `\r\n` (carriage return, line feed; [RFC 9112 §2.1](https://www.rfc-editor.org/rfc/rfc9112#section-2.1)). So the whole request is **93 bytes**. In the courier, this is the **letter**.

![The real request, 93 bytes](diagrams/03-request-93-bytes.svg)

## 3. Wrapping it up: encapsulation

Now the wrappers go on, one at a time, from the top down. Each is counted at its **minimum** size.

![Encapsulation, layer by layer](diagrams/04-encapsulation.svg)

### TLS: encrypt it (+22 bytes → 115)

**TLS** (Transport Layer Security, Ep 8) encrypts the data so nobody on the way can read it. In TLS 1.3 the 93 bytes become one **record** ([RFC 8446 §5.1-5.2](https://www.rfc-editor.org/rfc/rfc8446#section-5.2)):

- a **5-byte header** in front (type, version, length);
- the **93 bytes, scrambled**;
- **1 byte** that hides the real content type, inside the encryption;
- a **16-byte tag** behind. The tag is a tamper seal: if anything on the way changes even one bit, the check of the tag fails ([RFC 8439 §2.8](https://www.rfc-editor.org/rfc/rfc8439#section-2.8)).

5 + 93 + 1 + 16 = **115 bytes**. Instagram picked the cipher `TLS_CHACHA20_POLY1305_SHA256`: ChaCha20 scrambles, Poly1305 makes the 16-byte tag.

### TCP: the ports and the order (+20 bytes → 135)

**TCP** (Transmission Control Protocol, Ep 4) gets all the bytes there, **whole and in order**. Its **header** (a label) is at least **20 bytes** ([RFC 9293 §3.1](https://www.rfc-editor.org/rfc/rfc9293#section-3.1)):

- **source port 57534** (the laptop's side, picked by the laptop for this connection) and **destination port 443** (Instagram's HTTPS port);
- the **sequence number** and **acknowledgement number** (ACK), which put bytes in order and confirm what arrived;
- flags, window, checksum and a few more.

Now it is a **TCP segment** of **135 bytes**. The **port** says which **app** the data belongs to: in the courier, it is the **name on the envelope**.

### IP: the address on the box (+20 bytes → 155)

**IP** (Internet Protocol) is the internet's address system. The IPv4 header is **20 bytes** without options ([RFC 791 §3.1](https://www.rfc-editor.org/rfc/rfc791#section-3.1)):

- **from 192.168.1.10** (the laptop, EXAMPLE) and **to 57.144.x.x** (Instagram);
- **protocol 6**, which means "there is TCP inside" (17 would mean UDP; [IANA protocol numbers](https://www.iana.org/assignments/protocol-numbers/));
- **TTL 64**: Time To Live, lowered by 1 at every router, so a packet lost in a loop dies instead of circling forever.

Now it is an **IP packet** of **155 bytes**: the **address on the box**.

### The frame: MAC addresses, the outermost wrapper

Last, the WiFi puts the packet in a **frame**: the outermost wrapper, with **MAC addresses** on it (Media Access Control).

- A **MAC address** is the WiFi chip's own **48-bit** address (6 bytes), written in hex (0-9, a-f), like `00:00:5e:00:53:0a`. The **first 3 bytes** are the maker's prefix, given out by the IEEE (Institute of Electrical and Electronics Engineers); the **last 3** are set by the maker ([RFC 7042 §1.1, §2.1](https://www.rfc-editor.org/rfc/rfc7042)).
- The frame says **from** the laptop's MAC, **to** the **home router's** MAC. Not Instagram's: only the **next device**. In the courier, it is the **vehicle**, which only goes to the next stop.
- A **type** field says what is inside: `0x0800` = IPv4 ([RFC 894](https://www.rfc-editor.org/rfc/rfc894)).

One wrapper inside another: this is called **encapsulation**.

| Layer | Adds | Size now | Name of the unit | Courier |
|---|---|---|---|---|
| Application (HTTP) | the request | 93 | message | the letter |
| TLS | 5 + 1 + 16 = 22 | 115 | TLS record | (a sealed, scrambled letter) |
| Transport (TCP) | 20 | 135 | segment | the name on the envelope (port) |
| Internet (IP) | 20 | 155 | packet | the address on the box |
| Link (Ethernet) | 14 + 4 = 18 | 173 | frame | the vehicle |

![What each label carries](diagrams/05-labels.svg)

> **Beyond the video: your phone hides its real MAC.** The built-in MAC address stays the same everywhere, so WiFi networks could follow you from café to café. So phones and laptops now make a **private MAC for each WiFi network**: on an iPhone the setting is "Private Wi-Fi Address" (iOS 14 and later, macOS Sequoia 15 and later; [Apple](https://support.apple.com/en-us/102509)), and Android 10 and later uses a randomized MAC by default ([Android](https://source.android.com/docs/core/connect/wifi-mac-randomization-behavior)). And how does the laptop learn the router's MAC in the first place? It knows the router's IP address (from DHCP, Ep 2) and asks the whole network "who has 192.168.1.1?" with **ARP** (Address Resolution Protocol, [RFC 826](https://www.rfc-editor.org/rfc/rfc826)); the router answers with its MAC, and the laptop remembers it (`arp -a` shows the list). That is the very first step of Ep 10.

## 4. Hop by hop: a new frame, the same packet

1. **The home router** takes the frame off, reads the IP packet's **to** address, and puts the packet in a **new frame** addressed to the ISP's router (ISP = Internet Service Provider, such as Jio or Airtel).
2. **Every router does the same**: new frame, new MAC addresses, but **the box stays the same**. Each one lowers TTL by 1.
3. **Only the home router changes the packet**: it swaps the sender's home address and port (192.168.1.10 : 57534) for its own outside address (203.0.113.7, EXAMPLE) and another port. That is **NAT** (Network Address Translation, Ep 2), needed because home addresses such as 192.168.x.x do not work on the internet ([RFC 1918 §3](https://www.rfc-editor.org/rfc/rfc1918#section-3)).
4. **In Instagram's data centre** the last hop is usually an **Ethernet cable** into a switch. The Ethernet header is **14 bytes** (6 to + 6 from + 2 type), and behind the data comes a **4-byte check number**, the **FCS** (Frame Check Sequence), made from the whole frame.

![Hop by hop](diagrams/06-hop-by-hop.svg)

**The count.** 22 + 20 + 20 + 18 = **80 bytes of labels** on a 93-byte request: at least **173 bytes** reach the server, and your request is only 93 of them (54%).

![173 bytes, 93 of them the request](diagrams/07-byte-bar.svg)

> **Beyond the video: why big pages are cut into pieces.** An Ethernet frame carries at most **1,500 bytes** of IP packet ([RFC 894](https://www.rfc-editor.org/rfc/rfc894)), the MTU (Maximum Transmission Unit). Take away 20 bytes of IP and 20 of TCP and one segment can carry at most **1,460 bytes** of data, the MSS (Maximum Segment Size). Our request fits in one. Instagram's reply (Ep 5's page was 726,480 bytes of HTML) needs about 500 segments, each with its own TCP, IP and frame labels. And the 14 + 4 bytes are Ethernet's. WiFi's own frame (IEEE 802.11) has a longer header with room for more addresses; the WiFi chip and the router translate between the two.

## 5. Unwrapping at the server: de-encapsulation

At the server everything runs **backwards**, from the bottom up:

1. **Frame (Link):** the server's network chip makes the check number again from the frame. If it **does not match**, some bit changed on the way, and the frame is **dropped** right there. If it matches, the frame comes off.
2. **IP (Internet):** is the **to** address mine? Yes. Protocol **6**? Then give it to TCP.
3. **TCP (Transport):** port **443** belongs to the web server. The sequence numbers put the bytes **in order** ([RFC 9293 §3.4](https://www.rfc-editor.org/rfc/rfc9293#section-3.4)).
4. **TLS:** decrypt, and check the 16-byte tag: nothing changed on the way.
5. **The web server** gets **the same 93 bytes** that curl wrote.

Every layer read **only its own label** and handed the rest up. This is **de-encapsulation**. The reply travels the whole way back, wrapped and unwrapped the same way.

![De-encapsulation at the server](diagrams/08-unwrap.svg)

## 6. The 4 layers the internet runs on: TCP/IP

The internet actually runs on **four layers**. This is the **TCP/IP model**, named after its two main protocols, TCP and IP. Its rules were written down in **RFC 1122**, "Requirements for Internet Hosts -- Communication Layers", October 1989 ([RFC 1122 §1.1.3](https://www.rfc-editor.org/rfc/rfc1122#section-1.1.3)). An RFC (Request for Comments) is a document of internet rules.

| TCP/IP layer | Job | Examples | Unit | Address |
|---|---|---|---|---|
| **Application** | what the apps say | HTTP, DNS, TLS | message | (names, paths) |
| **Transport** | app to app | TCP, UDP | segment / datagram | port |
| **Internet** | from one network to another | IP, routers | packet | IP address |
| **Link** | inside one network | WiFi, Ethernet | frame | MAC address |

**Why is TLS in Application?** Because TLS runs **on top of TCP, inside the app**, as a library: `curl --version` on the same Mac says `curl 8.16.0 (Darwin) libcurl/8.16.0 OpenSSL/3.5.5`, and OpenSSL is the TLS library curl uses.

## 7. The 7 layers interviews ask about: OSI

The "layer 4" and "layer 7" you hear in interviews come from the **OSI model** (Open Systems Interconnection), published by **ISO** (International Organization for Standardization) as **ISO 7498**, first edition **15 October 1984** ([the 1984 sample pages](https://cdn.standards.iteh.ai/samples/14252/1fe1c6781ca5453b8af9158d1e010e7f/ISO-7498-1984.pdf); today ISO/IEC 7498-1, the same text as [ITU-T X.200](https://www.itu.int/rec/T-REC-X.200/en)).

Its seven layers, from the bottom ([Cloudflare, What is the OSI model?](https://www.cloudflare.com/learning/ddos/glossary/open-systems-interconnection-model-osi/)):

| # | OSI layer | Job | Examples | Devices |
|---|---|---|---|---|
| 1 | **Physical** | turn bits into a signal | radio waves (WiFi), light (fibre), voltage (copper) | cables, hubs |
| 2 | **Data Link** | frames inside one network | Ethernet, WiFi, MAC | switch |
| 3 | **Network** | packets between networks | IP | router |
| 4 | **Transport** | app to app, end to end | TCP, UDP, ports | L4 load balancer, firewall |
| 5 | **Session** | open and close the conversation | (done by apps and TLS today) | |
| 6 | **Presentation** | get the data ready for the app | encryption, compression (making data smaller) | |
| 7 | **Application** | what the app says | HTTP, DNS | L7 load balancer, WAF |

A **switch** is the box in an office with all the cables in it. It reads the **MAC** on each frame and sends the frame out of the one port where that device sits ([Cloudflare, What is a network switch?](https://www.cloudflare.com/learning/network-layer/what-is-a-network-switch/)). That makes it a layer 2 device.

**How the two models line up:** TCP/IP's **Link** = OSI **1 and 2**; **Internet** = **3**; **Transport** = **4**; **Application** = the top **three** (5, 6, 7).

**Remember OSI from the bottom:** **P**lease **D**o **N**ot **T**hrow **S**amosa **P**akoda **A**way = Physical, Data Link, Network, Transport, Session, Presentation, Application.

**Which one is "real"?** OSI also came with its own protocols, but the internet ran on TCP/IP. Today OSI is the **common language** for teaching and for finding problems. In Cloudflare's words, the modern internet "does not strictly follow the OSI Model", but the model is "still very useful for troubleshooting network problems" ([Cloudflare](https://www.cloudflare.com/learning/ddos/glossary/open-systems-interconnection-model-osi/)).

![OSI vs TCP/IP](diagrams/09-osi-vs-tcpip.svg)

**And protocols like TLS do not fit one OSI layer neatly.** Its name says Transport. Its encryption is a Presentation job. Its handshake opens a secure conversation, which sounds like Session. In TCP/IP it is simply Application.

![Where TLS sits](diagrams/10-where-tls-sits.svg)

> **Beyond the video: even the TCP/IP rules say the fit is loose.** RFC 1122 says its Application layer "essentially combines the functions of the top two layers -- Presentation and Application -- of the OSI reference model" ([§1.1.3](https://www.rfc-editor.org/rfc/rfc1122#section-1.1.3)); the session work is done by the apps themselves and by TLS. That is why some books draw 5-7 → Application and others 6-7. In an interview, say "the common mapping is 5 to 7" and add that the line is fuzzy. Two more devices: a **hub** (now rare) is layer 1, it repeats every bit out of every port without reading anything; a **layer 3 switch** is a switch that can also route by IP. QUIC (Ep 4), which carries HTTP/3, mixes things up further: it runs over UDP and has TLS built in.

## 8. In practice: load balancers, firewalls, debugging

### L4 vs L7 load balancers

A **load balancer** is like the man at a restaurant's gate who sends every customer to a free table: it spreads requests over many servers behind **one address in front**.

- An **L4** (layer 4) load balancer looks only at the **IP addresses and ports**. It is **very fast**, but it does not know which page you asked for: the request inside is still encrypted.
- An **L7** (layer 7) load balancer **opens TLS** and **reads the HTTP request**. So it can send `/reels/...` requests to the reels servers and `/direct/...` requests to the messages servers (server groups: EXAMPLE), or choose by host name or headers.

![L4 vs L7 load balancer](diagrams/11-l4-vs-l7.svg)

On **AWS** (Amazon Web Services) these are two products. The **Network Load Balancer** "functions at the fourth layer" of the OSI model ([AWS docs](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html)); the **Application Load Balancer** "functions at the application layer, the seventh layer", and routes by path and host ([AWS docs](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)).

**Instagram uses both**, one after the other: Meta's open-source **Katran** is an L4 balancer that "operates on packets rather than serving application level requests" ([Meta Engineering, 22 May 2018](https://engineering.fb.com/2018/05/22/open-source/open-sourcing-katran-a-scalable-network-load-balancer/)), and it sits in front of Layer 7 load balancers ([Katran on GitHub](https://github.com/facebookincubator/katran)).

| | L4 load balancer | L7 load balancer |
|---|---|---|
| Reads | IP addresses, ports, protocol | the whole HTTP request: path, host, headers, cookies |
| Opens TLS? | no | yes, so it needs the site's certificate |
| Speed and cost | very fast, cheap per request | slower, more CPU per request |
| Can route `/reels` and `/direct` differently | no | yes |
| AWS | Network Load Balancer | Application Load Balancer |

> **Beyond the video: how an L4 balancer keeps a connection together.** All packets of one TCP connection must reach the same server, or the server sees bytes from a connection it never opened. So an L4 balancer picks the server from the connection's **5-tuple** (source IP, source port, destination IP, destination port, protocol), often with a hash, and every packet of that connection lands on the same server. An L7 balancer instead ends the client's TCP and TLS connection itself and opens its own to the server, which is why it can read, change and route each request.

### Firewalls and the WAF

A **firewall** is the society gate's guard. A normal firewall works at **layers 3 and 4**: it checks IP addresses, ports and the protocol, with rules like "allow TCP port 443, deny everything else" (EXAMPLE; [Cloudflare, What is a firewall?](https://www.cloudflare.com/learning/security/what-is-a-firewall/)). But an attack hidden **inside** an allowed request to port 443 goes straight through.

A **WAF** (Web Application Firewall) works at **layer 7**: it reads the whole HTTP request and catches attacks like **SQL injection**, where someone types a database command into a login form instead of a password, for example `' OR '1'='1` (EXAMPLE). SQL (Structured Query Language) is the database's language. Cloudflare calls a WAF "a protocol layer 7 defense (in the OSI model)" ([Cloudflare, What is a WAF?](https://www.cloudflare.com/learning/ddos/glossary/web-application-firewall-waf/)).

![Firewall vs WAF](diagrams/12-firewall-vs-waf.svg)

> **Beyond the video: a WAF is a second lock, not the fix.** The real fix for SQL injection is in the code: **parameterized queries** (the database gets the command and the user's text separately, so the text can never become a command). A WAF is a guard in front, for the mistakes you have not found yet. Also, newer firewalls ("next-generation" firewalls) can read the application layer too, which is why the video says "a normal firewall".

### Debugging layer by layer: 4 October 2021

Back to the outage. Check from the **bottom up**:

1. **Link**: WiFi was full. Fine.
2. **Internet**: YouTube played, so IP and routing to the rest of the internet worked. Fine.
3. **Application**: phones could not get the **IP address of instagram.com** at all. **DNS failed**. (DNS, Domain Name System, Ep 3, is the internet's contact list: name in, IP address out.) Resolvers around the world kept asking again; Cloudflare saw its DNS resolvers "handling 30x more queries than usual" ([Cloudflare](https://blog.cloudflare.com/october-2021-facebook-outage/)).

So it looked like a DNS problem. But Meta's post-mortem, written the **next day**, shows the cause was lower down ([Meta Engineering, "More details about the October 4 outage", 5 Oct 2021](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/)):

1. During routine maintenance, a command "unintentionally took down all the connections in our backbone network": the network that joins all of Meta's data centres.
2. Meta's DNS servers had a rule: if they cannot talk to the data centres, **stop telling routers the way to them** (they withdraw their route announcements, called BGP advertisements; BGP = Border Gateway Protocol).
3. So the lines for Meta's DNS servers **disappeared from the routing tables** of the internet (a routing table: which address goes which way, Ep 1).
4. The DNS servers were **still running**, but no road led to them.

**The error showed in DNS. The cause was in routing.** That is the point of thinking in layers: a symptom at one layer can come from a layer below it.

![The outage, layer by layer](diagrams/13-outage-debug.svg)

**Recap.** Sending, every layer adds a label; arriving, every layer removes its own. The internet runs on four layers (TCP/IP), and engineers call them by OSI's numbers.

## 9. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Common topic**: it appears on many interview preparation lists.
- **Our question**: written by us to test the idea.

The first three are the video's interview round. Try each one before you read the answer.

### From the video

**1. Explain all the OSI layers with the protocols of each layer, and OSI vs TCP/IP.**

*Reported · Amazon · System Development Engineer · on-campus, Oct 2022 · Round 3 (coding and CS fundamentals) · LeetCode Discuss, posted 21 Mar 2023.* The candidate listed "Explain the OSI model's all layers with protocols of each layer, OSI vs TCP/IP". [The post](https://leetcode.com/discuss/post/3324914/system-development-engineer-amazon-on-ca-7pg5/)

From the bottom: **1 Physical** (bits as signals: radio, light, voltage), **2 Data Link** (Ethernet and WiFi frames, MAC addresses, switches), **3 Network** (IP, routers), **4 Transport** (TCP, UDP, ports), **5 Session** (opening and closing the conversation), **6 Presentation** (encryption, compression), **7 Application** (HTTP, DNS).

**OSI vs TCP/IP:** TCP/IP does the same work in **four** layers: Link (OSI 1-2), Internet (3), Transport (4), Application (5-7). The internet runs on TCP/IP; OSI (ISO, 1984) is the reference model used to teach and to talk about problems, which is why we say "layer 4" and "layer 7". A strong answer adds that real protocols do not always fit OSI (TLS spans 4 to 6), and walks one request down the layers: 93 bytes → TLS 115 → TCP 135 → IP 155 → frame 173.

**2. Switch and router: which layer of the TCP/IP model do they work on?**

*Reported · Qualcomm · Software Engineer (full-time) · on-campus, Aug 2021 · Round 2 (Technical) · GeeksforGeeks.* The candidate was asked "What are a switch, hub, and router? What layer of the TCP/IP model are they related to?", and the difference between an IP address and a MAC address. [The post](https://www.geeksforgeeks.org/interview-experiences/qualcomm-fte-interview-experience-for-software-engineer-on-campus/)

- A **switch** reads the **MAC address** and sends a frame to the right device **inside one network**: the **Link** layer, OSI **layer 2**. It learns a MAC → port table.
- A **router** reads the **IP address** and sends the packet on to the **next network**: the **Internet** layer, OSI **layer 3**. It uses a routing table.
- (A **hub** just repeats every bit out of every port: OSI **layer 1**, Physical; in TCP/IP, part of Link.)
- That is why the **MAC changes at every hop** (every router builds a new frame), while the **IP stays the same end to end** (except where NAT rewrites it at home).

![Switch vs router](diagrams/14-switch-vs-router.svg)

**3. Which OSI layer are AWS's load balancers on?**

*Reported · LeadSquared · SRE (Site Reliability Engineer) Intern · Round 2 (Hiring Manager) · LeetCode Discuss, 21 Nov 2025* ("AWS load balancers and their OSI layers"). [The post](https://leetcode.com/discuss/post/7364549/leadsquared-sre-intern-interview-experie-mfse/)

The **Network Load Balancer** is **layer 4**: it looks only at IP and port, is very fast, and does not read the request. The **Application Load Balancer** is **layer 7**: it ends TLS, reads the HTTP request and picks servers by **path** or **host** (and headers). (AWS also has a Gateway Load Balancer, for passing traffic through security appliances, which works at layer 3.)

### More practice

**4. What is encapsulation? What does each layer call its piece of data?** *Common topic.* Each layer wraps what it got from above in its own header: Application → message, Transport → **segment** (TCP) or datagram (UDP), Internet → **packet**, Link → **frame**, Physical → bits. The receiver removes them in reverse order (de-encapsulation). Our 93-byte request leaves as a 173-byte frame (minimum sizes).

**5. The MAC address changes at every hop but the IP address does not. Why?** *Our question.* A MAC address only works inside one network (layer 2); each link needs a frame addressed to the next device. The IP address names the final destination (layer 3), so it stays in the packet the whole way. NAT at home is the one place where the source IP is rewritten.

**6. At which layer does TLS (HTTPS) work?** *Common topic.* In TCP/IP: Application (it runs on top of TCP, as a library inside the app). In OSI it does not fit one layer: its encryption is Presentation, its handshake is like Session, its name says Transport. Saying "between 4 and 7, usually put at 6, and here is why it is fuzzy" is a strong answer.

**7. When would you choose an L4 load balancer over an L7 one?** *Our question.* L4 when you need raw speed, very high traffic, or non-HTTP traffic (games, databases, anything over TCP or UDP), and do not need to read the request. L7 when you need to route by path or host, end TLS in one place, add headers, or block bad requests. Big sites use both: L4 in front, L7 behind (Instagram: Katran, then L7).

**8. What is the difference between a firewall and a WAF?** *Common topic.* A normal firewall filters by IP, port and protocol (layers 3-4). A WAF reads the HTTP request (layer 7) and blocks attacks inside allowed traffic, like SQL injection or cross-site scripting.

**9. WhatsApp and Instagram are down but YouTube works on your phone. How do you find the broken layer?** *Our question.* Go bottom-up: WiFi connected (Link ok); other sites load (Internet ok); does the name resolve (`dig instagram.com`, `nslookup`)? If DNS fails, check whether the DNS servers themselves are reachable: on 4 Oct 2021 they were running but their routes had been withdrawn, so the symptom was DNS and the cause was routing.

**10. What happens when you type a URL and press Enter?** *Common topic* (and the next question in the same Amazon interview). That is Ep 10: the layers of this episode, in the order they run, from the first DNS question to the page.

## 10. Try it yourself

1. **See the layers in one curl run.**

```bash
curl -4 -v --http1.1 -o /dev/null https://www.instagram.com/virat.kohli/
```

   Find the IP address (Internet layer), `port 443` and your own port (Transport), the `TLSv1.3` lines and the cipher (TLS), and the `>` request lines (Application). `-4` asks for IPv4; without it you may connect over IPv6.

2. **Count the bytes and build the labels in Python** (no network needed):

```python
import socket, struct

lines = ["GET /virat.kohli/ HTTP/1.1", "Host: www.instagram.com",
         "User-Agent: curl/8.16.0", "Accept: */*", ""]
request = "".join(line + "\r\n" for line in lines).encode()
print("request:", len(request), "bytes")              # 93

tls = 5 + len(request) + 1 + 16       # TLS 1.3: header, encrypted data, type, tag
tcp_header = struct.pack("!HHIIBBHHH",
    57534, 443,                       # source port, destination port
    1000, 5000,                       # sequence and ACK numbers (EXAMPLES)
    5 << 4, 0x18,                     # header = 5 words = 20 bytes; flags PSH + ACK
    65535, 0, 0)                      # window, checksum (0 here), urgent pointer
total = 20 + len(tcp_header) + tls
ip_header = struct.pack("!BBHHHBBH4s4s",
    (4 << 4) | 5, 0, total,           # version 4, header 5 words = 20 bytes; length
    0, 0,                             # identification, flags + fragment offset
    64, 6, 0,                         # TTL 64, protocol 6 = TCP, checksum (0 here)
    socket.inet_aton("192.168.1.10"),   # from (EXAMPLE)
    socket.inet_aton("57.144.210.34"))  # to
print("TLS record :", tls)                                  # 115
print("TCP segment:", len(tcp_header) + tls)                # 135 (header 20)
print("IP packet  :", total, "header", len(ip_header))      # 155 (header 20)
print("frame      :", total + 14 + 4)                       # 173 (Ethernet 14 + FCS 4)
```

3. **Your MAC address and your router's.** macOS: `ifconfig en0 | grep ether`; Linux: `ip link`; Windows: `ipconfig /all`. Then `arp -a` lists the IP and MAC addresses your computer has learned on your network, the router's among them. Turn the private WiFi address off and on in your phone's WiFi settings and watch its MAC change.

4. **Watch the hops.** `traceroute -n www.instagram.com` (macOS, Linux) or `tracert -d www.instagram.com` (Windows). It sends packets with TTL 1, 2, 3...; each router where the TTL runs out answers, so you see the routers one by one. Lines with `* * *` are routers that do not answer.

5. **See the wrappers on the wire.** Install Wireshark, start a capture, open the profile, and click one packet: the details pane lists the layers as a tree (Frame, Ethernet II, Internet Protocol Version 4, Transmission Control Protocol, Transport Layer Security), each with its own fields. On the command line: `sudo tcpdump -i en0 -n -e -c 5 host www.instagram.com` (`-e` prints the MAC addresses).

6. **Find the broken layer.** On a working connection, run the bottom-up checklist from section 8 once: is the WiFi connected, does `ping 1.1.1.1` answer (Internet), does `nslookup instagram.com` give an address (DNS), does `curl -I https://www.instagram.com` give a status line (Application)?

## 11. One-page revision

- **Layers** = a courier: letter (request) → envelope name (port) → box address (IP) → vehicle (frame, next stop only). Each layer one job, trusts the one below; change one (WiFi → cable), the rest stay.
- **Request** = 4 lines + empty line, every line ends `\r\n`: 28 + 25 + 25 + 13 + 2 = **93 bytes**.
- **Encapsulation** (minimum sizes): TLS 5 + 1 + 16 tag = 22 → **115** · TCP 20 (ports 57534 → 443, seq, ack) → **135 segment** · IPv4 20 (from, to, protocol 6 = TCP, 17 = UDP, TTL 64) → **155 packet** · Ethernet 14 (6 to + 6 from + 2 type 0x0800) + FCS 4 → **173 frame**. 80 bytes of labels.
- **MAC** = Media Access Control, 48 bits = 6 bytes in hex; first 3 bytes = maker's prefix (IEEE). Frame "to" = the next device only. Phones use a private MAC per WiFi.
- **Hop by hop**: new frame and new MACs at every router; the IP packet is the same end to end; TTL −1 per router; NAT at the home router rewrites the source address and port.
- **De-encapsulation**: FCS check (no match → dropped) → IP: to me, protocol 6 → TCP: port 443, order → TLS: decrypt, tag ok → the same 93 bytes.
- **TCP/IP (RFC 1122, 1989), 4 layers**: Link (WiFi, Ethernet, MAC) · Internet (IP, routers) · Transport (TCP, UDP, ports) · Application (HTTP, DNS, TLS). Named after TCP and IP. TLS = a library in the app (curl → OpenSSL).
- **OSI (ISO 7498, 15 Oct 1984), 7 layers**: 1 Physical · 2 Data Link · 3 Network · 4 Transport · 5 Session · 6 Presentation · 7 Application. **Please Do Not Throw Samosa Pakoda Away.** Mapping: 1-2 Link, 3 Internet, 4 Transport, 5-7 Application. Teaching and troubleshooting language; TLS fits no single layer.
- **Devices**: hub L1 · switch L2 (MAC → port) · router L3 (routing table) · L4 load balancer · L7 load balancer / WAF.
- **L4 vs L7 load balancer**: IP + port, fast, blind to the page vs opens TLS, reads path/host/headers. AWS NLB = L4, ALB = L7. Instagram: Katran (L4) in front of L7.
- **Firewall vs WAF**: IP + port (L3-4), "allow TCP 443" vs reads the HTTP request (L7), stops SQL injection (`' OR '1'='1`).
- **4 Oct 2021**: WhatsApp, Instagram, Facebook down ~6 hours (9:10 PM-2:58 AM IST). Link ok, Internet ok, DNS failed. Cause: a maintenance command cut Meta's backbone → its DNS servers withdrew their routes (BGP) → no road to them. Symptom DNS, cause routing.
- Next: Ep 10. You type a URL and press Enter: in what order do all these layers run, from the first DNS question to the page?

## Sources

- The outage: Cloudflare, [Understanding how Facebook disappeared from the Internet](https://blog.cloudflare.com/october-2021-facebook-outage/) (4 Oct 2021) · Meta Engineering, [More details about the October 4 outage](https://engineering.fb.com/2021/10/05/networking-traffic/outage-details/) (Santosh Janardhan, 5 Oct 2021)
- Layers and models: [RFC 1122, Requirements for Internet Hosts -- Communication Layers](https://www.rfc-editor.org/rfc/rfc1122) (Oct 1989, §1.1.3) · ISO 7498:1984, OSI Basic Reference Model, [sample pages](https://cdn.standards.iteh.ai/samples/14252/1fe1c6781ca5453b8af9158d1e010e7f/ISO-7498-1984.pdf) · [ITU-T X.200](https://www.itu.int/rec/T-REC-X.200/en) · Cloudflare Learning Center, [What is the OSI model?](https://www.cloudflare.com/learning/ddos/glossary/open-systems-interconnection-model-osi/) · Wikipedia, [Internet protocol suite](https://en.wikipedia.org/wiki/Internet_protocol_suite)
- The wrappers: [RFC 9112 §2.1, HTTP/1.1 message format](https://www.rfc-editor.org/rfc/rfc9112#section-2.1) · [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) (§5.1-5.2) · [RFC 8439, ChaCha20 and Poly1305](https://www.rfc-editor.org/rfc/rfc8439) (§2.8) · [RFC 9293, TCP](https://www.rfc-editor.org/rfc/rfc9293) (§3.1, §3.4) · [RFC 791, IP](https://www.rfc-editor.org/rfc/rfc791) (§3.1) · [IANA Protocol Numbers](https://www.iana.org/assignments/protocol-numbers/) · [RFC 7042, IANA and IEEE 802 parameters](https://www.rfc-editor.org/rfc/rfc7042) · [RFC 894, IP over Ethernet](https://www.rfc-editor.org/rfc/rfc894) · [RFC 826, ARP](https://www.rfc-editor.org/rfc/rfc826) · [RFC 1918, private addresses](https://www.rfc-editor.org/rfc/rfc1918) · NetApp KB, [What are the ethernet CRCs and how they work](https://kb.netapp.com/onprem/ontap/hardware/What_are_the_ethernet_CRCs_and_how_they_work)
- Private MAC addresses: Apple, [Use private Wi-Fi addresses on Apple devices](https://support.apple.com/en-us/102509) · Android, [MAC randomization behavior](https://source.android.com/docs/core/connect/wifi-mac-randomization-behavior)
- Devices and practice: Cloudflare, [What is a network switch?](https://www.cloudflare.com/learning/network-layer/what-is-a-network-switch/) · [What is a firewall?](https://www.cloudflare.com/learning/security/what-is-a-firewall/) · [What is a WAF?](https://www.cloudflare.com/learning/ddos/glossary/web-application-firewall-waf/) · AWS, [What is a Network Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html) · [What is an Application Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) · Meta Engineering, [Open-sourcing Katran, a scalable network load balancer](https://engineering.fb.com/2018/05/22/open-source/open-sourcing-katran-a-scalable-network-load-balancer/) (22 May 2018) · [Katran on GitHub](https://github.com/facebookincubator/katran)
- Real capture: `curl -4 -v --http1.1 -o /dev/null https://www.instagram.com/virat.kohli/` (curl 8.16.0 with OpenSSL 3.5.5, Sat 28 Nov 2026, 10:16 AM IST): the request lines, the cipher, the server address and the laptop's port 57534. The byte counts were checked with Python.
- Interview write-ups: [Amazon System Development Engineer, LeetCode Discuss](https://leetcode.com/discuss/post/3324914/system-development-engineer-amazon-on-ca-7pg5/) · [Qualcomm Software Engineer, GeeksforGeeks](https://www.geeksforgeeks.org/interview-experiences/qualcomm-fte-interview-experience-for-software-engineer-on-campus/) · [LeadSquared SRE Intern, LeetCode Discuss](https://leetcode.com/discuss/post/7364549/leadsquared-sre-intern-interview-experie-mfse/)
- The courier, the laptop and router addresses, the MAC addresses, the `/reels` and `/direct` server groups, the firewall rule and the login form are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table of 28 November 2026. The diagrams are drawn by `tools/diagrams_ep09.py`.
