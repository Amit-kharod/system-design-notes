# Episode 11: Latency & Throughput

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 11, the first episode of Module 2 ("The front door"). The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [Latency vs Throughput Explained (System Design Ki Pathshala Ep 11)](https://youtu.be/Uk0eiJr6R7w), public from Wed 9 Dec 2026, 8:30 PM IST
- PDF of these notes: [ep11-latency-throughput.pdf](ep11-latency-throughput.pdf)
- Previous episode: [Ep 10: What Happens When You Type a URL](../ep10-type-a-url/README.md) · Next: [Ep 12: Vertical vs Horizontal Scaling](../ep12-scaling/README.md)

The running example is real: the same home WiFi and the same laptop as before (a Mac with an Apple M4 chip, macOS 15.6.1), and two real servers of AWS (Amazon Web Services): one in its **Mumbai** region (`ap-south-1`) and one in its **US East, N. Virginia** region (`us-east-1`). Both are AWS's public DynamoDB endpoints, which answer `GET /ping` (behind each name sits a group of AWS machines; we call it "the server" to keep it simple). Every network number was measured from this Mac on **Sat 28 Nov 2026, 10:43-11:00 AM IST** with `ping`, `traceroute`, `curl`, a small Python script and macOS's own `networkQuality` test. The RAM and SSD numbers come from two small C programs run on the same Mac the same morning. Things marked **EXAMPLE** are made up to explain an idea: the highway's times and car counts, the 1,000 MB movie, the 100 requests, the chai stall, the photo on the CDN, and the numbers in the interview questions.

## In one minute

- **Latency** = how long one request takes: from sending it to getting the answer. From the same home, a small packet took **22 ms** to AWS Mumbai and back, and **236 ms** to AWS Virginia and back (ms = millisecond = 1/1,000 of a second). The only difference is **distance**.
- **Bandwidth** = the most data a line can carry per second (its capacity). **Throughput** = what actually gets done per second. On a highway: one car's 2 hours is latency, 3 lanes × 1,000 cars an hour is bandwidth, the 2,000 cars that really arrived is throughput. **More lanes do not make one car faster.**
- **Bits vs bytes**: a plan's "speed" is capacity in **Mbps** (megabits per second); downloads show **MB/s** (megabytes). 1 byte = 8 bits, so the home line's **74 Mbps** is about **9 MB/s**.
- **One connection to Mumbai**: each request 23 ms, so about **43 requests a second**. **Ten connections**: each request still 23 ms, **423-431 a second**. More lanes raise throughput, latency stays, **until the capacity runs out**: then packets wait in line (**queueing**) and latency climbs. The home line: **8 ms** idle, **237 ms** when full.
- **Physics sets a floor**: light in glass fibre covers about **200 km in a millisecond**. Mumbai to Virginia is about **13,000 km**: 65 ms one way, **about 130 ms** there and back, whatever you spend. **ping** tells how long a round trip takes; **traceroute** shows the routers on the way (Tata Communications' in London and New York).
- **A new connection costs 3 round trips**: the TCP handshake, the TLS handshake, then the request itself. A fresh request took **≈ 75 ms** from Mumbai and **≈ 715 ms** from Virginia, about 3 × the ping. On a connection that stays open, the next one took **≈ 240 ms**.
- **Averages lie**: 100 requests can average 200 ms while not one of them took 200 ms. Engineers sort the requests and read **percentiles**: **p50** (the median), **p95**, **p99**. The slow end is **tail latency**. If a page needs 100 servers and each is slow 1 time in 100, then **1 − 0.99¹⁰⁰ ≈ 63 %** of pages are slow ("The Tail at Scale", Google, 2013).
- **Numbers to know** (measured): a RAM read **≈ 90 ns**, an SSD read **≈ 65 µs**, about **700×** slower. If RAM took 1 second: SSD about **12 minutes**, a round trip to Mumbai about **3 days**, to Virginia about **a month**. That is why we cache.
- **What is fast?** Up to **0.1 s** feels instant, up to **1 s** keeps the flow of thought (Jakob Nielsen). Google, 2009: **400 ms** more delay → **0.59 %** fewer searches.
- **Little's Law**: requests in flight = throughput × latency (50 a second × 0.2 s = 10 at once).

## 1. 22 ms vs 236 ms

From the laptop on home WiFi, a small **packet** (a small piece of data) went to a **server** (the computer that answers) in America and came back. That took **236 milliseconds**. To a server in Mumbai: **22**.

Same home, same WiFi, same laptop. The only difference is the **distance**. This time is called **latency**.

![22 ms to Mumbai, 236 ms to Virginia](diagrams/01-22-vs-236.svg)

The numbers come from `ping` (section 6), run twice that morning:

| Run | Mumbai min / avg / max | Virginia min / avg / max |
|---|---|---|
| 10:43 AM, 10 pings | 21.18 / 22.05 / 23.54 ms | 235.94 / 236.25 / 236.77 ms |
| 10:59 AM, 30 pings | 21.950 / **22.431** / 24.363 ms | 235.051 / **235.554** / 237.343 ms |

No packet was lost, and the times hardly move: the distance does not change between pings.

**The question of this episode.** An app's average response time is 200 ms, yet its users say it feels slow. Why? The answer is in section 9.

## 2. Three words: latency, bandwidth, throughput

Take a real road: the **Yamuna Expressway** from Greater Noida to Agra, **165 km** long, with **6 lanes**, 3 each way ([YEIDA](https://www.yamunaexpresswayauthority.com/About-Us/Overview), the Yamuna Expressway Industrial Development Authority). The times and car counts below are **EXAMPLES**.

| Word | On the road (EXAMPLE) | On the internet |
|---|---|---|
| **Latency** | one car takes **2 hours** to reach Agra | the time from sending a request to getting the answer |
| **Bandwidth** | each lane carries at most 1,000 cars an hour: **3 × 1,000 = 3,000 cars an hour** | the line's capacity: the most data it can carry per second |
| **Throughput** | a jam at the toll plaza: only **2,000 cars** reached Agra in the hour | what actually got through per second: data, or requests finished |

![Latency, bandwidth and throughput on a highway](diagrams/02-highway.svg)

**Now make it 6 lanes towards Agra.** The capacity doubles to 6,000 cars an hour. But one car **still needs 2 hours**. Bandwidth went up; latency did not come down.

Ilya Grigorik's book *High Performance Browser Networking* defines the two network words this way ([HPBN, ch. 1](https://hpbn.co/primer-on-latency-and-bandwidth/)):

- **latency**: "The time from the source sending a packet to the destination receiving it";
- **bandwidth**: "Maximum throughput of a logical or physical communication path".

Strictly, that latency is **one way**. In practice, tools and engineers mostly quote the **round trip** (there and back, RTT = round-trip time), because that is what the user waits for. This episode does the same.

## 3. Bits and bytes: Mbps vs MB/s

Everything in a computer is made of 0s and 1s. One 0 or one 1 is a **bit**. **1 megabit** = 10,00,000 bits (10 lakh, 10⁶; [NIST](https://physics.nist.gov/cuu/Units/binary.html), the US National Institute of Standards and Technology: for data rates, mega means 10⁶).

macOS has its own internet test, `networkQuality`. On the home line it said:

```text
Downlink capacity: 73.551 Mbps
Uplink capacity: 84.010 Mbps
```

**Mbps** = megabits per second. The macOS manual calls it the "maximal capacity (often described as speed)". So the "100 Mbps speed" on an internet plan is the **capacity**, the bandwidth. It is **not** latency.

**A byte is 8 bits** (NIST: "1 B = 2³ bit = 8 bit"), and a download bar shows **MB**, megabytes. So divide by 8:

- 74 Mbps ÷ 8 ≈ **9 MB a second** (73.551 ÷ 8 = 9.19);
- a **1,000 MB movie** (EXAMPLE) = 8,000 megabits; 8,000 ÷ 74 ≈ **108 seconds**, about **2 minutes**, if you get the full capacity.

![Megabits in the plan, megabytes on the download bar](diagrams/03-bits-and-bytes.svg)

**Remember:** the plan counts **bits**, the download bar counts **bytes**: a difference of 8.

## 4. Connections and requests per second

Asking a server for something over the internet is a **request**. For a server:

- **latency** = the time from sending a request to getting its answer;
- **throughput** = how many requests are finished **per second** (requests per second, often written RPS).

A small Python script (`lanes.py`, standard library only) opened **keep-alive HTTPS connections** to the Mumbai server, warmed each one up, then sent `GET /ping` on all of them in a loop for 6 seconds and recorded every request's time.

**One connection = one lane.** Requests go one after another: each one took about **23 ms**, so one second (1,000 ms) fits 1,000 ÷ 23 ≈ **43** requests.

**Ten connections = ten lanes.** Each request **still took about 23 ms**, but now **423-431 requests finished a second**. Ten lanes, ten times the throughput, the same latency.

![One lane vs ten lanes](diagrams/04-lanes.svg)

The full measurement (p50 and p95 are explained in section 9):

| Server, time | Connections | Requests a second | p50 | p95 | p99 |
|---|---|---|---|---|---|
| Mumbai, 10:49 AM | 1 | 43.5 | 22.7 ms | 24.1 ms | 25.9 ms |
| Mumbai, 10:49 AM | 10 | 431.2 | 22.8 ms | 25.3 ms | 29.0 ms |
| Mumbai, 11:00 AM | 1 | 42.8 | 23.1 ms | 24.5 ms | 26.9 ms |
| Mumbai, 11:00 AM | 10 | 422.7 | 23.2 ms | 25.8 ms | 28.6 ms |
| Virginia, 10:49 AM | 1 | 4.1 | 239.2 ms | 285.6 ms | 285.8 ms |
| Virginia, 10:49 AM | 10 | 38.0 | 275.6 ms | 296.1 ms | 304.0 ms |
| Virginia, 11:00 AM | 1 | 3.8 | 278.9 ms | 285.9 ms | 289.2 ms |
| Virginia, 11:00 AM | 10 | 39.4 | 238.8 ms | 296.2 ms | 299.2 ms |

**Look at Virginia.** One connection gives only about **4 requests a second**, because each one takes about 240 ms: 1,000 ÷ 240 ≈ 4.2. When requests wait for each other, **latency caps throughput**. That is one reason a far server feels slow even on a fast line.

## 5. Queueing: when the capacity runs out

Latency stays the same **only while there is capacity left**.

Back to the toll plaza: more cars arrived than the toll could serve, so every car had to **wait in line for its turn**. That wait is called **queueing**. The wait grew, so each car's total time, its latency, grew too. HPBN calls it **queuing delay**: "the amount of time the incoming packet is waiting in the queue until it can be processed" ([HPBN, ch. 1](https://hpbn.co/primer-on-latency-and-bandwidth/)).

On the internet, packets wait in the same kind of lines, in front of the **routers** on the way (section 6). The same `networkQuality` run showed it on the home line:

```text
Idle Latency: 7.714 milliseconds
Responsiveness: Medium (236.958 milliseconds | 253 RPM)
```

- **Idle**: with nothing else running, a round trip to a nearby test server took about **8 ms**.
- **Under load**: the test then filled the line with big downloads and uploads at the same time. The same round trip became **237 ms**, about as long as the trip to America. **RPM** = round trips per minute under load ("the number of roundtrips completed per minute (RPM) under working conditions", says `man networkQuality`): 60,000 ms ÷ 253 ≈ 237 ms each.

![Queueing: idle vs full](diagrams/05-queueing.svg)

**Recap.** While there is capacity left, more lanes raise throughput and latency stays the same. When the capacity fills up, queueing makes latency go up. And even with no line at all, latency is never zero: the **distance** is in it, and that part has a floor (section 7).

> **Beyond the video: why latency shoots up before 100 %.** Queueing theory has a simple model, one server with random arrivals (the M/M/1 queue). If one request takes S to serve and the server is busy a fraction ρ of the time (its utilisation), the average time in the system is **S ÷ (1 − ρ)** ([Wikipedia, M/M/1 queue](https://en.wikipedia.org/wiki/M/M/1_queue)). At 50 % busy that is 2 × S, at 90 % 10 × S, at 99 % 100 × S. Real systems are not exactly this model, but the shape holds: the last few percent of capacity cost the most latency. That is why teams plan servers to run well below full.

## 6. Ping, round trips and traceroute

Both servers belong to **AWS**, Amazon Web Services, which rents out servers to companies ("the on-demand delivery of IT resources over the Internet with pay-as-you-go pricing", [AWS](https://aws.amazon.com/what-is-cloud-computing/)). AWS groups its data centres into **regions**; their codes are `ap-south-1` = Asia Pacific (Mumbai) and `us-east-1` = US East (N. Virginia) ([AWS Regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)).

**ping** sends the server a small packet (an ICMP "echo", [RFC 792](https://www.rfc-editor.org/rfc/rfc792); ICMP = Internet Control Message Protocol), and the server sends it straight back (an "echo reply"). ping prints the time. That whole trip there and back is a **round trip**: the 236 and the 22 were both round-trip times.

```bash
ping -c 30 -i 0.3 dynamodb.us-east-1.amazonaws.com
```

```text
round-trip min/avg/max/stddev = 235.051/235.554/237.343/0.485 ms
```

The **ping** in the corner of an online game's screen is the same thing: the round trip from your phone to the game's server. Riot Games' tech blog: "This round trip network traffic timing is measured as "ping" (a.k.a latency)" ([Riot Games, 17 May 2022](https://lolesports.com/en-US/news/riot-games-tech-blog-artificial-latency-for-remote-competitors)).

**Which way did the packet go?** On the way there are many **routers**: machines that read the address on a packet and pass it to the next router ([RFC 1812 §1](https://www.rfc-editor.org/rfc/rfc1812)). The tool **traceroute** shows them. It sends packets with TTL 1, 2, 3... (Time To Live, lowered by 1 at each router, Ep 9); the router where the TTL runs out sends back an error, and so gives away its name.

```bash
traceroute -I -q 2 -w 3 -m 12 dynamodb.us-east-1.amazonaws.com
```

On the way to Virginia:

| Hop | Router | Where |
|---|---|---|
| 7 | `if-bundle-30-2.qcore4.ldn-london.as6453.net` | London |
| 8 | `if-bundle-14-2.qcore1.nto-newyork.as6453.net` (UDP run) | New York |
| 9-10 | `…qcore1.n75-newyork.as6453.net`, `…qhar1.n75-newyork.as6453.net` | New York |

The early hops (the home router and the ISP's own routers) are left out on purpose. **AS6453** is the network of **Tata Communications** (ARIN whois: "TATA COMMUNICATIONS (AMERICA) INC"; AS = Autonomous System, one organisation's network on the internet). Tata Communications is an **Indian company**, based in Mumbai, with its own undersea cables around the world ([its press release, 22 Mar 2012](https://www.tatacommunications.com/press-release/tata-communications-completes-worlds-first-wholly-owned-cable-network-ring-around-world)).

![ping and traceroute](diagrams/06-ping-traceroute.svg)

One warning: the **times** traceroute prints next to each router are how long that router took to answer, which is not the same as where it sits on the path (routers answer such errors slowly and at low priority). Use traceroute for the **names**, ping for the **time**.

**Recap. ping** says how long a round trip takes. **traceroute** says which way the packet went.

## 7. The speed of light: a floor no money can lower

**Mumbai to Virginia is about 13,000 km** in a straight line (12,854 km from Mumbai to Ashburn, Virginia, along the Earth's surface; via London and New York in straight legs, 13,112 km).

That far, data travels in **fibre optic cables** under the sea: threads of glass as thin as a hair, in which the data moves as **light** (see the [Submarine Cable Map](https://www.submarinecablemap.com/)).

- Light covers about **3,00,000 km a second** in empty space.
- In glass it is slower: about **2,00,000 km a second** = **200 km in one millisecond**. HPBN: the refractive index of fibre is "between 1.4 to 1.6", so "the speed of light in fiber is around 200,000,000 meters per second" ([HPBN, ch. 1](https://hpbn.co/primer-on-latency-and-bandwidth/)). Corning's SMF-28e+ fibre gives a group index of 1.4682: 2,99,792 ÷ 1.4682 ≈ 2,04,190 km a second.

**Worked example.** 13,000 km ÷ 200 km per ms = **65 ms** one way, and 65 back: **about 130 ms** for a round trip. A round trip between these two cities **cannot** be faster, however much money you spend. (On the exact 12,854 km: 2 × 12,854 ÷ 2,00,000 = 128.5 ms.)

![Physics sets a floor](diagrams/07-speed-of-light.svg)

**Then why 236?** The cable does not run in a straight line, packets wait a little at the routers on the way, and there is the leg from home to the first big router. HPBN splits a packet's time into four parts:

| Delay | What it is | In our 236 ms |
|---|---|---|
| **Propagation** | the time to travel the distance at the speed of light in the medium | the biggest part: at least 128.5 ms, more on the real cable path |
| **Transmission** | the time to put all the packet's bits onto the line | tiny for a small ping packet |
| **Processing** | the time a router takes to read the header and pick the way | microseconds per router |
| **Queuing** | the time waiting in a router's line (section 5) | small when the path is quiet |

## 8. A real request: three round trips

Ping is a tiny packet. Now a **real request**: `curl` (a tool that sends requests from the terminal) on a **new connection**, timing everything from sending to the full answer:

```bash
curl -s -o /dev/null -w 'dns %{time_namelookup} tcp %{time_connect} tls %{time_appconnect} ttfb %{time_starttransfer} total %{time_total}\n' https://dynamodb.us-east-1.amazonaws.com/ping
```

Six runs each, a new connection every time:

| Server | Ping (round trip) | New connection, whole request | Ratio |
|---|---|---|---|
| AWS Mumbai | 22 ms | **≈ 75 ms** (74-80 ms) | ≈ 3.4 × |
| AWS Virginia | 236 ms | **≈ 715 ms** (689-733 ms) | ≈ 3.0 × |

**Why 3 times the ping?** Because on a new connection two jobs come before the real request, and each job costs one round trip.

**1. Open the connection: the TCP handshake** (TCP = Transmission Control Protocol, Ep 4). The laptop asks "connect?" (SYN), the server says "yes, come in" (SYN-ACK), the laptop says "ok" (ACK) ([RFC 9293 §3.5](https://www.rfc-editor.org/rfc/rfc9293#section-3.5)). Three small messages, like a handshake before you talk. The first two make one round trip; the third goes out together with whatever comes next.

**2. Lock the connection: the TLS handshake** (TLS = Transport Layer Security, Ep 8), so that nobody on the way can read the data. The two sides exchange a few messages and from them make a **fresh secret key** that only these two have; all data after that is locked with it. In TLS 1.3 this takes **one round trip** ([RFC 8446 §2](https://www.rfc-editor.org/rfc/rfc8446#section-2)).

**3. The request itself**: the third round trip carries the request and brings back the answer.

![Three round trips on a new connection](diagrams/08-three-round-trips.svg)

**The arithmetic.** Virginia: 3 × 236 ≈ 708 ms, and we measured ≈ 715. Mumbai: 3 × 22.4 = 67 ms of round trips in a 75 ms total; the few extra ms are the server's own work and small delays on the laptop.

**On a connection that stays open**, the handshakes are already done, so the next request needs only **one** round trip. To Virginia that was **≈ 240 ms** instead of 715: p50 239.2 ms on one kept-open connection (section 4), and 20 requests on one curl connection took 5.216 s in all: (5.216 − 0.715) ÷ 19 ≈ 237 ms each after the first.

**Recap.** A request's latency = **its round trips + the server's own work**. Each round trip is mostly **distance**, and a new connection costs **three** round trips, not one.

> **Beyond the video: the bandwidth-delay product, or why a big download from far away starts slowly.** TCP may only have a limited amount of data "in flight" (sent but not yet acknowledged): its **window**. HPBN defines the **bandwidth-delay product** as the "product of data link's capacity and its end-to-end delay", that is, "the maximum amount of unacknowledged data that can be in flight at any point in time" ([HPBN, ch. 2](https://hpbn.co/building-blocks-of-tcp/)). To fill our 74 Mbps line from Virginia, about 73,551,000 bits × 0.236 s ÷ 8 ≈ **2.2 MB** must be in flight. The original TCP window field has 16 bits, so at most **65,535 bytes**; with that window one connection could reach at most 65,535 × 8 ÷ 0.236 s ≈ **2.2 Mbps** to Virginia but ≈ **23.8 Mbps** to Mumbai (÷ 0.022 s): the same window, ten times the throughput, only because the round trip is shorter. Window scaling ([RFC 7323](https://www.rfc-editor.org/rfc/rfc7323)) lifts the limit to about 1 GB. But a new connection still starts small (an initial window of about 10 segments, [RFC 6928](https://www.rfc-editor.org/rfc/rfc6928)) and grows once per round trip (slow start), so a far server needs more time to reach full speed. Bandwidth and latency are separate words, but throughput depends on both.

## 9. Averages lie: percentiles

Back to the question from section 1. Say your app gets **100 requests** (EXAMPLE):

| Requests | Each took | Together |
|---|---|---|
| 80 | 100 ms | 8,000 ms |
| 15 | 300 ms | 4,500 ms |
| 4 | 1 s | 4,000 ms |
| 1 | 3.5 s | 3,500 ms |
| **100** | | **20,000 ms** |

20,000 ms ÷ 100 = **200 ms average**. The dashboard says all is well. But **not one request took 200 ms**, and **5 users waited 1 second or more**.

So engineers look at **percentiles** instead of the average. Put all the requests in a line from the fastest to the slowest:

- **p50** (the 50th percentile) = the time of the **50th** request = **100 ms**. Half the requests took this long or less. It is also called the **median**. (Here 80 of the 100 are at or under 100 ms.)
- **p95** = the **95th** request = **300 ms**: one request in 20 is slower than this.
- **p99** = the **99th** request = **1 s**: one request in 100 is slower than even this.

The slow requests at the end of the line are the **tail**, and their times are **tail latency**. The average hides them. The Google SRE book (SRE = Site Reliability Engineering) says "we generally prefer to work with percentiles rather than the mean", because "a simple average can obscure these tail latencies" ([Google SRE book, ch. 4](https://sre.google/sre-book/service-level-objectives/)).

![100 requests sorted, with p50, p95 and p99](diagrams/09-percentiles.svg)

**Recap.** The average mixes everything together. **p50** tells you what a typical request takes; **p99** is the time within which 99 of 100 requests finish.

The way used here is the **nearest rank**: sort, then take the value at rank p % × n, rounded up. Some tools interpolate between neighbours instead (Python's `statistics.quantiles`), which can differ a little on small data; compare numbers made the same way.

> **Beyond the video: you cannot average percentiles.** Two servers each get 1,000 requests (EXAMPLE). Server A: 980 take 10 ms and 20 take 20 ms, so its p99 (the 990th) is **20 ms**. Server B has a problem: 950 take 10 ms and 50 take 2 s, so its p99 is **2,000 ms**. The "average p99" is (20 + 2,000) ÷ 2 = **1,010 ms**. The real p99 of all 2,000 requests is the 1,980th: 1,950 requests are fast, so the 1,980th is one of B's slow ones, **2,000 ms**. The average was off by half. Prometheus's docs say it plainly: "aggregating the precomputed quantiles from a summary rarely makes sense" ([Prometheus, Histograms and summaries](https://prometheus.io/docs/practices/histograms/)). The fix: keep **counts per bucket** on every server, **add the counts**, then work out the percentile from the total (interview question 2 shows how).

> **Beyond the video: coordinated omission, when the test hides the tail.** A simple load test sends a request, waits for the answer, then sends the next. If the server freezes for 1.4 seconds, the tester also stops, so it records **one** slow request, while real users, who do not wait for each other, would have sent hundreds during the freeze. The slow time is under-counted, and p99 looks healthy. This is called **coordinated omission**. The README of Gil Tene's load tester wrk2 shows it: with a 1.4-second freeze, the corrected p99 was **1.27 s**, the uncorrected one **6.04 ms** ([wrk2 on GitHub](https://github.com/giltene/wrk2)). wrk2's fix: send at a fixed rate and measure each request "from the time the transmission *should* have occurred". (Our `lanes.py` also waits for each answer; that is fine for a quiet server, but not for measuring a server under trouble.)

## 10. The tail at scale: why big companies watch p99

"It's only 1 in 100", you might say. Google's 2013 paper **"The Tail at Scale"** answers that (Jeffrey Dean and Luiz André Barroso, Communications of the ACM 56(2):74-80, Feb 2013; ACM = Association for Computing Machinery; [the paper](https://www.barroso.org/publications/TheTailAtScale.pdf)).

**A family going to a wedding**: everyone sits in the car, and the car leaves only when the **last** person is ready. A web page is the same: it is built from the data of many servers, and it waits for the **slowest** one.

And pages really do call that many. In 2006 Amazon's CTO (Chief Technology Officer) Werner Vogels said: "If you hit the Amazon.com gateway page, the application calls more than 100 services to collect data and construct the page for you" ([ACM Queue, May 2006](https://queue.acm.org/detail.cfm?id=1142065)).

The paper's example: each server **usually answers in 10 ms**, but **1 time in 100 it takes 1 second**. "If a user request must collect responses from 100 such servers in parallel, then **63%** of user requests will take more than one second."

**Why 63 %? Step by step:**

1. **One server**: fast 99 times in 100. The chance it is fast is 99 % = **0.99**.
2. **Two servers**, and the page is fast only if **both** are fast. In 99 pages of 100 the first server was fast; in about 1 of those 99 the second one was slow. Both fast: about **98 pages**: 0.99 × 0.99 = **0.9801**.
3. **Every server multiplies by 0.99 again.** With 100 servers: 0.99¹⁰⁰ = **0.366**.
4. So only **37 %** of pages had all servers fast. In the other **63 %** at least one server was slow, and the page waited for it.

| Servers per page | All fast (0.99ⁿ) | Page slow (1 − 0.99ⁿ) |
|---|---|---|
| 1 | 0.99 | 1 % |
| 2 | 0.98 | 2 % |
| 10 | 0.904 | 9.6 % |
| 50 | 0.605 | 39.5 % |
| 100 | 0.366 | **63.4 %** |

![The tail at scale](diagrams/10-tail-at-scale.svg)

**That is why big companies watch p99, not the average**: when one user action touches many servers, one server's rare slow moment becomes the common case for users.

> **Beyond the video: more from the paper.** Even if only **1 request in 10,000** is slow on one server, a service with **2,000** such servers "will see almost one in five user requests taking more than one second" (1 − 0.9999²⁰⁰⁰ = 18.1 %). In a real Google service, the p99 for **one** leaf server to answer was **10 ms**, but the p99 for **all** of them to answer was **140 ms**. One cure the paper describes is **hedged requests**: if an answer is late, send the same request to a second copy and use whichever answers first. In a Google benchmark (1,000 keys in BigTable spread over 100 servers), sending a hedge after 10 ms cut the p99.9 "from 1,800ms to 74ms while sending just 2% more requests". Load balancers and their tricks come in Ep 13.

## 11. Numbers to know: RAM, SSD and the network

So far the time was the network's. But the server also needs time to make the answer, and that depends on **where it reads the data from**.

In **2009**, Google's **Jeff Dean** gave engineers a list of how long common operations take, "Numbers Everyone Should Know" ([LADIS 2009 keynote slides](https://www.cs.cornell.edu/projects/ladis2009/talks/dean-keynote-ladis2009.pdf)). Three of its rows: main memory reference **100 ns**, round trip within the same data centre **500,000 ns**, send a packet California → Netherlands → California **150,000,000 ns**. We measured the same kind of numbers on this Mac.

- **RAM** (Random Access Memory) is the laptop's **working memory**: the data being worked on right now lives there.
- **SSD** (Solid State Drive) is the laptop's **storage**: files, photos and apps stay there even when the laptop is off.
- **ns** = nanosecond = one 100-crore-th of a second (1/1,000,000,000 s). **µs** = microsecond = 1,000 ns. **ms** = 1,000 µs.

| Read | Measured on this Mac | Jeff Dean's 2009 list |
|---|---|---|
| a small piece from **RAM** | **≈ 90 ns** | main memory reference: 100 ns |
| a small piece from the **SSD** (a random 4 KB read; KB = kilobytes) | **≈ 65 µs** = 65,000 ns | (disk seek: 10,000,000 ns, for spinning disks) |
| a round trip to AWS Mumbai | 22 ms = 22,000,000 ns | |
| a round trip to AWS Virginia | 236 ms = 236,000,000 ns | California → Netherlands → California: 150,000,000 ns |

(The RAM program follows a random chain of pointers through 512 MB, so the processor's small caches cannot help; the SSD program reads 4 KB pieces of a 256 MB file with macOS's file cache switched off.)

**Worked example.** 65,000 ns ÷ 90 ns = 722: the SSD is about **700 times** slower than RAM.

**On rented cloud servers** the numbers are different, but the gap stays huge: Simon Eskildsen's napkin-math table lists a random RAM read at 150 ns and a random SSD read (8 KiB) at 200 µs, more than 1,000 times apart ([napkin-math](https://github.com/sirupsen/napkin-math)).

**These numbers do not stick in the head.** So say a RAM read took **1 second**. Then, at the same scale:

| Read | Real time | If RAM = 1 second |
|---|---|---|
| RAM | 90 ns | **1 second** |
| SSD | 65 µs | **≈ 12 minutes** (722 s) |
| round trip to AWS Mumbai | 22 ms | **≈ 3 days** (2.9) |
| round trip to AWS Virginia | 236 ms | **≈ 1 month** (30 days) |

![The latency ladder](diagrams/11-latency-ladder.svg)

**Recap.** RAM is closest, the SSD about 700 times farther, and a network round trip far beyond that (22 ms ÷ 65 µs ≈ 345 SSD reads). That is why data that is needed again and again is **copied close**, for example into RAM. This is **caching** (Ep 17).

## 12. How fast is fast enough?

**Jakob Nielsen**, who researches making websites easy to use, gives limits worth remembering (from his book *Usability Engineering*, 1993; [NN/g, Response Times: The 3 Important Limits](https://www.nngroup.com/articles/response-times-3-important-limits/); NN/g = Nielsen Norman Group):

- up to **0.1 s** (100 ms): the answer feels **instant**;
- up to **1 s**: the user notices the wait, but their **flow of thought** stays unbroken;
- up to **10 s**: about the limit for keeping the user's **attention** on the task.

![What counts as fast](diagrams/12-fast-enough.svg)

**And it is not just a feeling.** In 2009 Google showed some users their search results **400 ms late, on purpose**. Over **6 weeks** those users made **0.59 % fewer searches** a day. Even after the delay was removed, they still searched **0.21 % less** over the next 5 weeks ([J. Brutlag, "Speed Matters for Google Web Search", Google, 22 Jun 2009](https://services.google.com/fh/files/blogs/google_delayexp.pdf)). Google's blog added that "a daily impact of 0.5% is of real consequence at the scale of Google web search" ([Google Research blog, 23 Jun 2009](https://research.google/blog/speed-matters/)).

You will also hear "**Amazon loses 1 % of sales for every 100 ms**". It traces back to slides from a 2006 talk about an Amazon experiment; we found no Amazon paper, blog or filing behind it, so treat it as **unverified** and quote Google's published experiment instead.

**In short:** latency is the time of one request, throughput the work done per second, bandwidth the maximum capacity. And when the capacity fills up, queueing makes latency climb.

## 13. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Common topic**: it appears on many interview preparation lists.
- **Our question**: written by us to test the idea.

The first three are the video's interview round. Try each one before you read the answer.

### From the video

**1. Requests finish at some rate and each takes some time. What is the throughput, and how many requests are in flight at once?**

*Reported · CRED · SDE-1 (Software Development Engineer 1) · machine coding round (writing working code live) · LeetCode Discuss, posted 15 Dec 2025.* The candidate had to "compute and display the following metrics within a given timestamp range, based on existing event data: Latency, Throughput, Error rate". [The post](https://leetcode.com/discuss/post/7415867/cred-interview-experience-sde-1-never-go-b9if/) The numbers below are ours (EXAMPLE).

**Asked as:** 500 requests finish in 10 seconds, and each takes 200 ms. What is the throughput, and how many requests are running at any moment?

**Answer: 50 requests a second, and 10 at a time.**

- Throughput: 500 ÷ 10 s = **50 requests a second**.
- In flight: 50 a second × 0.2 s = **10 requests**.

**Why it works: a chai stall** (EXAMPLE). 5 people arrive every minute, and each stays 2 minutes. At any moment you find the people who came in the last 2 minutes: 5 × 2 = **about 10**. People arriving per minute = **throughput**; the time each one stays = **latency**; the people standing there now = **requests in flight**.

This is **Little's Law**: **in flight = throughput × latency**, written L = λW (John D. C. Little, "A Proof for the Queuing Formula: L = λW", Operations Research 9(3):383-387, 1961). It holds for any stable system, whatever the arrival pattern.

**Our own Mumbai run obeys it** (section 4): 423-431 requests a second × 0.023 s ≈ **9.8**, about **10** requests in flight: exactly the 10 connections.

![Little's Law](diagrams/13-littles-law.svg)

> **Beyond the video: Little's Law for capacity planning.** Turn it around and it sizes things for you (Little's own look back, [Operations Research, 2011](https://doi.org/10.1287/opre.1110.0940), covers its use in computer systems). **How many workers do I need?** An API expects 2,000 requests a second (EXAMPLE), and each holds a database connection for 150 ms: on average 2,000 × 0.15 = **300 connections** are busy at once, so a pool of 100 cannot keep up, and you add headroom above 300 for bursts. **What is my ceiling?** A pool of 50 connections with 25 ms per query can finish at most 50 ÷ 0.025 = **2,000 queries a second**; push more and requests queue (section 5), so latency, not throughput, goes up. **Is my load test honest?** If a tester keeps 10 connections busy and the server answers in 23 ms, it cannot measure more than 10 ÷ 0.023 ≈ 430 requests a second, whatever the server could do.

**2. Count latencies into buckets. Follow-up: in which bucket is p99?**

*Reported · Datadog · tech screen (the first technical round; interview July 2024) · LeetCode Discuss, posted 5 Feb 2025.* The task: "Given a list of (positive integer) latencies, a number of buckets and bucket width, calculate how frequently each range of latencies occurs". [The post](https://leetcode.com/discuss/post/6375931/datadog-tech-screening-by-anonymous_user-x9aj/) The p99 step is our follow-up, with EXAMPLE counts. (Datadog makes software that watches servers: **monitoring** software.)

A **bucket** is a range: with a width of 10 ms, all requests that took 0-9 ms go in one bucket, 10-19 ms in the next.

**Asked as:** 1,000 requests in 100 ms buckets: **950** took 0-99 ms, **45** took 100-199 ms, **5** took 200 ms or more. In which bucket is p99?

**Answer: the second bucket, 100-199 ms.** 99 % of 1,000 = the **990th** request. Add the counts from the bottom: up to the first bucket 950, up to the second 950 + 45 = **995**. 950 < 990 ≤ 995, so the 990th request is in the second bucket.

![p99 from bucket counts](diagrams/14-p99-from-buckets.svg)

**Why monitoring tools work this way:** they do not keep every request's time, only **bucket counts**, and work out p99 from those. Prometheus: "Histograms are essentially bucketed counters", and each bucket's label is "the upper inclusive boundary of a cumulative bucket" ([Prometheus docs](https://prometheus.io/docs/practices/histograms/)). Datadog uses a sketch with many small buckets, DDSketch ([Datadog engineering blog, 2019](https://www.datadoghq.com/blog/engineering/computing-accurate-percentiles-with-ddsketch/)).

A strong answer adds: from buckets you only know the **range**. Prometheus's `histogram_quantile` assumes the requests are spread evenly inside the bucket, so it would say 100 + 100 × (990 − 950) ÷ 45 ≈ **189 ms**. Narrower buckets near the values you care about make the estimate better. And bucket counts from many servers can simply be **added** before computing p99, which percentiles cannot (section 9).

**3. Your server is in Virginia and most of your users are in India. How do you cut their latency?**

*Our question*, built on this episode's own measurements.

**Answer: bring the server closer to the users, and cut the number of round trips.**

**First, distance.** India to Virginia can never be faster than about **130 ms** a round trip (section 7), so the distance must come down:

- **A CDN** (Content Delivery Network) for files such as photos and videos: servers in or near the users' cities that keep **copies** of the files ([MDN, CDN](https://developer.mozilla.org/en-US/docs/Glossary/CDN)). A user in Mumbai gets your app's photo (EXAMPLE) from a CDN server near Mumbai, not from Virginia.
- **A copy of the app's server in AWS Mumbai.** AWS itself advises it: "you can lower network latency when you select a Region that is close to the majority of your users" ([AWS Regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html)). Measured: a request on a new connection went from **≈ 715 ms to ≈ 75 ms**.

**Then, fewer round trips. Four ways:**

1. **Keep connections open.** Once a connection is made, the next requests skip the handshakes ([RFC 9112 §9.3](https://www.rfc-editor.org/rfc/rfc9112#section-9.3), persistent connections). Measured: the next request to Virginia on the same connection took **≈ 240 ms**, not 715.
2. **Use TLS 1.3.** TLS 1.2 needed **2** round trips to lock the connection ([RFC 5246 §7.3](https://www.rfc-editor.org/rfc/rfc5246#section-7.3)); TLS 1.3 needs **1** (Ep 8).
3. **Use HTTP/3** (HTTP = HyperText Transfer Protocol, the language browsers and apps use to talk to servers). HTTP/3 runs on **QUIC**, which opens the connection and locks it **in one round trip** together ([RFC 9000 §7](https://www.rfc-editor.org/rfc/rfc9000#section-7), [RFC 9114](https://www.rfc-editor.org/rfc/rfc9114); Ep 7).
4. **Batch requests.** Instead of 10 small requests one after another, send one bigger request: **10 round trips become 1**.

![Cutting latency for users in India](diagrams/15-cut-latency.svg)

**Recap:** first cut the distance, then the round trips. To Virginia, **every round trip you remove saves about 236 ms**.

### More practice

**4. What is the difference between latency, bandwidth and throughput?** *Common topic.* Latency: the time for one request or one packet (usually quoted as a round trip). Bandwidth: the most a line can carry per second, its capacity. Throughput: what actually gets done per second (data, or requests finished). Highway: one car's time, the lanes' capacity, the cars that really arrived.

**5. A page loads slowly from Virginia. Will a 10× faster internet plan fix it?** *Our question.* Mostly no. The plan raises **bandwidth**; a page made of many small requests is limited by **round trips** (236 ms each, at least 130 ms by physics) and by how many must happen one after another. More bandwidth helps big downloads; it does nothing for the 3 round trips of a new connection. Fix the distance and the number of round trips instead (question 3).

**6. Why do teams set targets on p99 instead of the average?** *Common topic.* The average hides the slow tail (100 requests can average 200 ms with none at 200 ms). p99 says what the slowest 1 % of users feel, and when one action fans out to many servers, those rare slow moments hit most users (1 − 0.99¹⁰⁰ ≈ 63 %).

**7. A service calls 50 backends in parallel. Each is slow 1 % of the time. What fraction of requests is slow?** *Our question.* 1 − 0.99⁵⁰ = 1 − 0.605 ≈ **39.5 %**. To fix it: cut the fan-out, make each backend's tail shorter, or use hedged requests (section 10).

**8. Your service handles 2,000 requests a second, and each spends 150 ms waiting on the database. How big must the connection pool be?** *Our question.* Little's Law: 2,000 × 0.15 s = **300** connections busy on average, so the pool needs more than 300 to absorb bursts. A smaller pool makes requests queue for a connection, and latency rises.

**9. Two servers report p99 = 20 ms and p99 = 2,000 ms, with equal traffic. Is the service's p99 about 1,010 ms?** *Our question.* No: percentiles cannot be averaged. Merge the raw data or the bucket counts first, then compute. With the counts from section 9, the real p99 is 2,000 ms.

**10. What sets the minimum latency between two cities?** *Common topic.* The speed of light in fibre, about 200 km per ms. Mumbai to Virginia ≈ 13,000 km → 65 ms one way → about 130 ms a round trip. Real paths are longer and add router delays (236 ms measured).

## 14. Try it yourself

1. **Percentiles, buckets, the tail and Little's Law in Python** (no network needed):

```python
import math

# section 9's 100 requests (EXAMPLE), in ms
times = [100] * 80 + [300] * 15 + [1000] * 4 + [3500]

def percentile(values, p):           # nearest rank: the value at rank ceil(p% of n)
    s = sorted(values)
    return s[math.ceil(p / 100 * len(s)) - 1]

print("average", sum(times) / len(times))                  # 200.0
for p in (50, 95, 99):
    print(f"p{p}", percentile(times, p))                   # 100, 300, 1000

# p99 from bucket counts (interview question 2, EXAMPLE counts)
buckets = [("0-99 ms", 950), ("100-199 ms", 45), ("200+ ms", 5)]
target = math.ceil(0.99 * sum(n for _, n in buckets))     # the 990th request
running = 0
for name, n in buckets:
    running += n
    if running >= target:
        print("p99 is in", name, "- running total", running)   # 100-199 ms, 995
        break

for servers in (1, 2, 10, 100):                            # the tail at scale
    print(servers, "servers:", f"{1 - 0.99 ** servers:.1%} of pages slow")

print("in flight:", 500 / 10 * 0.200)                      # Little's Law: 10.0
```

   Change the counts and watch the average and p99 move apart.

2. **Ping a near and a far server.**

```bash
ping -c 10 dynamodb.ap-south-1.amazonaws.com
ping -c 10 dynamodb.us-east-1.amazonaws.com
```

   Read the `avg` in the last line. On Windows: `ping -n 10 <host>`.

3. **See the way.** `traceroute dynamodb.us-east-1.amazonaws.com` (macOS, Linux; add `-I` to use ICMP like ping) or `tracert dynamodb.us-east-1.amazonaws.com` (Windows). Look for the router names; whose network are they on?

4. **Time a new connection, step by step.**

```bash
curl -s -o /dev/null -w 'dns %{time_namelookup} tcp %{time_connect} tls %{time_appconnect} ttfb %{time_starttransfer} total %{time_total}\n' https://dynamodb.us-east-1.amazonaws.com/ping
```

   Each value is in seconds from the start: TCP done, TLS done, first byte of the answer (TTFB = time to first byte), all done. The gaps between them are about one round trip each.

5. **New connection vs reused connection, in Python** (standard library only):

```python
import http.client, statistics, time

def timed(c):                                # one request on connection c, in ms
    t0 = time.perf_counter()
    c.request("GET", "/ping"); c.getresponse().read()
    return (time.perf_counter() - t0) * 1000

for city, region in (("Mumbai", "ap-south-1"), ("Virginia", "us-east-1")):
    host = f"dynamodb.{region}.amazonaws.com"
    conn = lambda: http.client.HTTPSConnection(host, timeout=10)
    new = [timed(conn()) for _ in range(5)]  # a NEW connection: TCP + TLS + request
    c = conn(); timed(c)                     # warm-up: the handshakes happen here
    reused = [timed(c) for _ in range(10)]   # the SAME connection: one round trip
    print(f"{city:9} new {statistics.median(new):4.0f} ms",
          f"  reused {statistics.median(reused):4.0f} ms")
```

   On the same Mac on 9 Dec 2026 it printed: Mumbai new 74 ms, reused 25 ms; Virginia new 718 ms, reused 239 ms. The new connection here also includes the DNS lookup (Ep 3); your numbers will differ with your line, your city and the hour.

6. **Your line's capacity and its queueing.** On a Mac (macOS 12 and later): `networkQuality -v`. Compare `Idle Latency` with the milliseconds under `Responsiveness`: the gap is the queueing on your line when it is full.

## 15. One-page revision

- **Latency** = time for one request, sending to answer (usually the round trip). **Bandwidth** = max capacity per second. **Throughput** = what actually gets done per second. Highway (EXAMPLE): 2 h per car · 3 lanes × 1,000 = 3,000 cars/h · 2,000 arrived. More lanes ≠ faster car.
- **Same home**: ping 22 ms to AWS Mumbai (`ap-south-1`), 236 ms to AWS Virginia (`us-east-1`). The difference is distance. ms = 1/1,000 s.
- **Bits vs bytes**: bit = one 0 or 1; 1 megabit = 10 lakh bits; 1 byte = 8 bits. Plan = Mbps (capacity, "speed"); download bar = MB/s. 74 Mbps ÷ 8 ≈ 9 MB/s; 1,000 MB = 8,000 Mb ÷ 74 ≈ 108 s.
- **Connections**: 1 connection, 23 ms each → 1,000 ÷ 23 ≈ 43 req/s. 10 connections → 423-431 req/s, still 23 ms. Virginia, 1 connection: ≈ 4 req/s (latency caps throughput).
- **Queueing**: more arrives than the capacity → wait in line → latency up. Home line idle 7.7 ms → full 237 ms (253 RPM = round trips per minute). M/M/1: S ÷ (1 − ρ).
- **ping** = how long (ICMP echo, round trip; a game's ping too). **traceroute** = which way (TTL 1, 2, 3...); London and New York routers of AS6453 = Tata Communications. Hop times ≠ positions.
- **Light**: 3 lakh km/s in vacuum, 2 lakh km/s in glass = 200 km per ms. Mumbai → Virginia ≈ 13,000 km → 65 ms one way → ≈ 130 ms floor (128.5 exact). Measured 236: longer path, router queues, home leg. Delays: propagation, transmission, processing, queuing.
- **New connection = 3 round trips**: TCP handshake (SYN, SYN-ACK; ACK rides along) · TLS 1.3 handshake (fresh secret key; 1.2 needed 2) · the request. Mumbai ≈ 75 ms, Virginia ≈ 715 ms (≈ 3 × ping). Reused connection: ≈ 240 ms. Latency = round trips + server's work.
- **BDP** = bandwidth × round trip = data in flight needed to fill the line (74 Mbps × 236 ms ≈ 2.2 MB). 64 KB window → ≈ 2.2 Mbps to Virginia, ≈ 23.8 Mbps to Mumbai.
- **Averages lie**: 80 × 100 ms + 15 × 300 + 4 × 1 s + 1 × 3.5 s = 20,000 ms → avg 200, none at 200. **p50** = 50th = 100 ms (median), **p95** = 300 ms, **p99** = 1 s. Tail latency. Nearest rank vs interpolation. Never average percentiles: add bucket counts, then compute. Coordinated omission hides the tail in closed-loop load tests.
- **Tail at Scale** (Dean & Barroso, 2013): 10 ms usually, 1 s at p99, 100 servers → 1 − 0.99¹⁰⁰ = 63 % slow. Amazon.com page → 100+ services (Vogels, 2006). Hedged requests: p99.9 1,800 → 74 ms for 2 % more requests.
- **Ladder** (this Mac): RAM 90 ns · SSD 65 µs (≈ 700×) · Mumbai 22 ms · Virginia 236 ms. If RAM = 1 s: 12 min · 3 days · 1 month. Dean 2009: memory 100 ns. → **caching** (Ep 17).
- **Fast enough**: 0.1 s instant · 1 s flow of thought · 10 s attention (Nielsen). Google 2009: +400 ms → −0.59 % searches over 6 weeks, still −0.21 % after. "Amazon 1 % per 100 ms": unverified.
- **Little's Law**: in flight = throughput × latency (L = λW, 1961). 50/s × 0.2 s = 10; chai stall 5/min × 2 min = 10; Mumbai 423/s × 0.023 s ≈ 10 connections. Sizes pools: 2,000/s × 0.15 s = 300.
- **p99 from buckets**: rank = 99 % × n; add counts from the bottom until ≥ rank. 950 → 995 ≥ 990 → 100-199 ms (Prometheus interpolates ≈ 189 ms).
- **Users in India, server in Virginia**: cut distance (CDN for files; app copy in AWS Mumbai: 715 → 75 ms), then round trips (keep-alive ≈ 240 ms, TLS 1.3, HTTP/3 over QUIC, batching 10 → 1). Each round trip saved ≈ 236 ms.
- Next: Ep 12. At 10:00 AM AC Tatkal opens on IRCTC and all of India presses Book Now: one giant server, or many small ones?

## Sources

- Definitions and delays: Ilya Grigorik, *High Performance Browser Networking*: [ch. 1, Primer on Latency and Bandwidth](https://hpbn.co/primer-on-latency-and-bandwidth/) · [ch. 2, Building Blocks of TCP](https://hpbn.co/building-blocks-of-tcp/) (bandwidth-delay product) · NIST, [Prefixes for binary multiples](https://physics.nist.gov/cuu/Units/binary.html) · `man networkQuality` (macOS 15.6.1) · Wikipedia, [M/M/1 queue](https://en.wikipedia.org/wiki/M/M/1_queue)
- The road: YEIDA, [Yamuna Expressway overview](https://www.yamunaexpresswayauthority.com/About-Us/Overview)
- Network and protocols: [RFC 792, ICMP](https://www.rfc-editor.org/rfc/rfc792) · [RFC 1812, IP routers](https://www.rfc-editor.org/rfc/rfc1812) · [RFC 9293 §3.5, TCP handshake](https://www.rfc-editor.org/rfc/rfc9293#section-3.5) · [RFC 7323, TCP window scaling](https://www.rfc-editor.org/rfc/rfc7323) · [RFC 6928, initial window](https://www.rfc-editor.org/rfc/rfc6928) · [RFC 8446, TLS 1.3](https://www.rfc-editor.org/rfc/rfc8446) (§2) · [RFC 5246, TLS 1.2](https://www.rfc-editor.org/rfc/rfc5246) (§7.3) · [RFC 9112 §9.3, persistent connections](https://www.rfc-editor.org/rfc/rfc9112#section-9.3) · [RFC 9000, QUIC](https://www.rfc-editor.org/rfc/rfc9000) (§7) · [RFC 9114, HTTP/3](https://www.rfc-editor.org/rfc/rfc9114) · MDN, [CDN](https://developer.mozilla.org/en-US/docs/Glossary/CDN)
- AWS and the path: AWS, [What is cloud computing?](https://aws.amazon.com/what-is-cloud-computing/) · AWS, [AWS Regions](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-regions.html) · ARIN whois for AS6453 · Tata Communications, [world's first wholly owned cable network ring around the world](https://www.tatacommunications.com/press-release/tata-communications-completes-worlds-first-wholly-owned-cable-network-ring-around-world) (22 Mar 2012) · TeleGeography, [Submarine Cable Map](https://www.submarinecablemap.com/) · Riot Games tech blog, [Artificial latency for remote competitors](https://lolesports.com/en-US/news/riot-games-tech-blog-artificial-latency-for-remote-competitors) (17 May 2022) · Corning SMF-28e+ product information (group index 1.4682 at 1550 nm)
- Percentiles and the tail: Google, [Site Reliability Engineering, ch. 4, Service Level Objectives](https://sre.google/sre-book/service-level-objectives/) · J. Dean and L. A. Barroso, [The Tail at Scale](https://www.barroso.org/publications/TheTailAtScale.pdf), Communications of the ACM 56(2):74-80, Feb 2013, doi:10.1145/2408776.2408794 · ACM Queue, [A Conversation with Werner Vogels](https://queue.acm.org/detail.cfm?id=1142065) (May 2006) · Prometheus, [Histograms and summaries](https://prometheus.io/docs/practices/histograms/) · Datadog, [Computing Accurate Percentiles with DDSketch](https://www.datadoghq.com/blog/engineering/computing-accurate-percentiles-with-ddsketch/) (2019) · Gil Tene, [wrk2](https://github.com/giltene/wrk2) (coordinated omission)
- Numbers to know: J. Dean, [Designs, Lessons and Advice from Building Large Distributed Systems](https://www.cs.cornell.edu/projects/ladis2009/talks/dean-keynote-ladis2009.pdf) (LADIS 2009 keynote, "Numbers Everyone Should Know") · S. Eskildsen, [napkin-math](https://github.com/sirupsen/napkin-math)
- Speed and people: J. Nielsen, *Usability Engineering* (1993), ch. 5 · NN/g, [Response Times: The 3 Important Limits](https://www.nngroup.com/articles/response-times-3-important-limits/) · J. Brutlag, [Speed Matters for Google Web Search](https://services.google.com/fh/files/blogs/google_delayexp.pdf) (Google, 22 Jun 2009) · Google Research blog, [Speed Matters](https://research.google/blog/speed-matters/) (23 Jun 2009)
- Little's Law: J. D. C. Little, "A Proof for the Queuing Formula: L = λW", Operations Research 9(3):383-387, 1961 · J. D. C. Little, [Little's Law as Viewed on Its 50th Anniversary](https://doi.org/10.1287/opre.1110.0940), Operations Research 59(3):536-549, 2011
- Real measurements (Sat 28 Nov 2026, 10:43-11:00 AM IST, a Mac with an Apple M4, macOS 15.6.1, home WiFi): `ping -c 10 -i 0.5` and `ping -c 30 -i 0.3`; `curl -w` as in section 8, six runs each; `traceroute -I -q 2 -w 3 -m 12` and a UDP run; `lanes.py` (Python standard library); `networkQuality -v`; `memlat.c` and `ssdwrite.c` + `ssdlat.c` (clang -O2). Distances by the haversine formula (mean Earth radius 6,371 km). The home and ISP hops are left out on purpose. The Python examples of section 14 were run on 9 Dec 2026.
- Interview write-ups: [CRED SDE-1, LeetCode Discuss](https://leetcode.com/discuss/post/7415867/cred-interview-experience-sde-1-never-go-b9if/) · [Datadog tech screening, LeetCode Discuss](https://leetcode.com/discuss/post/6375931/datadog-tech-screening-by-anonymous_user-x9aj/)
- The highway's times and car counts, the 1,000 MB movie, the 100 requests, the two servers of section 9, the chai stall, the CDN photo and the interview numbers are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table (28 Nov 2026, rechecked 7 Dec 2026). The diagrams are drawn by `tools/diagrams_ep11.py`.
