# Episode 12: Vertical vs Horizontal Scaling

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 12, the second episode of Module 2 ("The front door"). The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [Vertical vs Horizontal Scaling Explained (System Design Ki Pathshala Ep 12)](https://youtu.be/hN_jPzC8Dck), public from Thu 10 Dec 2026, 8:30 PM IST
- PDF of these notes: [ep12-scaling.pdf](ep12-scaling.pdf)
- Previous episode: [Ep 11: Latency & Throughput](../ep11-latency-throughput/README.md) · Next: [Ep 13: Load Balancing, L4 vs L7 & Algorithms](../ep13-lb-algorithms/README.md)

The moment is real: **IRCTC's Tatkal window** (IRCTC = Indian Railway Catering and Tourism Corporation), with the Railways' own numbers for their reservation system. The walk-through is **your own train-booking app** on AWS (Amazon Web Services) in its **Mumbai** region (`ap-south-1`). Every machine size and price is real: AWS's own price data for Mumbai, Linux, On-Demand, published **24 Nov 2026** (unchanged in the file of 3 Dec 2026), with months of **730 hours**, converted at **₹93 per US dollar** (92.98 on 28 Nov 2026). Nothing here says how IRCTC's own servers are built; the Railways have not published that. Things marked **EXAMPLE** are made up to explain an idea: that your app runs on AWS, the user **Rahul**, his session ID `8f3a…c21`, the times 9:58 and 10:00 AM in his story, the cloak-room token 47, the `AWSALB` cookie's value, the token text and its codes 7f3a and c91e, the CPU numbers, the 40 bookings, the 9:45 AM schedule, seat B3 · 47, the 5 % in Amdahl's example and the numbers in "More practice".

## In one minute

- **Load** = how much work arrives at once. **Throughput** = how much work is finished per second. The Railways' old reservation system books at most **32,000 tickets a minute**, about **533 a second**; the new one, **over 1.5 lakh a minute**, about **5x**.
- **Scaling** = making a system bigger as its load grows. Two ways: **vertical scaling (scale up)** = the same machine, but bigger; **horizontal scaling (scale out)** = more machines.
- **Scale up on AWS Mumbai**: `m7i.large` (2 **vCPUs**, 8 GiB, about **₹10 an hour**, **₹7,200 a month**) up to `m7i.48xlarge` (**192 vCPUs**, 768 GiB, **96x** the size and exactly 96x the price, about **₹6.9 lakh a month**). The code does not change. But 96x the size is not 96x the work, and there are **3 problems**: **downtime** to resize (AWS: stop the server first), a **ceiling** (**1,920 vCPUs** is the biggest machine AWS lists), and a **single point of failure**.
- **Scale out**: 10 copies of `m7i.large` = 20 vCPUs for about **₹72,000 a month**; 96 copies = 192 vCPUs at exactly the big machine's price. One copy down, the rest keep serving; copies are added without stopping anyone. A **load balancer** in front sends each request to one server.
- **The login problem**: a server keeps a **session** (who is logged in) in its own memory. The next request lands on another server, which has never heard of you: "please login again". With requests in turn, 1 in 2 fail on 2 servers, **9 in 10** on 10. Such a server is **stateful**.
- **Stateless servers**, three ways: (1) a **shared store**, usually **Redis**, with a copy that takes over; (2) **sticky sessions**: the load balancer's own cookie (`AWSALB` on AWS) sends you back to the same server, which stays stateful; (3) a **signed token**, a **JWT** (JSON Web Token): the token says who you are, and its **signature** (made with a secret key only servers know) catches any change. Its text is **readable by anyone**.
- **Auto scaling**: servers added or removed by load. **Target tracking**: target 50 % CPU, 4 servers at 90 % → 4 × 90 = 360 → 360 ÷ 50 = 7.2 → **round up to 8**. Before removing a server, **draining** (300 s by default on AWS). For a rush you know is coming, **scheduled scaling** (for example at 9:45 AM).
- **Which one?** Start vertical. Scale the **app servers out** (stateless). The **database** is the hard part: Figma ran on one database, then the biggest machine (96 vCPUs), then about a dozen databases, then one table split across many, "an order of magnitude more complex".

## 1. 10:00 AM: one big server, or many small ones?

At **10:00 AM**, **Tatkal** opens on IRCTC: last-minute tickets, booked **one day before the journey**. The AC classes open at **10:00 AM**, the non-AC classes at **11:00 AM** (IRCTC's statement of April 2025: the timings are unchanged). In that one minute, people all over India log in and press **Book Now**. PIB Research (6 Aug 2026; PIB = Press Information Bureau, the government's press office) calls Tatkal the peak: "Peak booking periods, particularly during tatkal reservations, witness massive demand".

**The question of this episode.** To handle that many people at once, do you need one very big server, or many small ones? The answer is in section 9.

**First, the load.** **Load** = how much work arrives at once. The Railways' reservation system is the **PRS**, the Passenger Reservation System. PIB (Ministry of Railways, 29 Jun 2025) gives its capacity: "about five times the current capacity of 32000 tickets in a minute".

- **32,000 tickets a minute, at most** ÷ 60 seconds ≈ **533 tickets a second**.
- How much work is finished per second is called **throughput** (the same word as in [Ep 11](../ep11-latency-throughput/README.md)).
- The **new PRS**: "The new PRS will allow over 1.5 lakh ticket bookings per minute. This will be an increase of roughly five times." (1.5 lakh ÷ 32,000 ≈ 4.7.) Trains move to it in phases from **August 2026** (PIB Research).

![The Railways' numbers: 32,000 a minute, about 533 a second](diagrams/01-load-and-throughput.svg)

**Now picture a station's reservation counter.** The line gets long. There are two ways out:

1. Put a **faster clerk** at the same counter.
2. Open **5 more counters** next to it.

Making a system bigger as its load grows is called **scaling**. The faster clerk is **vertical scaling**, also called **scale up**: the same machine, but bigger. The new counters are **horizontal scaling**, or **scale out**: more machines.

![Two ways: a faster clerk or more counters](diagrams/02-two-ways-to-scale.svg)

## 2. One server: request, server, CPU, RAM and vCPU

Before we grow a server, the words:

- Every tap in your app, like "book this ticket", travels over the internet as a message: a **request**.
- The computer that answers requests ("ticket booked") is a **server**.
- Inside the server, the **CPU** (Central Processing Unit) does the real work: the counter's **clerk**.
- **RAM** (Random Access Memory) is its working memory: the clerk's **desk**, with the papers of the work in hand.

**Most apps do not buy servers, they rent them**, for example from AWS. AWS's servers sit in its **data centers**: buildings full of servers ("A data center is a physical location that stores computing machines and their related hardware equipment"; "In a cloud data center, you can rent both space and infrastructure", [AWS](https://aws.amazon.com/what-is/data-center/)). AWS has such buildings in Mumbai too; it calls the Mumbai group a **region**.

**Every machine size on AWS has a name.** Say your train-booking app (EXAMPLE) runs in Mumbai on one server of the size **`m7i.large`**. (AWS's rented servers are called EC2 instances; EC2 = Elastic Compute Cloud.)

**What is a vCPU?** A rented machine gets **a few parts of one big, real CPU**. Each part is a **vCPU**, a **virtual CPU**: "virtual" because it is not a chip of its own, only a part of the big one. AWS: "Each thread is represented as a virtual CPU (vCPU) on the instance" ([AWS, CPU options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-optimize-cpu.html); a **thread** is one line of work a CPU core can run, and an m7i core runs 2).

| `m7i.large` in AWS Mumbai | Value | Picture |
|---|---|---|
| vCPUs | **2** | 2 clerks, who can do 2 jobs at the same time |
| Memory | **8 GiB** (AWS lists memory in GiB, gibibytes; 1 GiB ≈ 1.07 GB, gigabytes) | their desk |
| Rent | **$0.10605 an hour** × ₹93 = ₹9.86 ≈ **₹10 an hour** | |
| A month | × 730 hours = $77.42 ≈ **₹7,200** (10 × 24 × 30 also gives 7,200) | |

![One rented server: m7i.large in AWS Mumbai](diagrams/03-one-server.svg)

**So far:** your app is in Mumbai on one rented server with 2 clerks (2 vCPUs) and an 8 GB desk.

## 3. Scale up: the same machine, but bigger

At 10:00 AM thousands of Book Now requests arrive together, and the server fills up: **CPU at 100 %** (EXAMPLE), and the other requests wait in line.

**Scale up** = choose the biggest size of the same machine: **`m7i.48xlarge`**, **192 vCPUs** (192 clerks at one counter) and **768 GiB** of memory. From 2 to 192 is **96x** bigger, and the price is **exactly 96x** too:

| Size | vCPUs | Memory | $ an hour | ₹ a month |
|---|---|---|---|---|
| `m7i.large` | 2 | 8 GiB | 0.10605 | 7,200 |
| `m7i.xlarge` | 4 | 16 GiB | 0.2121 | 14,399 |
| `m7i.2xlarge` | 8 | 32 GiB | 0.4242 | 28,799 |
| `m7i.4xlarge` | 16 | 64 GiB | 0.8484 | 57,598 |
| `m7i.8xlarge` | 32 | 128 GiB | 1.6968 | 1,15,196 |
| `m7i.12xlarge` | 48 | 192 GiB | 2.5452 | 1,72,794 |
| `m7i.16xlarge` | 64 | 256 GiB | 3.3936 | 2,30,392 |
| `m7i.24xlarge` | 96 | 384 GiB | 5.0904 | 3,45,587 |
| **`m7i.48xlarge`** | **192** | **768 GiB** | **10.1808** | **6,91,175 ≈ 6.9 lakh** |

AWS Mumbai, Linux, On-Demand; ₹ a month = $ an hour × 730 × 93. The video rounds the last one to "about ₹7 lakh". (`m7i.48xlarge` and `m7i.metal-48xl` are the largest m7i sizes.)

![The m7i size ladder](diagrams/04-size-ladder.svg)

**And the code does not change by a single line**: the same app, on a bigger machine. When you stop a machine and start it as a bigger size, its disks stay (EBS = Elastic Block Store, its disks: "Resources that persist: Any attached Amazon EBS root and data volumes"; "Resources lost: Data stored on the RAM", [AWS](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/how-ec2-instance-stop-start-works.html)). That is why scale up is the **easiest** way.

**But a machine 96x bigger does not do 96x the work.** Put 192 clerks at one counter with **one ticket printer**, and the clerks stand in the printer's line. Inside one machine, too, some things are **shared** by all the vCPUs, and work waits for them.

![96x the size is not 96x the work](diagrams/05-one-printer.svg)

> **Beyond the video: Amdahl's law.** In 1967 Gene Amdahl showed why more processors help less and less (G. M. Amdahl, "Validity of the single processor approach to achieving large scale computing capabilities", AFIPS Spring Joint Computer Conference 1967). If a fraction **p** of the work can run in parallel and the rest must go one at a time, then n processors give a speed-up of **1 ÷ ((1 − p) + p ÷ n)**, and never more than **1 ÷ (1 − p)** ([Wikipedia, Amdahl's law](https://en.wikipedia.org/wiki/Amdahl%27s_law)). EXAMPLE: if 5 % of the work goes one at a time (p = 0.95), 2 vCPUs give 1 ÷ (0.05 + 0.475) = **1.9x** one vCPU's work, and 192 vCPUs give 1 ÷ (0.05 + 0.00495) = **18.2x**. So the machine 96x the size does about 18.2 ÷ 1.9 ≈ **9.6x** the work, for 96x the price. However many vCPUs you add, this example can never pass 1 ÷ 0.05 = **20x**.

> **Beyond the video: the app must be able to use the vCPUs.** A bigger machine only helps if the app runs work on many vCPUs at once. An app that runs as **one Node.js process** runs its JavaScript on one thread: "Node.js runs JavaScript code in the Event Loop", and "it uses a small number of threads to handle many clients" ([Node.js, Don't block the event loop](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop)). On 192 vCPUs it still keeps about one of them busy. Node.js's own answer is to start several processes ("Clusters of Node.js processes can be used to run multiple instances of Node.js", [Node.js, Cluster](https://nodejs.org/api/cluster.html)): scaling out inside one machine.

## 4. The three problems of scaling up

**Problem 1: downtime**, the time when the site does not open at all. AWS's guide: "You must stop your instance before you can change its instance type. Ensure that you plan for downtime while your instance is stopped. Stopping the instance and changing its instance type might take a few minutes" ([AWS, Change the instance type](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/change-instance-type-of-ebs-backed-instance.html)). Stop, change the type, start: a few minutes with the app down.

**And it costs money while idle.** Since every resize means downtime, the big machine stays on all day, even if the Tatkal rush lasts only a few minutes. AWS bills it every hour, busy or **idle** (doing no work): "Pricing is per instance-hour consumed for each instance, from the time an instance is launched until it is terminated or stopped" ([AWS On-Demand pricing](https://aws.amazon.com/ec2/pricing/on-demand/)).

**Problem 2: a ceiling.** The biggest machine in all of AWS is **`u7inh-32tb.480xlarge`**: **1,920 vCPUs** and 32 TiB (tebibytes; 32,768 GiB) of memory. There is nothing above it. AWS: it "offers 32TB of memory with 1920 vCPUs", and you "purchase via a 3-Yr Savings Plan", in US East (N. Virginia) and US West (Oregon) only ([AWS What's New, 16 Dec 2024](https://aws.amazon.com/about-aws/whats-new/2024/12/amazon-ec2-high-memory-u7inh-instance/)).

**Problem 3: a single point of failure.** Everything is on one machine. If it crashes, the whole site is down. A part whose loss stops everything is a **single point of failure** (SPOF). AWS's own rule: "A fundamental principle for service design in AWS is to avoid single points of failure" ([AWS Well-Architected, REL10-BP01](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html)).

![The three problems of scaling up](diagrams/06-three-problems.svg)

**Recap.** Scale up: the easiest way, the same code. But resizing means downtime, there is a ceiling, and if that one machine goes, the whole site goes.

> **Beyond the video: the biggest machines you can rent by the hour.** The 1,920-vCPU machine is not sold by the hour at all. In AWS's price data of 24 Nov 2026, the largest On-Demand machine in **Mumbai** is `u7in-16tb.224xlarge` (896 vCPUs, 16 TiB) at **$186.20 an hour**, about **₹1.26 crore a month**. The largest by the hour anywhere is `u7in-32tb.224xlarge` (896 vCPUs, 32 TiB) in N. Virginia at **$360.99 an hour**, about **₹2.45 crore a month**. (₹ at 93 per dollar, months of 730 hours.)

## 5. Scale out: more machines and a load balancer

**Scale out** = run many copies of the same small `m7i.large`:

| Copies | vCPUs | Cost |
|---|---|---|
| 10 | 10 × 2 = **20** | 10 × $77.42 = $774.17 a month ≈ **₹72,000** (71,997) |
| 96 | 96 × 2 = **192** | 96 × $0.10605 = **$10.1808 an hour**: exactly the price of one `m7i.48xlarge` |

Per vCPU it costs the same. **The difference:**

- **One machine goes down, the others keep running.** No single point of failure.
- **Load grows? Add more copies.** One machine's ceiling is no longer your ceiling.
- **Adding a machine stops nobody**, so there is no downtime either. AWS: "You can add and remove targets from your load balancer as your needs change, without disrupting the overall flow of requests to your application" ([AWS, What is an Application Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)).

**But which of the 10 servers should a request go to?** Think of a **DMart** billing area on a Saturday evening: at the head of the line, a DMart staff member tells each customer which counter to go to. In front of servers, the **load balancer** (LB) does this job: it takes every request and sends it to one of the servers. Examples: AWS's **Application Load Balancer** (ALB; "Elastic Load Balancing automatically distributes your incoming traffic across multiple targets") and **Nginx** (said "engine x"; [nginx, Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html)). How it picks a server, and how it notices a dead one, is Ep 13.

![Scale out: ten copies behind a load balancer](diagrams/07-scale-out.svg)

## 6. The login problem: sessions

Scaling out has one catch, and it shows up at **login**. Each request from the app reaches the server **on its own**: by itself, the server does not remember that this is the same user who logged in a minute ago (HTTP, the language of the web, is "mostly stateless", [RFC 6265](https://www.rfc-editor.org/rfc/rfc6265)).

So from login to logout, the server must remember **which user this is**. That whole logged-in time is a **session**.

**A station's cloak room** (EXAMPLE): you hand in your bag, and the counter gives you a token, say **47**. In that counter's register it writes: 47 = your bag. Later you show token 47, the clerk looks in the register, and you get your bag.

A login works the same way:

1. Rahul (EXAMPLE) logs in to your app. The server gives him a long random ID, say `8f3a…c21`, and writes in a list **in its own memory**: this ID is Rahul. This is the **session ID** (ID = identifier).
2. Rahul's phone keeps the ID in a **cookie**: a small note the phone sends **with every request** to that app, by itself (RFC 6265; cookies in detail: [Ep 6](../ep06-status-headers-cookies/README.md)).
3. Every request brings the ID; the server looks in its list and knows: this is Rahul. Like showing the token and getting the bag.

```text
response to the login:   Set-Cookie: sessionid=8f3a…c21        (value: EXAMPLE)
every request after it:  Cookie: sessionid=8f3a…c21
```

![A session ID works like a cloak-room token](diagrams/08-session-id.svg)

**Now put two servers behind the load balancer:**

1. At **9:58 AM**, two minutes before Tatkal, Rahul logs in. The request goes to **Server 1**, and Server 1's list gets Rahul's row.
2. At **10:00 AM** Rahul presses Book Now. The load balancer sends it to **Server 2**.
3. Server 2's list has no such ID. Rahul sees **"please login again"**, and by then the Tatkal seats are gone. (Our own mock screen, not IRCTC's.)

If the load balancer sends requests **in turn** (one to each server, round and round; called **round robin**, nginx's default: "requests to the application servers are distributed in a round-robin fashion"), then with **2 servers half the requests** land where there is no row, and with **10 servers, 9 in 10** do. The row exists on one server only.

![The login problem](diagrams/09-login-problem.svg)

A server like this is **stateful**: the user's data, their **state**, lives inside the server. To scale out, servers must be **stateless**: they keep nothing about the user inside themselves, so **any request can go to any server**.

## 7. Stateless servers: three ways to keep the session

### Way 1: a shared store (Redis)

The most common way: keep the sessions **outside** the servers, in **one shared store**, like a cloak room with **one central register** that every counter can read.

- The shared store is a **database**: software that saves data and keeps it.
- Most often it is **Redis** (REmote DIctionary Server), which keeps all its data in RAM, so it is very fast ("Redis is an in-memory data store", [redis.io](https://redis.io/docs/latest/get-started/)).

**The walk again:** at login, Server 1 writes the session into Redis. Book Now goes to Server 2; Server 2 asks Redis "whose ID is this?", Redis answers "Rahul's", and the booking goes on.

**But now everyone's sessions are in one Redis.** If it goes down, everyone is logged out at once: a new single point of failure. So **a copy of Redis runs on another machine**, kept in step, and takes over the moment the main one fails. Redis's own tool for this is Redis Sentinel: "Automatic failover. If a master is not working as expected, Sentinel can start a failover process where a replica is promoted to master" ([Redis docs, High availability with Redis Sentinel](https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/)).

![Way 1: a shared store](diagrams/10-redis-shared-store.svg)

### Way 2: sticky sessions

Send Rahul **to the same server every time**, the one whose list has his row: like a cloak room that always sends you back to the counter that has your bag.

1. On the first request, the load balancer gives Rahul's phone **a cookie of its own**, which tells the load balancer that Rahul's server is Server 1. On AWS: the ALB "generates a cookie named AWSALB. It encodes information about the selected target, encrypts the cookie" ([AWS, Sticky sessions](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/sticky-sessions.html)).
2. On every later request the load balancer reads that cookie and sends Rahul to Server 1 again.

The user is stuck to one server, so this is called **sticky sessions** (AWS: "sticky session feature (also known as session affinity)").

**But the server is still stateful.** If Server 1 goes down, all its users are logged out: their sessions were in its memory, and RAM is lost when a machine stops.

![Way 2: sticky sessions](diagrams/11-sticky-sessions.svg)

### Way 3: a signed token (JWT)

The third way: **the server keeps no list at all.**

**Think of a ₹500 note.** A shopkeeper checks it by holding it up to the light; he does not phone a bank. The note itself carries security marks that only the press that prints notes can make. The list of the RBI (Reserve Bank of India) for the ₹500 note includes "Mahatma Gandhi's portrait and electrotype (500) watermarks", a "See through register in denominational numeral" and a "Windowed security thread changes colour from green to blue when note is tilted" ([RBI, Paisa Bolta Hai](https://paisaboltahai.rbi.org.in/rupees-five-hundred.aspx)).

A **token** can work the same way. At login, the server gives Rahul a token, but not an empty one like cloak-room token 47: **this token itself says `user: rahul`**. Rahul's phone sends it with every request, and **any server** can read it and know this is Rahul, without looking anything up.

**But what if Rahul edits his token to say `priya`?** He could book from someone else's account. To stop that:

1. All your servers share a **secret key**: a long password that only the servers know, not Rahul.
2. **At login**, the server puts the token's text (`user: rahul`) and the key into a fixed formula. Out comes a short code, say **7f3a** (EXAMPLE), which it adds to the end of the token. That code is the token's security mark: its **signature**.
3. **On every request**, the server runs the same formula on the token's text and its key: the text says `user: rahul`, so again **7f3a**, and the token ends in 7f3a. **Match**: the request is fine.
4. **If Rahul changed the text** to `user: priya`, the formula gives a different code, say **c91e** (EXAMPLE). The token still ends in 7f3a: **no match, request rejected**.
5. And Rahul cannot make the right code for priya himself: **he does not have the key**.

In real tokens the code is much longer: an HS256 signature is **43 characters** (32 bytes written in base64url, a way of writing bytes with letters, digits, `-` and `_`). jwt.io writes the formula as `HMACSHA256(base64UrlEncode(header) + "." + base64UrlEncode(payload), secret)` ([jwt.io, Introduction](https://www.jwt.io/introduction); HMAC = Hash-based Message Authentication Code, SHA = Secure Hash Algorithm).

**The real format.** The token's text is written in **JSON** (JavaScript Object Notation), a simple way of writing data, like `{"user": "rahul"}`. The most common format for such tokens is the **JWT**, the **JSON Web Token**: "JSON Web Token (JWT) is a compact, URL-safe means of representing claims to be transferred between two parties. The claims in a JWT are encoded as a JSON object" ([RFC 7519](https://www.rfc-editor.org/rfc/rfc7519)). A JWT has three parts joined by dots: **header . payload . signature**.

```text
eyJhbGciOiAiSFMyNTYiLCAidHlwIjogIkpXVCJ9        header:    {"alg": "HS256", "typ": "JWT"}
.eyJ1c2VyIjogInJhaHVsIn0                        payload:   {"user": "rahul"}
.ER5J-qVu4fhAk-HqXZUI-_20rwVgKtPVpVahYWDawMk    signature: 43 characters
```

(One token, shown here in its three parts; in use it is one line. It was made by the code in section 11 with an EXAMPLE key.)

**One thing to remember: anyone can read a token's text.** The signature only catches a change; it does not hide anything. jwt.io: "for signed tokens, this information, though protected against tampering, is readable by anyone". So **never put a password or anything secret in a token.**

![Way 3: a signed token](diagrams/12-jwt-signature.svg)

> **Beyond the video: expiry, and why logging out is hard with a JWT.** A token that is valid forever is dangerous if it leaks. JWTs carry an **expiry time**, the `exp` claim: "The "exp" (expiration time) claim identifies the expiration time on or after which the JWT MUST NOT be accepted for processing" ([RFC 7519 §4.1.4](https://www.rfc-editor.org/rfc/rfc7519#section-4.1.4)). The other side: the servers keep no list, so they cannot simply "forget" a token when the user logs out. Until `exp`, a copied token still passes the check. Common answers: keep tokens short-lived, and if a token must be cancelled early, keep a small list of cancelled tokens in a shared store, which brings back a little of Way 1.

> **Beyond the video: HS256 vs RS256.** RFC 7518 lists both: **HS256** = "HMAC using SHA-256" and **RS256** = "RSASSA-PKCS1-v1_5 using SHA-256" ([RFC 7518 §3.1](https://www.rfc-editor.org/rfc/rfc7518#section-3.1)). **HS256** is the walk above: one **shared secret** key both makes and checks the signature, so every server that checks tokens could also make them. **RS256** uses a **key pair**, as in HTTPS certificates ([Ep 8](../ep08-https/README.md)): only the login service holds the **private key** that signs, and every other server checks with the **public key**, which cannot sign. Use it when many services must check tokens but only one should issue them.

### The three ways side by side

| | Where the session lives | Servers | A server dies | Watch out for |
|---|---|---|---|---|
| **1 · Shared store (Redis)** | in Redis, outside the servers | **stateless**: any server reads it | nobody is logged out | Redis itself: keep a copy that takes over |
| **2 · Sticky sessions** | in one server's memory | **stateful** | its users are logged out | the server stays stateful; its sessions die with it |
| **3 · Signed token (JWT)** | in the token the phone sends | **stateless**: no list at all | nobody is logged out | readable by anyone; hard to cancel before `exp` |

**Recap.** A session in Redis can be read by every server. With sticky sessions a user always goes to the same server. A JWT itself says who the user is, and its signature shows nobody changed it. With Redis and with JWTs the servers are stateless; with sticky sessions they are not.

## 8. Auto scaling: servers that come and go with the load

Stateless servers bring one more gain. Remember: the big machine is paid for **every hour, busy or idle**. With stateless servers, add servers for the rush and remove them as soon as it ends: you pay only for the servers you need at that moment, and nobody loses their login.

Adding or removing servers by load, automatically, is called **auto scaling**.

**Target tracking.** On AWS you give a **target**, for example an average CPU of **50 %** (AWS's own docs use this example: "you want the CPU utilization of the Auto Scaling group to stay at around 50 percent"). Say 4 servers are at **90 %** (EXAMPLE):

1. Total work: 4 × 90 = **360**.
2. Each server should carry 50: 360 ÷ 50 = **7.2** servers.
3. There are no part-servers, so AWS rounds up: "Because it is not possible to add 1.5 instances, we round up" ([AWS, Target tracking scaling policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html)). **8 servers.**
4. Check: 360 ÷ 8 = **45 %** each, just under the target. When the rush ends, servers are removed the same way.

![Target tracking: 4 × 90 = 360, 360 ÷ 50 = 7.2, round up to 8](diagrams/13-auto-scaling.svg)

**Removing a server safely: draining.** The server to be removed may have **40 bookings** (EXAMPLE) running at that moment, halfway through payment. Stop it at once, and 40 payments are cut in the middle.

A **DMart cashier** going on a break first puts up a **Counter Closed** board: no new customers, but the people already in line are billed. AWS does the same:

1. It first takes the server off the load balancer's list ("instances that are terminated by your Auto Scaling group are automatically deregistered from the load balancer", [AWS](https://docs.aws.amazon.com/autoscaling/ec2/userguide/autoscaling-load-balancer.html)).
2. The load balancer stops sending it **new** requests, but lets the running ones **finish**: by default it waits up to **300 seconds** (the ALB target group's **deregistration delay**).
3. Then the server is removed.

This is called **draining**.

![Draining before a server is removed](diagrams/14-draining.svg)

**Scheduled scaling.** A new server needs **some minutes** to be ready (AWS's advice for the warm-up setting: "you could start with 300 seconds", [AWS, Default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html)). Target tracking only reacts once the CPU is already high, so at 10:00 AM the new servers would arrive minutes late. Tatkal comes **every day at the same time**, so add servers **before** it: every day at **9:45 AM** (EXAMPLE). This is **scheduled scaling**: "set up automatic scaling for your application based on predictable load changes" ([AWS, Scheduled scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-scheduled-scaling.html)).

![Scheduled scaling at 9:45 AM](diagrams/15-scheduled-scaling.svg)

**Recap.** Auto scaling adds and removes servers by load; before a server is removed, it is drained; and for a rush you know is coming, like Tatkal, use scheduled scaling.

> **Beyond the video: predictive scaling.** AWS can also learn the pattern by itself: "Predictive scaling works by analyzing historical load data to detect daily or weekly patterns in traffic flows. It uses this information to forecast future capacity needs" ([AWS, Predictive scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-predictive-scaling.html)). AWS suggests it for cyclical traffic and for "Applications that take a long time to initialize". The three work together: **scheduled** for a rush you know the time of, **predictive** for a pattern the history shows, **target tracking** for whatever neither saw coming.

## 9. Which one to choose? The database is the hard part

**Start vertical.** One server needs no load balancer and no Redis.

**Where does the data live?** So far we grew the **app servers**. But the seats and the bookings are not kept in them: they live on a separate machine, in a **database**, which all the app servers talk to.

**Scaling the app servers out is easy** once they are stateless. **The database is the hard part**: keeping data is its whole job. If the data sits on many machines, how do all the copies stay the same, so that one seat (EXAMPLE: B3 · 47) is never sold to two people?

**Figma's story.** Figma is a design app: "Figma lives in the browser, and many users can collaborate in parallel on the same Figma file" (Figma Blog, 14 Mar 2024).

- **2020**: most of Figma's data was in **one database**: "a single, large Amazon RDS database to persist most of our metadata—like permissions, file information, and comments", with "upwards of 65% CPU utilization during peak traffic" (Figma Blog, 4 Apr 2023; RDS = Relational Database Service, AWS's managed databases; the database was **Postgres**, short for PostgreSQL, a popular database).
- And "database traffic grows approximately 3x annually": 65 % × 3 = 195 %, so **100 % was not far away**.
- **First**, they took the biggest machine of the time: "Upgrade our database to the largest instance available (from r5.12xlarge to r5.24xlarge)", that is **48 → 96 vCPUs**. Scale up.
- **Then** they split the data across databases: groups of tables moved out, "a dozen vertically partitioned databases" by 2022, and "We shipped our first horizontally sharded table in September 2023".
- In Figma's words: "Horizontal sharding was an order of magnitude more complex than our previous scaling efforts": about **10x** harder.

![The database is the hard part: Figma's path](diagrams/16-database-figma.svg)

Two words for later:

- Keeping **copies** of the data on many machines is **replication**.
- **Splitting** the data across many machines is **sharding**, as Figma did.

Both get full episodes in Module 4.

**Recap.** Vertical = a bigger machine: easy, but a ceiling, downtime and a single point of failure. Horizontal = more machines, a load balancer and stateless servers.

**The answer to the question of section 1.** For a rush like Tatkal: the **app** runs on many small servers behind a load balancer, stateless. The **database** starts on one big machine, as long as that is enough.

## 10. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Tagged**: an interview-prep site lists it under a company, from its users' reports.
- **Our question**: written by us to test the idea.

The first three are the video's interview round. Try each one before you read the answer.

### From the video

**1. Horizontal scaling vs vertical scaling.**

*Reported · Info Edge (the company behind Naukri.com) · Senior Software Engineer (1-3 years of experience) · round 2, in person · LeetCode Discuss, posted 3 Sep 2025.* The candidate wrote that "one question was on Horizontal scaling vs vertical scaling". [The post](https://leetcode.com/discuss/post/7151701/infoedge-senior-software-engineer1-3yoe-d4cnm/)

**Answer:**

| | Vertical (scale up) | Horizontal (scale out) |
|---|---|---|
| What | more CPU and RAM in **one** machine | **more machines** behind a load balancer |
| Code | the same | servers must be **stateless** (sessions in Redis or tokens) |
| Ceiling | yes: the biggest machine (1,920 vCPUs on AWS) | no single machine's ceiling |
| Downtime to grow | yes: stop, resize, start | no: add machines while the rest serve |
| One machine fails | the site is down (single point of failure) | the others keep serving |
| Cost | 96x the size = 96x the price (m7i) | the same per vCPU, and you can remove machines after the rush |

A strong answer ends with the advice: **start vertical; go horizontal when one machine is not enough, or when downtime is not acceptable.** And add that the database scales out much harder than the app servers (Figma).

**2. What do stateful and stateless mean, and where do you use which?**

*Reported · Big Oh Tech (a startup in Noida) · SDE 1 (Software Development Engineer 1), Node.js developer · final round · LeetCode Discuss, posted 11 Sep 2024.* The candidate was asked "what Statefull and Stateless means", with the follow-up "Where should we use what type?" [The post](https://leetcode.com/discuss/post/5768795/big-oh-tech-round-4-final-round-sde-1-no-7mhy/)

**Answer:**

- A **stateful** server keeps the user's data in its own memory, so every request of that user must come back to **that** server.
- A **stateless** server keeps nothing about the user: each request brings its **cookie or token**, and the data lives in **Redis or a database**.
- **Where:** keep the **app servers stateless**, so you can add and remove them freely (load balancing, auto scaling, a server dying). Keep the **state** where holding state is the job: the **database** and **Redis**.

**3. A web app has one load balancer and two servers. Sometimes a user has to log in again in the middle of a session. What could have happened?**

*Tagged · Amazon · Solutions Architect · Exponent (an interview-prep site, now Aced), question 2343, "Reported last asked: 4 years ago".* Its wording: "You have a web application with one load balancer and two servers. Sometimes a user needs to log in again during their session. What could have happened?" [The question](https://www.aced.io/questions/2343/user-login-issue-web-application)

**Answer: the sessions live in each server's own memory.** The user logged in on Server 1, and the load balancer sent a later request to Server 2, which has no such session, so it asks for a login.

**Fixes:**

1. Keep sessions in a **shared store** like **Redis** (with a copy that takes over).
2. Or **sticky sessions**: but if that server goes down, its users are logged out again.
3. Or **tokens** like a **JWT**, which the servers check with their key and need no list for.

![Interview Q3: the cause and three fixes](diagrams/17-login-again.svg)

A strong answer also says why it is only "sometimes": with requests in turn, it happens whenever the next request lands on the other server (1 in 2 on two servers).

### More practice

**4. The target is 50 % average CPU and 5 servers are at 85 %. How many servers will target tracking run?** *Our question.* 5 × 85 = 425; 425 ÷ 50 = 8.5; no part-servers, so round up: **9 servers**, each at about 425 ÷ 9 ≈ 47 %.

**5. You moved sessions to one Redis. Is Redis now a single point of failure?** *Our question.* Yes, if there is only one: if it goes down, every user is logged out at once. Run a copy on another machine that takes over automatically (Redis Sentinel promotes a replica to master).

**6. One `m7i.48xlarge` or 96 `m7i.large` behind a load balancer: both cost $10.1808 an hour in Mumbai. Which do you pick?** *Our question.* For stateless app servers, the 96 small ones: one failure takes out 1/96 of the capacity, not all of it; you can add machines without downtime and remove them after the rush. The one big machine is simpler (no load balancer, no shared sessions) and suits things that are hard to split, like a database, as long as it is enough.

**7. A user edits the payload of their JWT from `rahul` to `priya`. What happens? Could they have read it in the first place?** *Our question.* The server recomputes the signature from the new text with its secret key; it no longer matches the signature on the token, so the request is rejected. And yes, they could read it: a signed JWT's payload is only base64url-encoded, readable by anyone. Never put secrets in it.

**8. Why does a load balancer drain a server before it is removed? How long does AWS wait by default?** *Our question.* So that requests already running (a payment, for example) can finish, while no new requests are sent to it. The ALB's deregistration delay is 300 seconds by default.

**9. Every day at 10:00 AM your traffic jumps 10x within a minute. Target tracking adds servers, but users still see errors for the first few minutes. Why, and what do you change?** *Our question.* Target tracking reacts only after the CPU is already high, and new servers need minutes to start and warm up. Since the rush is predictable, add **scheduled scaling** (raise the capacity at 9:45 AM), or **predictive scaling**, which learns the daily pattern.

**10. Why is a database harder to scale out than an app server?** *Our question.* An app server can be stateless; a database's job is to keep state. On many machines, every copy must agree (one seat must not be sold twice), so you need replication and sharding, which are far more complex (Figma: "an order of magnitude more complex"). So databases usually scale up first.

## 11. Try it yourself

1. **Count your own vCPUs.** `python3 -c "import os; print(os.cpu_count())"` (any system), `sysctl -n hw.ncpu` (macOS) or `nproc` (Linux). The Mac these notes were checked on says 10. That is the most threads your laptop can run at the same time.

2. **See a real session cookie.** A server hands out its cookies in `Set-Cookie` lines:

```bash
curl -sI https://github.com | grep -i '^set-cookie'
```

   On 9 Dec 2026 it showed three, among them `_gh_sess=…` (GitHub's session cookie) and `logged_in=no`. In a browser: DevTools → Application → Cookies, on a site where you are logged in.

3. **The prices and the auto-scaling arithmetic in Python** (no network needed):

```python
import math

INR, HOURS = 93, 730             # ₹ per US dollar (28 Nov 2026); hours in AWS's month
small = 0.10605                  # m7i.large, $ an hour (AWS Mumbai, Linux, On-Demand)
big = 10.1808                    # m7i.48xlarge, $ an hour

def month_inr(usd_per_hour, copies=1):
    return copies * usd_per_hour * HOURS * INR

print(f"1 m7i.large:    ₹{month_inr(small):,.0f} a month, 2 vCPUs")
print(f"1 m7i.48xlarge: ₹{month_inr(big):,.0f} a month, {big / small:.0f}x the price")
print(f"10 m7i.large:   ₹{month_inr(small, 10):,.0f} a month, 20 vCPUs")
print(f"96 m7i.large:   ${96 * small:.4f} an hour, 192 vCPUs")

def target_tracking(cpu_now, target):    # keep the average CPU near the target
    total = sum(cpu_now)                 # 4 × 90 = 360
    servers = math.ceil(total / target)  # 360 ÷ 50 = 7.2, "we round up": 8
    return servers, round(total / servers, 1)   # and each server's new CPU

print(target_tracking([90, 90, 90, 90], 50))    # (8, 45.0)
print(target_tracking([85] * 5, 50))            # interview question 4: (9, 47.2)
```

   It prints ₹7,200, ₹691,175 (Python groups digits the Western way: ₹6,91,175), ₹71,997 and $10.1808, then (8, 45.0) and (9, 47.2). Change the target and the CPU numbers and watch the server count.

4. **The login problem, simulated.** Requests go to the servers in turn; the session is either in one server's own list or in one shared store:

```python
from itertools import cycle

def share_failed(n_servers, shared_store=False, requests=1000):
    own_lists = [{} for _ in range(n_servers)]  # each server's own list, in its memory
    redis = {}                                  # one shared store for all servers
    turn = cycle(range(n_servers))              # the load balancer: in turn
    first = next(turn)                          # the login lands on one server
    (redis if shared_store else own_lists[first])["8f3a...c21"] = "rahul"
    failed = 0
    for _ in range(requests):                   # every request after the login
        store = redis if shared_store else own_lists[next(turn)]
        if store.get("8f3a...c21") != "rahul":
            failed += 1                         # "please login again"
    return failed / requests

for n in (2, 10):
    print(f"{n:2} servers: {share_failed(n):.0%} fail;",
          f"with a shared store: {share_failed(n, True):.0%}")
```

   It prints 50 % for 2 servers and 90 % for 10, and 0 % with the shared store.

5. **A JWT by hand** (standard library only; the key is an EXAMPLE):

```python
import base64, hashlib, hmac, json

def b64(data):                  # base64url without "=" padding, as JWTs use it
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()

SECRET = b"a-long-random-secret-only-the-servers-know"    # EXAMPLE key

def sign(payload):              # header . payload . signature
    header = b64(json.dumps({"alg": "HS256", "typ": "JWT"}).encode())
    body = b64(json.dumps(payload).encode())
    sig = hmac.new(SECRET, f"{header}.{body}".encode(), hashlib.sha256).digest()
    return f"{header}.{body}.{b64(sig)}"

def check(token):               # any server with the key runs the formula again
    header, body, sig = token.split(".")
    again = hmac.new(SECRET, f"{header}.{body}".encode(), hashlib.sha256).digest()
    return hmac.compare_digest(b64(again), sig)

token = sign({"user": "rahul"})
print(token)
print("signature length:", len(token.split(".")[2]))     # 43 characters
print("valid:", check(token))                             # True

body = token.split(".")[1]      # anyone can read the text: no key needed
print(base64.urlsafe_b64decode(body + "=" * (-len(body) % 4)).decode())

h, _, s = token.split(".")      # Rahul writes priya and keeps the old signature
forged = f'{h}.{b64(json.dumps({"user": "priya"}).encode())}.{s}'
print("forged valid:", check(forged))                     # False
```

   It prints the token of section 7, `signature length: 43`, `valid: True`, the readable text `{"user": "rahul"}`, and `forged valid: False`. Paste the token into the debugger on [jwt.io](https://www.jwt.io/): it shows the payload without the key.

## 12. One-page revision

- **Tatkal**: AC at 10:00 AM, non-AC at 11:00 AM, one day before the journey; all of India at once. **Load** = work arriving at once. **Throughput** = work finished per second. Old PRS: at most 32,000 tickets/min ÷ 60 ≈ 533/s; new PRS: 1.5 lakh+/min ≈ 5x (PIB).
- **Scaling** = making a system bigger as load grows. **Vertical = scale up** = same machine, bigger (a faster clerk). **Horizontal = scale out** = more machines (more counters).
- **Words**: request (a message from the app) · server (the computer that answers) · CPU = Central Processing Unit (the clerk) · RAM = Random Access Memory (the desk) · AWS = Amazon Web Services, rents servers in data centers · **vCPU** = virtual CPU = one thread of a real core, not its own chip.
- **m7i.large** (Mumbai): 2 vCPUs, 8 GiB, $0.10605/h ≈ ₹10/h, × 730 h ≈ ₹7,200/month (₹93/$). **m7i.48xlarge**: 192 vCPUs, 768 GiB, $10.1808/h = exactly 96x, ≈ ₹6.9 lakh/month. Same code.
- **96x the size ≠ 96x the work**: shared parts (one ticket printer). Amdahl: 1 ÷ ((1 − p) + p ÷ n); 5 % serial → 192 vCPUs ≈ 9.6x m7i.large, never past 20x one vCPU. A single Node.js process uses about one vCPU.
- **3 problems of scale up**: (1) **downtime**: stop → change type → start, a few minutes; so it stays big all day, billed every hour, busy or idle; (2) **ceiling**: u7inh-32tb.480xlarge, 1,920 vCPUs, 32 TiB, 3-year plan, US only; (3) **SPOF** = single point of failure.
- **Scale out**: 10 × m7i.large = 20 vCPUs ≈ ₹72,000/month; 96 × = 192 vCPUs at exactly $10.1808/h. One down, the rest serve; add copies with no downtime; no single ceiling. **Load balancer** (DMart staff member): AWS ALB, Nginx.
- **Session** = the logged-in time. **Session ID** in a **cookie** (a small note sent with every request), looked up in the server's list (cloak room: token 47 → register → bag). List in one server's memory + requests in turn (round robin) → "please login again": 1 in 2 on 2 servers, 9 in 10 on 10. **Stateful** = state inside the server; **stateless** = nothing inside, any request → any server.
- **Way 1, Redis** (in-memory store): Server 1 writes, Server 2 asks "whose ID?". One Redis = SPOF → a copy takes over (Sentinel, automatic failover). Stateless.
- **Way 2, sticky sessions** = session affinity: the LB's own cookie (**AWSALB**, encrypted, names the server) sends the user back to the same server. Still stateful: server dies → its users logged out.
- **Way 3, JWT** = JSON Web Token (JSON = JavaScript Object Notation): header . payload . signature. Signature = formula(text + secret key): `user: rahul` → 7f3a ✓; `user: priya` → c91e ≠ 7f3a ✗; no key, no forgery (₹500 note's security marks). Real HS256 code: 43 characters. **Readable by anyone**: no passwords in tokens. `exp` = expiry; logout is hard. HS256 = one shared secret; RS256 = key pair.
- **Auto scaling** = servers added/removed by load. **Target tracking**: target 50 %, 4 × 90 = 360, ÷ 50 = 7.2 → round up → 8 (45 % each). **Draining**: off the LB's list, no new requests, running ones finish, then removed; ALB deregistration delay 300 s by default (DMart's Counter Closed board). **Scheduled scaling** for known rushes (9:45 AM); new servers need minutes (warm-up, start with 300 s). **Predictive** learns daily/weekly patterns.
- **Which one**: start vertical. App servers → many small, behind an LB, stateless. Database → one big machine first; it is the hard part (copies must agree). **Replication** = copies on many machines; **sharding** = data split across machines (Module 4).
- **Figma**: 2020, one Postgres on RDS, > 65 % CPU at peak; traffic ≈ 3x a year; r5.12xlarge → r5.24xlarge (48 → 96 vCPUs); a dozen databases by 2022; first sharded table Sep 2023; "an order of magnitude more complex".
- **Interview**: vertical vs horizontal (table; start vertical) · stateful vs stateless (app servers stateless, state in DB/Redis) · one LB + two servers + re-login → sessions in each server's memory; fix with Redis, sticky (fragile), or JWT.
- Next: [Ep 13, load balancing](../ep13-lb-algorithms/README.md). How does the load balancer pick one of 10 servers for each request, and how does it find out that a server is down?

## Sources

- The moment: IRCTC's statement as quoted by Business Today, [No new Tatkal rules from April 15](https://www.businesstoday.in/india/story/no-new-tatkal-rules-from-april-15-irctc-clears-air-on-social-media-misinformation-471844-2025-04-13) (13 Apr 2025) · PIB, Ministry of Railways, [press release of 29 Jun 2025](https://www.pib.gov.in/PressReleasePage.aspx?PRID=2140614) (32,000 a minute, 1.5 lakh a minute, "roughly five times") · PIB Research, [From Queues to Clicks: Four Decades of Passenger Reservation in Indian Railways](https://static.pib.gov.in/WriteReadData/specificdocs/documents/2026/aug/doc202686945401.pdf) (6 Aug 2026) · Throughput: Ilya Grigorik, *High Performance Browser Networking*, [ch. 1](https://hpbn.co/primer-on-latency-and-bandwidth/)
- AWS machines and prices: AWS's On-Demand price data behind [Amazon EC2 On-Demand Pricing](https://aws.amazon.com/ec2/pricing/on-demand/) (Mumbai `ap-south-1` and N. Virginia `us-east-1`, Linux, published 24 Nov 2026, unchanged on 3 Dec 2026; months of 730 hours) · [EC2 instance types: general purpose](https://docs.aws.amazon.com/ec2/latest/instancetypes/gp.html) and memory optimized (mo.html) · AWS, [CPU options for Amazon EC2 instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-optimize-cpu.html) · AWS, [What is a data center?](https://aws.amazon.com/what-is/data-center/) · AWS What's New, [u7inh high-memory instance](https://aws.amazon.com/about-aws/whats-new/2024/12/amazon-ec2-high-memory-u7inh-instance/) (16 Dec 2024) · Rupees at 92.98 INR per USD (open.er-api.com, 28 Nov 2026), rounded to 93
- Scaling up: AWS, [Change the instance type](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/change-instance-type-of-ebs-backed-instance.html) · AWS, [How Amazon EC2 instance stop and start works](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/how-ec2-instance-stop-start-works.html) · AWS Well-Architected, [REL10-BP01](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) · G. M. Amdahl, "Validity of the single processor approach to achieving large scale computing capabilities", AFIPS Spring Joint Computer Conference 1967, doi:10.1145/1465482.1465560 · Wikipedia, [Amdahl's law](https://en.wikipedia.org/wiki/Amdahl%27s_law) · Node.js, [Don't block the event loop](https://nodejs.org/en/learn/asynchronous-work/dont-block-the-event-loop) · Node.js, [Cluster](https://nodejs.org/api/cluster.html)
- Scaling out and sessions: AWS, [What is an Application Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) · nginx, [Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html) · [RFC 6265, HTTP State Management Mechanism](https://www.rfc-editor.org/rfc/rfc6265) (cookies) · redis.io, [Get started](https://redis.io/docs/latest/get-started/) · Redis docs, [High availability with Redis Sentinel](https://redis.io/docs/latest/operate/oss_and_stack/management/sentinel/) · AWS, [Sticky sessions for your Application Load Balancer](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/sticky-sessions.html)
- Tokens: RBI, [Paisa Bolta Hai: ₹500](https://paisaboltahai.rbi.org.in/rupees-five-hundred.aspx) · jwt.io, [Introduction to JSON Web Tokens](https://www.jwt.io/introduction) · [RFC 7519, JSON Web Token](https://www.rfc-editor.org/rfc/rfc7519) (abstract, §4.1.4, §7.2) · [RFC 7515, JSON Web Signature](https://www.rfc-editor.org/rfc/rfc7515) (§5.2) · [RFC 7518, JSON Web Algorithms](https://www.rfc-editor.org/rfc/rfc7518) (§3.1)
- Auto scaling: AWS, [Target tracking scaling policies](https://docs.aws.amazon.com/autoscaling/ec2/userguide/as-scaling-target-tracking.html) · AWS, [Use Elastic Load Balancing to distribute traffic](https://docs.aws.amazon.com/autoscaling/ec2/userguide/autoscaling-load-balancer.html) · AWS, ALB target group attributes ("Deregistration delay", 300 s default) · AWS, [Default instance warmup](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-default-instance-warmup.html) · AWS, [Scheduled scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-scheduled-scaling.html) · AWS, [Predictive scaling](https://docs.aws.amazon.com/autoscaling/ec2/userguide/ec2-auto-scaling-predictive-scaling.html)
- Figma: Tim Liang, [The growing pains of database architecture](https://www.figma.com/blog/how-figma-scaled-to-multiple-databases/) (Figma Blog, 4 Apr 2023) · Sammy Steele, [How Figma's databases team lived to tell the scale](https://www.figma.com/blog/how-figmas-databases-team-lived-to-tell-the-scale/) (Figma Blog, 14 Mar 2024)
- Interview write-ups: [Info Edge Senior Software Engineer, LeetCode Discuss](https://leetcode.com/discuss/post/7151701/infoedge-senior-software-engineer1-3yoe-d4cnm/) (3 Sep 2025) · [Big Oh Tech SDE-1 final round, LeetCode Discuss](https://leetcode.com/discuss/post/5768795/big-oh-tech-round-4-final-round-sde-1-no-7mhy/) (11 Sep 2024) · [Exponent (now Aced), question 2343](https://www.aced.io/questions/2343/user-login-issue-web-application) (read 28 Nov 2026, re-opened 7 Dec 2026)
- Your app on AWS, Rahul, the session ID, the cloak-room token 47, the AWSALB value, the token text and the codes 7f3a / c91e, the CPU numbers, the 40 bookings, the 9:45 AM schedule, seat B3 · 47, the 5 % in Amdahl's example and the numbers in "More practice" are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table (28 Nov 2026, rechecked 7 Dec 2026). The Python examples and the `curl` line of section 11 were run on 9 Dec 2026. The diagrams are drawn by `tools/diagrams_ep12.py`.
