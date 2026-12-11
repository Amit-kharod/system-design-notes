# Episode 14: Health Checks & Backup Load Balancer

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 14, the fourth episode of Module 2 ("The front door"). The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [Health Checks & Backup Load Balancer Explained (System Design Ki Pathshala Ep 14)](https://youtu.be/XUVPbIvt1ik), public from Sun 13 Dec 2026, 8:30 PM IST
- PDF of these notes: [ep14-lb-health-checks.pdf](ep14-lb-health-checks.pdf)
- Previous episode: [Ep 13: Load Balancing: L4 vs L7 & Algorithms](../ep13-lb-algorithms/README.md) · Next: Ep 15, forward proxy vs reverse proxy

The opening numbers are real: **Jeff Dean** of Google, in his keynote slides at LADIS 2009 (a workshop on large distributed systems). The walk-through is **your own train-booking app** on AWS (Amazon Web Services) in its **Mumbai** region (`ap-south-1`), at the moment **Tatkal** opens. Every setting is real and comes from the tools' own documentation: the defaults of AWS's **Application Load Balancer** (ALB), **HAProxy**, **Nginx** and **keepalived**, and Mumbai's three Availability Zones. Nothing here says how Google, IRCTC or any bank is built. Things marked **EXAMPLE** are made up to explain an idea: your app and its 10 servers, the user **Rahul**, every IP address (`203.0.113.x` and `10.0.1.x`), the request line `POST /book`, the one shared database, 5,000 requests a second, the `/health` route, Server 6's crash at 10:00:05 and the 9:59:30 AM clock, the 10-second interval, the 9:30 AM restart of Server 9 and its 40 bookings, the ALB's name, the "server down" counter, and the numbers in "More practice".

## In one minute

- **Machines will crash.** Jeff Dean (Google, 2009): a **cluster** is thousands of machines working together, and a new cluster sees about **1,000 machine failures in its first year**: 1,000 ÷ 365 ≈ **3 machines a day**. An app keeps running anyway because of two things this episode explains.
- **Load balancer** = the software in front of all the servers that spreads the **load** (the work coming in) over them. The phone knows **only its address**; the servers have inside addresses. Its simplest rule is **round robin** (in turn, then from the top), the default in AWS's ALB and in Nginx: 5,000 requests a second ÷ 10 servers = **500 each**.
- **Question 1: how does it know a server is dead?** A **health check**: every few seconds it sends each server a small request on a path like `/health`. **200 OK** = pass. No answer in time, or another code = fail.
- **ALB defaults**: **interval 30 s** (time between checks), **timeout 5 s** (wait for the answer), **unhealthy threshold 2** (2 fails in a row → out), **healthy threshold 5** (5 passes in a row → back, 5 × 30 = **150 s**). One miss is not death.
- **At Tatkal**: a server dies, and the ALB can take **about 1 minute** to notice: 500 a second × 60 = **up to 30,000 errors**. Interval 10 s → about 20 s → about **10,000**. HAProxy's defaults (`check`, every **2 s**, out after **3** fails, back after **2**): about **6 s**. But not too fast: a slow server marked dead pushes its load onto the rest (a **downward spiral**).
- **What `/health` checks**: the server itself (program running, disk not full), **not the shared database**, or one slow database makes every server "unhealthy" at once. Then the ALB **fails open**: all unhealthy → it sends to all.
- **Active** checks: the load balancer asks (`/health`; ALB, HAProxy). **Passive** checks: it watches real requests (free Nginx: `max_fails=1 fail_timeout=10s`, one failure → skipped for 10 s).
- **Draining**: to remove a server on purpose, no new requests, running ones finish; the ALB waits up to **300 s** (and stops waiting once the server is empty).
- **Question 2: what if the load balancer dies?** One load balancer is a **single point of failure** (SPOF). Fix: a **main** and a **backup** machine sharing one **virtual IP**; **keepalived** (using **VRRP**, the Virtual Router Redundancy Protocol) sends "I'm OK" every **1 s**; after a little over 3 s of silence the backup takes the address: **failover** in under **4 s**. Or AWS's **ALB**: not one machine but a **node in each Availability Zone** you pick (at least 2), reached by a **DNS name**, not one fixed IP.

## 1. "Server down hai, kal aana": machines will crash

"Server down है, कल आना" ("the server is down, come back tomorrow"): you have heard it at a bank, a post office or an Aadhaar center. But you have hardly ever seen **Google Search** down.

In 2009, Google's **Jeff Dean** gave a keynote at LADIS 2009, "Designs, Lessons and Advice from Building Large Distributed Systems". Two of his slides:

- "Google Cluster Environment": "Cluster is 1000s of machines". A **cluster** = a group of machines joined together and working as one.
- "The Joys of Real Hardware": "Typical first year for a new cluster:" … "~1000 individual machine failures" (and "~thousands of hard drive failures").

So about **1,000 ÷ 365 = 2.74, about 3 machines a day** (our arithmetic). Another slide says it in five words: "Things will crash. Deal with it!"

![Machines fail every day: Jeff Dean's numbers](diagrams/01-things-will-crash.svg)

**The question of this episode.** Machines fail every day, yet the app keeps running. How? The answer is in section 13. (The slides give only the numbers; nothing here says how Google itself is built.)

## 2. The example: your app on 10 servers at Tatkal

**Tatkal** = last-minute train tickets that open **one day before the journey**, at a fixed time: AC classes at **10:00 AM**, non-AC at **11:00 AM** (IRCTC, via Business Today, 13 Apr 2025).

Two words first:

- **Server** = a computer an app runs on.
- **Request** = a message from the phone to a server.

Now the example (EXAMPLE):

1. Your own train-booking app runs on **10 servers**.
2. At **10:00:00** Tatkal opens. At **10:00:05**, one of the servers, **Server 6**, crashes.
3. In that same second, a user of your app, **Rahul**, presses **Book Now**. Which server does his request go to? And what if it goes to the crashed one?

Which server a request goes to is decided by a piece of software that sits **in front of all the servers**. The work coming to the servers is called **load**; this software balances the load over the servers, so it is called a **load balancer**.

![The example: 10 servers, one crashes at 10:00:05](diagrams/02-the-example.svg)

Today, two questions:

1. **How does the load balancer find a dead server?** (sections 4-9)
2. **What if the load balancer itself crashes?** (sections 10-12)

## 3. The front door: request, server, load balancer

From the very basics:

- Every tap in your app becomes a message that travels over the internet, like "book this ticket": a **request**. The computer that answers it ("ticket booked") is a **server**.
- Most apps do not buy servers; they rent them, for example from **AWS** (Amazon Web Services). Say your 10 servers are in AWS's **Mumbai** data centers: buildings full of servers.
- Every machine on the internet has an address, its **IP address** (IP = Internet Protocol): like a house address, but in numbers. The address takes a request to the right machine.
- The **first line** of a request says what the app wants, like `POST /book` ("book a ticket"). The part `/book` is the **path** (the request line has three parts: method, target, version; RFC 9112 §3).

**Now picture a DMart billing area on a Saturday evening**: 10 counters and, say, one long line for all of them. At the head of the line stands a DMart staff member who tells each next customer "go to counter 4". Customers do not have to keep track of the counters, and the staff member never sends anyone to a closed counter.

In front of servers, the **load balancer** does this job: every request comes to it first, and it forwards the request to one server.

- A load balancer is software. On AWS it comes ready-made: for apps, the **Application Load Balancer** (**ALB**). On your own servers you can run free tools like **Nginx** (said "engine x") or **HAProxy**.
- **Rahul's phone knows only the load balancer's address.** The servers' own addresses are not seen from outside; they work only inside AWS ("your targets do not need public IP addresses", AWS, How Elastic Load Balancing works).
- One more assumption (EXAMPLE): all 10 servers save bookings in **one shared database** (software that saves data), which every server can read.

![The front door: the phone knows only the load balancer's address](diagrams/03-front-door.svg)

**How the load balancer picks a server.** It uses a rule, called an **algorithm**. There are several (they are [Ep 13](../ep13-lb-algorithms/README.md)'s topic); this episode needs only the simplest. Back to DMart: the first customer goes to counter 1, the second to counter 2, and after the tenth, counter 1 again. That is **round robin**: in turn, and after the end, from the top.

Say at Tatkal your app gets **5,000 requests a second** (EXAMPLE). With round robin, each server gets 5,000 ÷ 10 = **500 a second**.

It is the **default** (what runs if you change nothing) in both AWS's ALB ("The default routing algorithm is round robin") and Nginx (with no method set, "it defaults to round-robin").

![Round robin: in turn, then from the top](diagrams/04-round-robin.svg)

## 4. Health checks: how the load balancer finds a dead server

**First question: how does the load balancer know which server is dead?**

In DMart, the staff member glances along the counters every few minutes: a counter with no cashier gets no more customers.

The load balancer does the same, every few seconds: it asks each server "are you OK?". This is a **health check**.

1. The server's code has a small path for it, like `/health` (EXAMPLE).
2. The load balancer sends a small request to that path.
3. Every answer from a server comes with a three-digit number, the **status code** ("The status code of a response is a three-digit integer code", RFC 9110 §15). **200** means **OK**: all is well (status codes in full: [Ep 6](../ep06-status-headers-cookies/README.md)).

The conversation, at 9:59:30 AM, before Tatkal opens:

```text
load balancer → Server 6:   GET /health
Server 6 → load balancer:   200 OK          (Server 6 is healthy)
```

![A health check: GET /health, 200 OK](diagrams/05-health-check.svg)

## 5. The ALB's settings: interval, timeout and thresholds

AWS's ALB, by default ([AWS, Health checks for ALB target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html), for servers registered as instances or IP addresses):

| Setting | Default | What it means |
|---|---|---|
| **Interval** | **30 s** | the time between two checks of one server |
| **Timeout** | **5 s** | no answer within 5 s → the check fails |
| **Unhealthy threshold** | **2** | 2 failed checks **in a row** → the server is out: no new requests |
| **Healthy threshold** | **5** | 5 passed checks **in a row** → back in: 5 × 30 = **150 s**, two and a half minutes |
| **Success codes** | **200** | the answer that counts as a pass |
| Path | `/` | we set it to `/health` (EXAMPLE) |

Why not throw a server out after one failed check? Because a single network delay can happen to anyone. **One miss is not death.** AWS: "If the health checks exceed **UnhealthyThresholdCount** consecutive failures, the load balancer takes the target out of service."

So the ALB's default in one line: **a check every 30 s, wait 5 s for the answer, 2 fails in a row → out, 5 passes in a row → back.**

![ALB defaults and what the thresholds do](diagrams/06-alb-defaults.svg)

> **Beyond the video: the ranges, and the states of a server.** The same AWS page gives the ranges you may set: interval **5-300 s**, timeout **2-120 s**, both thresholds **2-10**, success codes anything from **200 to 499** (for example "200-299"). Each copy of the load balancer (a **node**, section 12) checks every server on its own: "Each load balancer node checks the health of each target". A **new** server gets no requests until it passes: "After your target is registered, it must pass one health check to be considered healthy." The ALB shows each server's state as one of `initial` (being registered, first checks running), `healthy`, `unhealthy`, `unused`, `draining` (section 9) and `unavailable` (health checks turned off).

## 6. What this means at Tatkal: up to 30,000 errors

Remember: Server 6 crashed **5 seconds** after Tatkal opened (EXAMPLE).

1. A check every 30 s, and 2 fails needed: the load balancer can take **about 1 minute** to find out (the checks at about +30 s and +60 s both fail).
2. In that minute, round robin keeps sending **1 request in 10** to Server 6: 5,000 ÷ 10 = **500 a second**.
3. 500 × 60 = **up to 30,000 requests fail**, right in Tatkal's first minute. If Rahul's request was one of them, he got an error too.

The user sees a **502** or **504**: the server behind the load balancer did not answer properly. AWS's troubleshooting page gives 502 when the server answers the connection with a reset (TCP RST), and 504 when the load balancer cannot connect within 10 seconds.

![Server 6 crashes at 10:00:05: about a minute to find out](diagrams/07-tatkal-minute.svg)

**So for such an app, keep the interval short.** At most, a dead server keeps getting requests for **interval × unhealthy threshold**:

| Setup | Interval × fails | Dead server gets requests for | Failed requests (500 a second) |
|---|---|---|---|
| ALB defaults | 30 s × 2 | about 60 s | up to 30,000 |
| ALB, interval 10 s | 10 s × 2 | about 20 s | about 10,000 |
| HAProxy defaults | 2 s × 3 | about 6 s | about 3,000 (500 × 6, our arithmetic) |

**HAProxy** checks a server only if you switch it on: with `check` on the server's line ("when not set, no health checking is performed", HAProxy manual). Then its defaults are faster than the ALB's: a check every **2 s** (`inter`), out after **3** fails (`fall`), back after **2** passes (`rise`). Written out:

```text
server s6 10.0.1.6:8080 check inter 2s fall 3 rise 2
```

(`inter 2s fall 3 rise 2` are the defaults; writing `check` alone gives the same. The name and address are EXAMPLES.)

![Shorter checks, fewer errors](diagrams/08-faster-checks.svg)

**But not too fast either.** Say in the rush one server is slow for 6 seconds (EXAMPLE) and gets marked dead. Its load moves to the other 9 (5,000 ÷ 9 ≈ 556 a second each, our arithmetic), and they slow down too. Mark one more dead, and the remaining 8 get 625 each. The AWS Builders' Library article "Implementing health checks" (David Yanacek, 5 Dec 2019) warns: "Taking servers out of service during an overload can cause a downward spiral."

So interval and thresholds are a **balance**: catch a dead server fast, but do not throw anyone out for one small delay.

![Not too fast: a downward spiral](diagrams/09-not-too-fast.svg)

> **Beyond the video: what HAProxy's check actually sends.** With only `check`, HAProxy does a **TCP-level** check: "A basic TCP-layer health check tries to connect to the server's TCP port", and a connection counts as a pass (HAProxy documentation, "Health checks"). That proves the port is open, not that the app works. Add `option httpchk` and it sends a real HTTP request instead (by default `OPTIONS /`); "If the response status code is in the 2xx or 3xx range, the server is healthy". If `timeout check` is not set, `inter` also serves as the check's timeout (HAProxy configuration manual).

## 7. What /health should check, and fail open

What should `/health` do? Checking the **server's own things** is fine: the program is running, the disk is not full. The Builders' Library calls these **local** checks (for example, an "Inability to write to or read from disk").

**But if `/health` also checks the database**, and the database is slow for a minute (EXAMPLE), then **all 10 servers turn unhealthy at once**, though they themselves are fine. One shared problem takes out every server.

For this case the ALB has a rule: **if every server is unhealthy, it sends requests to all of them**, without looking at health. AWS: "if all targets fail health checks at the same time in all enabled Availability Zones, the load balancer fails open." This is called **fail open**. The reason is simple: **some errors are better than the whole app down.**

![What /health should check, and fail open](diagrams/10-what-health-checks.svg)

> **Beyond the video: three kinds of health check.** The Builders' Library article names three: **liveness checks** (basic connectivity: is the process up and answering, for example an HTTP request that gets 200), **local health checks** (can this server do its work: disk, critical processes), and **dependency health checks** (can it talk to the systems it needs, like a database). Dependency checks are the risky ones: "If the dependency is down, the service also goes down, creating a cascading failure". Its advice: the load balancer's check stays liveness and local; dependencies are watched by other monitoring. Real frameworks ship a ready `/health`: Spring Boot Actuator maps it to `/actuator/health`, answering 200 when UP and **503** when DOWN, and its docs say a liveness check "should not depend on health checks for external systems".

## 8. Active and passive health checks

There is a second way to check health: **do not ask at all; watch the real requests.**

The free version of **Nginx** works like this: the moment one request to a server fails, Nginx gives that server **no requests for the next 10 seconds**, then tries it again with one real request. Written out with its defaults:

```text
upstream app {
    server 10.0.1.6:8080 max_fails=1 fail_timeout=10s;    # EXAMPLE address; defaults written out
}
```

- `max_fails=1`: one failure is enough (default 1).
- `fail_timeout=10s`: the failures are counted within 10 s, and the server is then "considered unavailable" for 10 s (default 10 s; nginx upstream module).

This is a **passive health check**: it learns from real traffic. The separate `/health` requests of the ALB and HAProxy are **active health checks**: the load balancer asks on its own. Nginx's active checks (`health_check`) are only in the paid NGINX Plus ("available as part of our commercial subscription").

| | Active | Passive |
|---|---|---|
| How | separate small requests to `/health`, every interval | watches the real requests |
| Who | AWS ALB, HAProxy (`check`) | free Nginx (`max_fails`, `fail_timeout`) |
| Extra requests | yes | none |
| The catch | a check can pass while real requests fail | a real user's request is the one that fails first |

![Active vs passive health checks](diagrams/11-active-passive.svg)

So, two kinds of health check: **active** if the load balancer asks, **passive** if it watches real requests. And if every server is unhealthy, the ALB **fails open**.

> **Beyond the video: backup servers inside one load balancer.** Both tools can keep a server that gets no requests until the others are gone. Nginx's `backup` parameter "marks the server as a backup server. It will be passed requests when the primary servers are unavailable" (nginx upstream module); its `down` parameter "marks the server as permanently unavailable", for a server you take out on purpose. HAProxy has a `backup` parameter on the server line with the same idea, and `observe layer7` turns on passive checks next to its active ones (HAProxy documentation). These are backups of **servers**; a backup of the **load balancer** itself is section 11.

## 9. Draining: taking a server out on purpose

Last case: **you** remove a server. Say at **9:30 AM** (EXAMPLE) you want to restart **Server 9** to put new code live.

At that moment Server 9 has **40 bookings** running, with payments (EXAMPLE). Stop it at once, and **40 payments are cut in the middle**.

A DMart cashier going on a break first puts up a **"Counter Closed"** board: no new people, but those already in line are billed.

1. You tell the load balancer: take Server 9 off the list.
2. The load balancer sends Server 9 **no new requests**, but lets the **running ones finish**. This is **draining** (AWS shows the server's state as `draining`).
3. AWS's ALB waits up to **300 seconds** (5 minutes) by default, its **deregistration delay**; if the requests finish earlier, the server leaves right then.
4. Restart, the health checks pass, and Server 9 is back in the line.

AWS also says why the wait matters: if a draining server closes a connection before the delay is over, "the client receives a 500-level error response". (Draining also came up in [Ep 12](../ep12-scaling/README.md), when auto scaling removes a server.)

![Draining Server 9 before a restart](diagrams/12-draining.svg)

**Recap.** A **health check** catches a dead server, the **thresholds** stop false alarms, and **draining** keeps running requests from being cut.

## 10. What if the load balancer itself dies?

**Second question.** The DMart staff member at the head of the line suddenly falls ill and goes home. Then what?

In DMart, customers might walk to a counter on their own. **Rahul's phone cannot**: it knows only the load balancer's address, and the servers cannot be seen from outside. So if the load balancer crashes, **the whole app is down**, even though the 10 servers behind it are fine.

A part whose loss stops everything is a **single point of failure** (SPOF). AWS's own rule: "A fundamental principle for service design in AWS is to avoid single points of failure" (AWS Well-Architected, REL10-BP01).

![One load balancer is a single point of failure](diagrams/13-spof.svg)

## 11. The backup: a virtual IP and keepalived

DMart's fix: **two staff members**, one at the head of the line and one close by, who takes his place the moment he leaves.

On your own servers this means **two load balancer machines**, for example two HAProxy machines:

- The **main** machine does all the work.
- The **backup** only waits.

But Rahul's phone knows **one address**. If the main machine stops, the backup must answer **on that same address**.

**Picture DMart again:** customers go to whichever staff member holds the **"BILLING"** board. If he leaves, the other one picks up the same board. For load balancers, that board is an **IP address** that sits on the main machine now but can **move** to the backup: a **virtual IP** (EXAMPLE: `203.0.113.10`).

Picking up the board is done by a free tool called **keepalived**, which runs on both machines ("High availability comes from the VRRP protocol", keepalived.org; **VRRP** = Virtual Router Redundancy Protocol, RFC 9568):

1. Every **1 second**, the main machine sends the backup a message: "I'm OK" (keepalived's `advert_int 1`).
2. If no message comes for **a little over 3 seconds**, the backup takes the address, and requests flow again in **under 4 seconds**.
3. Switching from the main machine to the backup is called **failover**.

![Two load balancers sharing a virtual IP](diagrams/14-virtual-ip.svg)

Where "a little over 3 seconds" comes from (keepalived.conf manual: "Advertisement timeout is 3 * advert_int + skew_time"; the same rule in RFC 9568):

- 3 missed messages: 3 × 1 s = 3 s.
- Plus a short safety wait, the **skew**: (256 − priority) ÷ 256 × 1 s. With the backup at priority 100: 156 ÷ 256 ≈ **0.61 s**.
- In all about **3.61 s**: under 4 seconds. (The manual's own example, priority 128, gives 3.5 s.)

![Failover in about 3.6 seconds](diagrams/15-failover.svg)

So: **2 machines, 1 address that can move, and if the main one stops, the backup in under 4 s.**

A minimal keepalived setup for the backup looks like this (EXAMPLE name, interface and address; the structure follows the keepalived.conf manual):

```text
vrrp_instance LB {
    state BACKUP            # the main machine says MASTER
    interface eth0
    virtual_router_id 51    # the same number on both machines
    priority 100            # the main machine gets a higher one, e.g. 150
    advert_int 1            # "I'm OK" every 1 second
    virtual_ipaddress {
        203.0.113.10        # the address that moves
    }
}
```

> **Beyond the video: why the skew exists.** If several backups wait for the same main machine, they should not all grab the address in the same instant. The skew makes a backup with a **higher priority wait less** (priority 200: (256 − 200) ÷ 256 ≈ 0.22 s), so it wins. RFC 9568 (VRRP version 3, April 2024) replaced RFC 5798 with the same timers and renamed the "Master" state "Active"; keepalived's settings still say `MASTER` and `BACKUP`.

## 12. AWS's ALB: nodes in Availability Zones

And AWS's ALB is **not one machine** at all.

- AWS's Mumbai data centers are in **3 groups** (zone IDs `aps1-az1`, `aps1-az2`, `aps1-az3`). Each group is many kilometers from the others, with its own power and network ("one or more discrete data centers with redundant power, networking, and connectivity", AWS), so that a fire or power cut in one leaves the other two running. Each group is an **Availability Zone** (AZ).
- For an ALB you must pick **at least 2 zones** ("it is a requirement that you enable at least two or more Availability Zones"), and AWS runs one **node** of the load balancer, a copy, in each.
- So an ALB has **no single fixed IP address**: AWS gives it a **name** instead (EXAMPLE: `tatkal-app-lb-1234567890.ap-south-1.elb.amazonaws.com`).
- The phone looks that name up and gets the address of a node in one of the zones, the way a contact name gives you a number. That lookup is **DNS** ([Ep 3](../ep03-dns/README.md)): "The Amazon DNS servers return one or more IP addresses to the client. These are the IP addresses of the load balancer nodes".
- If one zone has a problem, the node in the other zone keeps taking requests.

![The ALB: a node in each zone, behind one name](diagrams/16-alb-zones.svg)

**Recap.** Keep a copy of the load balancer too: **two machines and a virtual IP**, or an **ALB across several zones**.

> **Beyond the video: why a name and not an address.** AWS: "As traffic to your application changes over time, Elastic Load Balancing scales your load balancer and updates the DNS entry. The DNS entry also specifies the time-to-live (TTL) of 60 seconds. This helps ensure that the IP addresses can be remapped quickly" (How Elastic Load Balancing works; TTL = time to live, how long a phone may keep the answer). So the addresses behind the name can change from one minute to the next: point your own domain at the load balancer's **name**, never at one of the IPs you happen to see today. The node that gets a request then sends it to a healthy server "using its private IP address".

## 13. The answer to the question of section 1

The load balancer sits in front of all the servers. It picks a server by its **algorithm**, catches a **dead server** with health checks (and drains a server you remove), and keeps a **copy of itself** (a backup with a virtual IP, or nodes in several zones). That is how an app keeps running even when some machines fail every day.

## 14. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Our question**: written by us to test the idea.

The first two are the video's interview round. Try each one before you read the answer.

### From the video

**1. Design a load balancer so that servers can easily be added and removed.**

*Reported · Media.net (an online ads company) · SDE 1 (Software Development Engineer 1), experienced · round 4, the manager's round · Naukri Code360, 2021.* The question as the candidate wrote it: "Design a load balancer in such a way that we can easily add or remove nodes from the system". [The post](https://www.naukri.com/code360/interview-experiences/medianet/interview-experience-aug-2021-exp-0-2-years-2-2014)

**Answer:**

1. **Adding a server**: it gets requests only after its **health check passes** (on the ALB a new server must pass one check first).
2. **Removing a server**: **drain** it first: no new requests, running ones finish (ALB default: up to 300 s), then take it out.
3. **A server that crashes**: **health checks** take it out on their own, with a sensible **interval, timeout and thresholds** (ALB default 30 s / 5 s / 2 fails out / 5 passes back; shorter for a rush like Tatkal, but not so short that one delay throws a server out).
4. **The app knows only the load balancer's address**, so adding or removing servers behind it changes nothing for the app. AWS: "You can add and remove targets from your load balancer as your needs change, without disrupting the overall flow of requests to your application".

A strong answer also says the servers must be **stateless** (sessions in a shared store or tokens, [Ep 12](../ep12-scaling/README.md)), so any server can take any request, and names how requests are spread over a changing set of servers ([Ep 13](../ep13-lb-algorithms/README.md)).

**2. Will the load balancer itself be a single point of failure?**

*Reported · GitHub · SDE 2 (Full Stack Developer) · round 2, high-level design · LeetCode Discuss, posted 21 Jan 2022.* In the candidate's words: "Will Load balance be the single point of failure ?" [The post](https://leetcode.com/discuss/post/1707076/github-interview-experience-sde-2-full-s-4o82/)

**Answer: yes, if it is one machine.** Two fixes:

1. **Main + backup with a virtual IP**: two load balancer machines; keepalived (VRRP) sends "I'm OK" every second, and when the main one stops, the backup takes the shared address within a few seconds (about 3.6 s): **failover**. The clients never change the address they use.
2. **A managed load balancer across zones**, like AWS's ALB: AWS runs a node in each of at least **2 Availability Zones**, behind one DNS name; if one zone fails, the other keeps serving.

![Interview answers on one page](diagrams/17-interview-answers.svg)

### More practice

**3. Your ALB checks every 10 s and marks a server out after 3 fails in a row. A server that gets 200 requests a second dies. At most how many of its requests fail before it is out?** *Our question.* 10 × 3 = 30 s; 200 × 30 = **6,000** requests.

**4. A server came back. With an interval of 10 s and a healthy threshold of 3, how soon does it get requests again?** *Our question.* 3 passes in a row × 10 s = **30 s**.

**5. Why not check every second and throw a server out after one failed check?** *Our question.* One network delay or one slow moment would throw out healthy servers (false alarms), and under heavy load each server thrown out pushes its share onto the rest, which then slow down too: a downward spiral. (The ALB does not even allow it: its interval is at least 5 s and its thresholds at least 2.)

**6. Your `/health` route runs a query on the shared database. The database is slow for two minutes. What happens on an ALB, and how would you change the design?** *Our question.* Every server fails its check at once; the ALB fails open and sends requests to all of them anyway, so health checks stop protecting you. Keep `/health` local (process up, disk fine, can answer) and watch the database with separate monitoring.

**7. Free Nginx uses passive checks. A server dies at night when no requests come. When does Nginx find out?** *Our question.* Only when the next real request to it fails: that first user's request fails, then the server rests for `fail_timeout` (10 s by default). An active check would have found it without any user paying for it.

**8. You deploy new code to 10 servers behind an ALB without downtime. What do you do for each server?** *Our question.* One server (or a few) at a time: deregister it, let it **drain** (up to 300 s by default, shorter if it empties), restart with the new code, register it again, wait until its **health checks pass**, then move to the next. The others keep serving all along.

**9. keepalived sends an advert every 1 s and the backup has priority 200. After how long does it take over?** *Our question.* Skew = (256 − 200) ÷ 256 × 1 s ≈ 0.22 s; 3 × 1 s + 0.22 s ≈ **3.22 s**.

**10. Why does AWS give an ALB a DNS name instead of one IP address, and what should your own domain point to?** *Our question.* An ALB is several nodes, one per enabled Availability Zone, and their addresses can change; DNS returns the current node addresses (TTL 60 s). So point your domain at the load balancer's **name**, not at an IP you saw once.

## 15. Try it yourself

1. **A `/health` route and its status code.** Save this as `health_server.py` (Python standard library only):

```python
from http.server import BaseHTTPRequestHandler, HTTPServer

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/health":          # the small path the load balancer asks
            self.send_response(200)         # 200 = OK
            self.end_headers()
            self.wfile.write(b"OK")
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, *args):           # keep the terminal quiet
        pass

HTTPServer(("127.0.0.1", 8080), Handler).serve_forever()
```

   Run `python3 health_server.py`, and in a second terminal ask it the way a load balancer would:

```bash
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8080/health
curl -s -o /dev/null -w '%{http_code}\n' --max-time 5 http://127.0.0.1:8080/health
```

   The first prints `200`. Stop the server (Ctrl+C) and run the second: it prints `000`, no answer at all (curl exits with code 7, "failed to connect"). That is a failed health check. (Run on 11 Dec 2026.)

2. **The Tatkal arithmetic and the failover time:**

```python
def dead_server_cost(interval, fails, per_second=500):
    """At most interval × fails seconds before the load balancer stops sending to a dead server."""
    seconds = interval * fails
    return seconds, seconds * per_second

for name, interval, fails in [("ALB defaults", 30, 2), ("ALB, interval 10 s", 10, 2), ("HAProxy defaults", 2, 3)]:
    s, errors = dead_server_cost(interval, fails)
    print(f"{name:20} up to {s:2} s, up to {errors:,} failed requests")

print("back in after", 5 * 30, "s =", 5 * 30 / 60, "minutes")      # healthy threshold 5 × interval 30 s

def vrrp_takeover(priority, advert=1.0):
    """VRRP (RFC 9568): the backup waits 3 × advert interval + skew, skew = (256 − priority) ÷ 256 × interval."""
    skew = (256 - priority) / 256 * advert
    return round(3 * advert + skew, 2)

for p in (100, 128, 150):
    print(f"backup priority {p}: takes over after {vrrp_takeover(p)} s")
```

   It prints up to 30,000, 10,000 and 3,000 failed requests (60 s, 20 s and 6 s), `back in after 150 s = 2.5 minutes`, and 3.61 s, 3.5 s and 3.41 s for priorities 100, 128 and 150.

3. **The thresholds, simulated.** One check every 30 s; 2 fails in a row → out, 5 passes in a row → back (the ALB's defaults):

```python
def run(checks, unhealthy=2, healthy=5):
    """checks: one True (pass) or False (fail) per interval."""
    state, fails, passes = "healthy", 0, 0
    for i, ok in enumerate(checks, 1):
        fails, passes = (0, passes + 1) if ok else (fails + 1, 0)
        if state == "healthy" and fails >= unhealthy:
            state = "unhealthy"
        elif state == "unhealthy" and passes >= healthy:
            state = "healthy"
        print(f"check {i:2} at {i * 30:3} s: {'pass' if ok else 'FAIL'} → {state}")

run([True, False, True, False, False, True, True, True, True, True])
```

   The single fail at check 2 changes nothing (one miss is not death); checks 4 and 5 fail in a row, so the server is out at 150 s; it needs checks 6 to 10, five passes, to be back in at 300 s. Change the list and the thresholds and watch the state.

## 16. One-page revision

- **Jeff Dean, LADIS 2009**: cluster = 1000s of machines; new cluster's first year ≈ 1,000 machine failures → 1,000 ÷ 365 ≈ 3 a day. "Things will crash. Deal with it!"
- **Tatkal**: one day before the journey, AC 10:00 AM, non-AC 11:00 AM. **Example**: your app, 10 servers, Server 6 crashes at 10:00:05, Rahul presses Book Now.
- **Words**: server (a computer an app runs on) · request (a message from the phone) · load (the work coming in) · **load balancer** (spreads it; DMart staff member) · AWS = Amazon Web Services · IP = Internet Protocol · path (`/book`) · ALB = Application Load Balancer · Nginx, HAProxy (free) · algorithm · **round robin** (in turn; default in ALB and Nginx; 5,000 ÷ 10 = 500 each).
- **The phone knows only the load balancer's address**; servers have inside addresses only.
- **Health check** = "are you OK?" every few seconds on `/health`; **200 OK** = pass (status code = three-digit number).
- **ALB defaults**: interval 30 s · timeout 5 s · unhealthy threshold 2 (in a row → out) · healthy threshold 5 (in a row → back, 150 s) · success code 200 · path `/`. New server: must pass one check first.
- **Tatkal cost**: ≈ 1 minute to notice → 500 × 60 = up to 30,000 errors (502 / 504). Interval 10 s → 20 s → 10,000. **HAProxy** `check` (off unless set): inter 2 s, fall 3, rise 2 → ≈ 6 s.
- **Not too fast**: a slow server marked dead pushes load onto the rest → downward spiral (Builders' Library). Balance: catch it fast, do not panic on one delay.
- **What /health checks**: local (process, disk), **not** the shared database. All unhealthy → ALB **fails open** (sends to all): some errors < whole app down.
- **Active** = LB asks (`/health`; ALB, HAProxy). **Passive** = watches real requests (free Nginx: `max_fails=1 fail_timeout=10s`; active checks only in NGINX Plus).
- **Draining**: no new requests, running ones finish; ALB deregistration delay 300 s = 5 min, ends early when empty (Counter Closed board). Server 9 at 9:30 AM, 40 bookings.
- **SPOF** = single point of failure: one LB dies → app down though 10 servers are fine.
- **Main + backup + virtual IP** (the "BILLING" board): **keepalived** (VRRP, RFC 9568) "I'm OK" every 1 s; backup takes over after 3 × 1 s + skew ((256 − 100) ÷ 256 ≈ 0.61 s) ≈ 3.6 s, under 4 s = **failover**.
- **ALB**: not one machine; Mumbai has 3 **Availability Zones** (aps1-az1/2/3; own power and network, many km apart); at least 2 zones; one **node** per zone; a **DNS name**, not a fixed IP (TTL 60 s); one zone down → the other serves.
- **Interview**: add/remove servers easily → health check before traffic, drain before removal, checks take dead ones out, the app knows only the LB's address · LB a SPOF? → yes if one machine; main + backup + virtual IP, or ALB in 2+ zones.
- Next: Ep 15, forward proxy vs reverse proxy. Nginx and the ALB are also called proxies; so is the middle machine of an office or college network. Both are proxies, yet opposite. How?

## Sources

- The hook: Jeff Dean, [Designs, Lessons and Advice from Building Large Distributed Systems](https://www.cs.cornell.edu/projects/ladis2009/talks/dean-keynote-ladis2009.pdf), LADIS 2009 keynote slides ("Google Cluster Environment", "The Joys of Real Hardware", "Reliability & Availability")
- Tatkal: IRCTC's statement as quoted by Business Today, [No new Tatkal rules from April 15](https://www.businesstoday.in/india/story/no-new-tatkal-rules-from-april-15-irctc-clears-air-on-social-media-misinformation-471844-2025-04-13) (13 Apr 2025)
- AWS load balancing: AWS, [What is an Application Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) · AWS, [How Elastic Load Balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) (round robin default, nodes per zone, two-zone minimum, private addresses, DNS and TTL 60 s) · AWS, [Health checks for Application Load Balancer target groups](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/target-group-health-checks.html) (defaults, ranges, fail open, target states; re-read 11 Dec 2026) · AWS, [Edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) (deregistration delay) · AWS, [Troubleshoot your Application Load Balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/load-balancer-troubleshooting.html) (502, 504) · AWS, [Listener rule condition types](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-condition-types.html) (path)
- Health-check design: David Yanacek, [Implementing health checks](https://builder.aws.com/content/3Ev53O39izHCtWLzp4XU6t8PC1O/implementing-health-checks) (AWS Builders' Library, 5 Dec 2019) · Spring Boot, [Actuator endpoints](https://docs.spring.io/spring-boot/reference/actuator/endpoints.html)
- Nginx and HAProxy: nginx, [Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html) · nginx, [ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) (`max_fails`, `fail_timeout`, `backup`, `down`, `health_check` in the commercial subscription) · [haproxy.org](https://www.haproxy.org/) · HAProxy configuration manual 3.6 (`check`, `inter`, `fall`, `rise`, `backup`) · HAProxy documentation, [Health checks](https://www.haproxy.com/documentation/haproxy-configuration-tutorials/reliability/health-checks/) (TCP check, `option httpchk`, `observe`; read 11 Dec 2026)
- Backup load balancer: [keepalived.org](https://www.keepalived.org/) · [keepalived.conf manual](https://github.com/acassen/keepalived/blob/master/doc/man/man5/keepalived.conf.5.in) (`advert_int`, "3 * advert_int + skew_time") · [RFC 9568, Virtual Router Redundancy Protocol (VRRP) Version 3](https://www.rfc-editor.org/rfc/rfc9568) (April 2024, obsoletes RFC 5798) · AWS Well-Architected, [REL10-BP01](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_fault_isolation_multiaz_region_system.html) (avoid single points of failure) · AWS, [Regions and Availability Zones](https://aws.amazon.com/about-aws/global-infrastructure/regions_az/) · AWS, [Availability Zones by Region](https://docs.aws.amazon.com/global-infrastructure/latest/regions/aws-availability-zones.html) (aps1-az1, aps1-az2, aps1-az3)
- Basics: [RFC 791, Internet Protocol](https://www.rfc-editor.org/rfc/rfc791) · [RFC 9110, HTTP Semantics](https://www.rfc-editor.org/rfc/rfc9110) (§15 status codes, §15.3.1 200 OK) · [RFC 9112, HTTP/1.1](https://www.rfc-editor.org/rfc/rfc9112) (§3 request line) · AWS, [What is a data center?](https://aws.amazon.com/what-is/data-center/)
- Interview write-ups: [Media.net SDE 1, Naukri Code360](https://www.naukri.com/code360/interview-experiences/medianet/interview-experience-aug-2021-exp-0-2-years-2-2014) (2021) · [GitHub SDE 2 (Full Stack Developer), LeetCode Discuss](https://leetcode.com/discuss/post/1707076/github-interview-experience-sde-2-full-s-4o82/) (21 Jan 2022)
- Your app, its 10 servers, Rahul, every IP address, the `POST /book` line, the shared database, 5,000 requests a second, the `/health` route, Server 6's crash, the 10-second interval, the 9:30 AM restart and the 40 bookings, the ALB's name, the keepalived example and the numbers in "More practice" are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table (7 Dec 2026). The Python examples and the `curl` lines of section 15 were run on 11 Dec 2026. The diagrams are drawn by `tools/diagrams_ep14.py`.
