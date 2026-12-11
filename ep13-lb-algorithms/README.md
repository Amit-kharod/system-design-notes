# Episode 13: Load Balancing: L4 vs L7 & Algorithms

**System Design Ki Pathshala · Code Man**

These are the notes for Episode 13, the third episode of Module 2 ("The front door"). The video explains everything step by step in Hindi; these notes follow the same path in simple English, go a little deeper, and are made to be revised quickly before an interview. Boxes marked **Beyond the video** are extra material the video had no time for.

- Video: [Load Balancing: L4 vs L7 & Algorithms Explained (System Design Ki Pathshala Ep 13)](https://youtu.be/AO_6d4iWfXw), public from Sat 12 Dec 2026, 8:30 PM IST
- PDF of these notes: [ep13-lb-algorithms.pdf](ep13-lb-algorithms.pdf)
- Previous episode: [Ep 12: Vertical vs Horizontal Scaling](../ep12-scaling/README.md) · Next: Ep 14, health checks and a backup load balancer

The moment is real: on **31 Dec 2024**, around Tatkal time, thousands of people could not log in or book on **IRCTC**'s site and app (IRCTC = Indian Railway Catering and Tourism Corporation), as Business Today reported. No cause was given, so these notes do not guess what happened inside IRCTC. The walk-through is **your own train-booking app**: ten `m7i.large` servers in AWS's (Amazon Web Services) **Mumbai** data centers behind one load balancer. Real: the AWS Application and Network Load Balancer defaults and the lines quoted from AWS's docs, the Nginx and HAProxy settings, Meta's Katran, port 443, the machine sizes. Things marked **EXAMPLE** are made up to explain an idea: your app and its ten servers, the user **Rahul**, the crash 5 seconds after Tatkal opens, Server 4, every IP address (`203.0.113.x` outside, `10.0.1.x` inside), the 3 booking + 7 search servers, the ALB rule and the load balancer's name, 5,000 requests a second, the `m7i.xlarge` you add, the request times of 50 ms and 3 s, the 12 / 3 / 7 connections, hash 47, the 110 and 90 users, the 2,000 students and the numbers in "More practice".

## In one minute

- A **load balancer** (LB) is software that sits **in front of all the servers**. The app knows only **its** address; every request goes to it first, and it sends each one on to one server. It has **3 jobs**: one address for everyone, spread the requests, skip dead servers. Ready-made on AWS; free on your own machines: **Nginx**, **HAProxy**.
- A request is like a **courier parcel**: a **label** outside (IP address and **port**, for websites and apps usually **443**) and the real message inside. The wrappers are **layers**, numbered 1 to 7 from the bottom: the IP address is on layer **3**, the port on layer **4**, the message (HTTP) on layer **7**.
- **L4** (layer 4) load balancer = the courier-hub sorter: reads **only the label**, never opens the parcel. **Very fast**: AWS's **Network Load Balancer** "can handle millions of requests per second".
- **L7** (layer 7) load balancer = the office receptionist: **opens the parcel** and reads the HTTP request, for example its **path** (`/book`, `/search`), so it can send bookings to booking servers. AWS: the **Application Load Balancer (ALB)**. To read a locked (encrypted) request, it needs your app's **certificate and private key**. A little slower than L4, but smart.
- Very big sites do both: **one fast L4 tier in front of many L7s** (Meta's **Katran**).
- The rule for picking a server is the **algorithm**:
  - **Round robin**: in turn, then from the top; 5,000 requests a second ÷ 10 servers = **500 each**. The **default in AWS ALB and Nginx**. Best when servers are alike and requests are alike.
  - **Weighted round robin**: a bigger server gets a bigger share; weights 1 and 2 → 1 and 2 of every 3 requests. Nginx: `weight=2`.
  - **Least connections**: the server with the fewest open connections (12 / **3** / 7 → the one with 3). Use it when request times vary (a 50 ms search vs a 3 s booking). AWS ALB: **least outstanding requests**.
  - **IP hash**: hash of the user's IP ÷ server count, keep the **remainder**: 47 ÷ 10 → remainder 7 → Server 7, every time (**sticky sessions**). But add an 11th server and **about 91 %** of users move; a whole college shares one IP; the IP changes on mobile data. **Consistent hashing** moves only about 1 in 11.
- The usual fix: keep logins in a **shared database**, so any server will do, and round robin or least connections is enough.

## 1. 31 Dec 2024: one server down

On **31 December 2024**, as **Tatkal** opened (last-minute tickets, booked one day before the journey; AC classes at 10:00 AM, non-AC at 11:00 AM), thousands of people could not log in or book on IRCTC's site and app. Business Today: "A notable outage occurred around 10 AM when users attempted to book Tatkal (emergency) tickets", and "This marks the third such disruption in December". The reason was not given, so we do not guess what happened inside IRCTC.

But it raises a question for **your own** app. Say it runs on **10 servers** (a **server** = a computer that answers the app's requests), and **5 seconds** after Tatkal opens, one of them crashes (EXAMPLE). In that same second, your user **Rahul** presses **Book Now**. Which server does his **request** (a message from the phone) go to? And what if it goes to the crashed one?

The decision "which server gets this request" is taken by a piece of software that sits in front of all the servers. The work coming in to the servers is called **load**; this software **balances** that load across the servers, so it is called a **load balancer**.

Three questions follow:

1. How does it **pick a server**? **This episode.**
2. How does it **know a server is dead**?
3. What if the load balancer **itself dies**?

Questions 2 and 3 (and what happens to Rahul's request) are the next episode.

![The moment and the three questions](diagrams/01-one-server-down.svg)

## 2. Why the phone should not pick a server

First, from the very basics:

- Every tap in your app, like "book this ticket", travels over the internet as a message: a **request**.
- The computer that answers it ("ticket booked") is a **server**.
- Most apps do not buy servers; they **rent** them, for example from **AWS (Amazon Web Services)**. Say your 10 servers are in AWS's **Mumbai data centers**: buildings full of servers.
- Every machine on the internet has an address: its **IP address** (IP = Internet Protocol), like a house address, but in numbers ([Ep 1](../ep01-ip-address/README.md)).

**If the 10 servers were directly on the internet,** Rahul's phone would have to pick one of 10 addresses itself. And if a server crashed, the phone would find out only when its own request failed, and would keep sending requests to that dead address until then.

![Without a load balancer, the phone must pick one of 10 addresses](diagrams/02-without-a-load-balancer.svg)

**Now picture a DMart on a Saturday evening.** 10 billing counters, and (in our picture) **one long line** for all of them. At the head of the line stands a DMart staff member who tells each next customer: "go to counter 4".

- The customer does not have to keep track of the counters.
- The staff member never sends anyone to a **closed** counter.

In front of servers, the **load balancer** does exactly this job: every request comes to it first, and it sends the request on to one server.

![The DMart picture](diagrams/03-dmart-line.svg)

A load balancer is **software**. On AWS it comes **ready-made** (Elastic Load Balancing: "Elastic Load Balancing automatically distributes your incoming traffic across multiple targets"); on your own servers you can run **free** tools like **Nginx** (said "engine x") or **HAProxy** ("a free, very fast and reliable reverse-proxy offering high availability, load balancing", [haproxy.org](https://www.haproxy.org/)).

## 3. Rahul's request, step by step

1. The app knows **one address only**: the load balancer's (`203.0.113.10`, EXAMPLE).
2. Rahul's phone sends its request to that address: "book this ticket".
3. The load balancer picks one of the 10 servers, say **Server 4**, and forwards the request to it.
4. Server 4 makes the booking and answers the load balancer, "ticket booked", and the load balancer passes the same answer back to Rahul's phone.

Rahul's phone **never talks to Server 4 directly**: from the internet, only the load balancer is visible. The servers have only **inside addresses** (`10.0.1.1` … `10.0.1.10`, EXAMPLE), which work only inside AWS, and the load balancer forwards requests to those. AWS: the load balancer "selects a healthy registered target and sends the request to the target using its private IP address", and "your targets do not need public IP addresses" ([AWS, How Elastic Load Balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html)). (Private addresses: [Ep 2](../ep02-subnet-mask-nat/README.md).)

![Rahul's request, step by step](diagrams/04-request-walk.svg)

**The gain:** before Tatkal, add 5 servers, or remove one, and **the app's address stays the same**. AWS: "You can add and remove targets from your load balancer as your needs change, without disrupting the overall flow of requests to your application" ([AWS, What is an Application Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)).

So the load balancer has **3 jobs**:

1. **One address** for everyone.
2. **Spread the requests** across the servers.
3. **Skip dead servers.**

![The load balancer's three jobs](diagrams/05-three-jobs.svg)

> **Beyond the video: how the app finds the load balancer.** A real app uses a **name**, not a number, and DNS turns it into addresses ([Ep 3](../ep03-dns/README.md)). An AWS load balancer gets a name like `tatkal-app-lb-1234567890.ap-south-1.elb.amazonaws.com` (EXAMPLE). AWS: "The Amazon DNS servers return one or more IP addresses to the client. These are the IP addresses of the load balancer nodes for your load balancer", and the DNS entry has a time-to-live of **60 seconds**, so the addresses "can be remapped quickly in response to changing traffic" ([AWS, How Elastic Load Balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html)). So "one address" is really one **name**, and the load balancer itself runs on several machines (nodes) behind it.

> **Beyond the video: the server no longer sees Rahul's IP.** The request reaches Server 4 from the load balancer, so the server sees the **load balancer's** address. An L7 load balancer adds Rahul's address in a header, **`X-Forwarded-For`**. AWS: "Because load balancers intercept traffic between clients and servers, your server access logs only contain the IP address of the load balancer"; by default the ALB "stores the IP address of the client in the `X-Forwarded-For` request header and passes the header to your server" ([AWS, HTTP headers and Application Load Balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html)). AWS also warns that its entries can be trusted only if added by systems you control.

## 4. What can a load balancer see? The parcel and its label

Before picking a server, one thing to know. Some load balancers **read inside** the request to pick a server (for example, booking requests to separate servers); others **don't look inside at all**, and just forward very fast. So: what can a load balancer see in a request?

**Every request travels like a courier parcel:** inside, the app's real message; outside, a **label**.

- On the label, next to the **IP address**, is a **port**. The port says **which app on that machine** should get the parcel: like a flat number after a building's address. TCP's specification: "TCP uses port numbers to identify application services" ([RFC 9293](https://www.rfc-editor.org/rfc/rfc9293)).
- Websites and apps usually use **port 443**: "TCP port 443 (the reserved port for HTTP over TLS) is the default" ([RFC 9110 §4.2.2](https://www.rfc-editor.org/rfc/rfc9110)). So the label on Rahul's request says: **the load balancer's IP address, port 443**.

**Wrappers inside wrappers.** In a courier, a letter goes into an envelope, and the envelope into a box, each with its own address. On the internet, too, the message goes in several wrappers. Each wrapper is called a **layer**, and engineers number them **1 to 7 from the bottom** (the OSI model, OSI = Open Systems Interconnection; all seven in [Ep 9](../ep09-osi-layers/README.md)):

| Layer | What is on it | In the parcel |
|---|---|---|
| **7** | the real message, written in **HTTP** (HyperText Transfer Protocol): "book this ticket" | the letter inside |
| 4 | the **port** (in TCP, Transmission Control Protocol; [Ep 4](../ep04-tcp-udp/README.md)) | the label |
| 3 | the **IP address** | the label |
| 1, 2, 5, 6 | not needed today | |

Remember just two numbers, **4 and 7**: load balancers are named after them. Everything on the label is up to layer 4; the message inside is layer 7, the top of the numbering.

![The parcel, its label and the seven layers](diagrams/06-parcel-and-layers.svg)

## 5. L4: the courier-hub sorter

Picture the sorter at a courier hub: he reads only the **address and flat number** on a box and drops it into the right van. What is inside, he does not know.

A **layer 4 load balancer (L4)** does the same: it reads only the label, **IP address and port**, and **never opens the parcel**.

That is why L4 is **very fast**. AWS's **Network Load Balancer (NLB)** works at layer 4: "A Network Load Balancer functions at the fourth layer of the Open Systems Interconnection (OSI) model. It can handle millions of requests per second" ([AWS, What is a Network Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html)). HAProxy's manual says the same about its layer-4 mode, `mode tcp`: "no layer 7 examination will be performed".

**So far:** a request is a parcel; its label carries the IP address and port; L4 reads only that label and forwards the request.

![L4 reads only the label](diagrams/07-l4-reads-the-label.svg)

> **Beyond the video: how an NLB picks a server.** Since it never reads the request, an L4 balancer picks by the label alone. AWS's NLB "selects a target using a flow hash algorithm based on the protocol, source IP address, source port, destination IP address, destination port, and TCP sequence number", and "Each individual TCP connection is routed to a single target for the life of the connection" ([AWS NLB](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html)). So an L4 balancer balances **connections**, not individual requests: many requests sent over one long connection all land on the same server.

## 6. L7: the receptionist who opens the letter

Now picture an office **receptionist**: she opens each letter and reads it, then sends the bills to Accounts and the job applications to HR (Human Resources).

A **layer 7 load balancer (L7)** does the same: it **opens the parcel and reads the request inside**.

- That request is written in the language of the web: **HTTP**, the HyperText Transfer Protocol ([Ep 5](../ep05-http/README.md)).
- Its first line says what the app wants: `/search` (find trains) or `/book` (book a ticket). This part is the **path**.

```text
GET /search?from=NDLS&to=BCT HTTP/1.1      ← GET = ask for something; path /search
POST /book HTTP/1.1                        ← POST = send something;  path /book
```

(The two request lines are EXAMPLES.)

Say you keep **3 of your 10 servers only for booking**, and the other **7 for search** (EXAMPLE). An L7 load balancer can send the `/book` requests to the 3 booking servers and the `/search` requests to the other 7.

On AWS the L7 one is the **Application Load Balancer (ALB)**. You write a **rule**: if the path starts with `/book`, the booking servers; everything else, the search servers. AWS's path patterns look like `/img/*` ([AWS, Condition types for listener rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-condition-types.html)); ours, in the same format:

```text
IF   path-pattern  /book*   →  forward to  booking-servers     (names: EXAMPLE)
ELSE                        →  forward to  search-servers
```

![L7 reads the path](diagrams/08-l7-reads-the-path.svg)

> **Beyond the video: the path is not the only thing an L7 can read.** An ALB rule can also match the **host name** (`api.yourapp.in` vs `www.yourapp.in`), any **HTTP header**, the **method** (GET, POST), the **query string** and the **source IP**: the condition types on the same AWS page. One ALB can serve several apps this way, each host or path going to its own group of servers (a **target group**).

## 7. The lock: where the certificate lives

Rahul's request travels **locked**, so that nobody on the way can read it: this is **encryption** ([Ep 8](../ep08-https/README.md)).

1. Before sending the request, Rahul's phone opens a **connection** with the load balancer: an open line between 2 machines, like a phone call, that stays on until the talk is over.
2. The phone builds this locked connection **only with someone who proves they really are your app.**
3. For that, your app has a **certificate**: its ID card, like an Aadhaar card.
4. And with it a **private key**: a secret that only you have, which proves the ID card is yours.

Think of an Aadhaar photocopy: anyone can hold one. But the bank's OTP comes only to **your** phone. The certificate is the photocopy; the private key is the phone. (TLS 1.3 in its own words: the handshake gives "explicit proof that an endpoint possesses the private key corresponding to its certificate", [RFC 8446 §4.4.3](https://www.rfc-editor.org/rfc/rfc8446).)

**An L7 has to read inside**, so you give the load balancer your app's certificate and its private key. Now the phone builds its locked connection **with the load balancer itself**, and the load balancer can read the request. AWS: "The load balancer uses certificates to terminate connections and decrypt requests from clients" ([AWS ALB](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html)).

**An L4 never needs to read inside**, so it usually does not touch the lock: the parcel goes on as it came, and the server behind it holds the certificate and key. ("Usually": an AWS NLB can also be given a certificate on a TLS listener.)

![The lock: the certificate at the L7, the parcel passed through by the L4](diagrams/09-the-lock.svg)

**So, the lock:** L7 must read inside, so the certificate and its private key live on the load balancer; L4 needs neither.

## 8. L4 vs L7 side by side

Opening and reading every request takes work, so **L7 is a little slower than L4**. (No vendor publishes one ratio, so there is no single number to quote.)

| | L4 (layer 4) | L7 (layer 7) |
|---|---|---|
| Reads | the label: IP address + port | the whole request: path, host, headers, cookies |
| Picture | courier-hub sorter | office receptionist |
| Speed | very fast (NLB: "millions of requests per second") | a little slower |
| Can send `/book` and `/search` to different servers? | **no**: it never sees the path | **yes** |
| Certificate and private key | usually not needed (passes the lock through) | needed: it opens the lock |
| On AWS | Network Load Balancer (NLB) | Application Load Balancer (ALB) |
| Free software | HAProxy `mode tcp` | Nginx, HAProxy `mode http` |

**Big companies use both.** Meta (Facebook, Instagram) keeps an **L4 in front**, which spreads requests fast across **many L7 load balancers** behind it. Its L4 balancer, **Katran**, is open source; its README calls it a "high-performance layer 4 load balancing forwarding plane" that "enables to easily scale out Layer7 load balancers" ([github.com/facebookincubator/katran](https://github.com/facebookincubator/katran); Meta Engineering, 22 May 2018).

![L4 in front of many L7s](diagrams/10-l4-in-front-of-l7.svg)

**Recap.** L4 sees only the address and port: fast, but blind to what is inside. L7 reads the whole request: a little slower, but smart.

## 9. Round robin and weighted round robin

Now the first question: **how is a server picked for each request?** The rule the load balancer uses is called its **algorithm**.

### Round robin

Back to DMart. The staff member's simplest way: the line's first customer to counter 1, the second to counter 2, and after the tenth, back to counter 1. **In turn, and after the end, from the top**: this is **round robin**.

Say at Tatkal time your app gets **5,000 requests a second** (EXAMPLE): with round robin, **each of the 10 servers gets 500 a second**.

It is the **default** in both AWS's ALB and Nginx: change nothing, and you get round robin. AWS: "The default routing algorithm is round robin" ([AWS, How ELB works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html)); nginx: "When the load balancing method is not specifically configured, it defaults to round-robin" ([nginx, Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html)).

![Round robin: 5,000 ÷ 10 = 500 each](diagrams/11-round-robin.svg)

Round robin is best when **all servers are alike** and **every request is about the same work**. AWS: it is "commonly used when the requests being received are similar in complexity, the registered targets are similar in processing capability" ([AWS, ALB target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)). That is not always true. Two cases.

### Case 1: the servers are not alike

At DMart, one counter is big: **2 billing machines and 2 cashiers**. But the staff member sends it the same number of customers as every other counter, so one cashier sits idle.

In a server, the real work is done by the **CPU** (Central Processing Unit, the computer's brain). A machine rented on AWS gets **a few parts of one big CPU**; each part is a **vCPU**, a virtual CPU (AWS: "Each thread is represented as a virtual CPU (vCPU) on the instance", [AWS, CPU options](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-optimize-cpu.html)). Think of each vCPU as **one worker** who does one job at a time: one DMart cashier.

Every machine size on AWS has a name ([Ep 12](../ep12-scaling/README.md)). Your 10 servers are **`m7i.large`: 2 vCPUs each**. Now you add one bigger machine, **`m7i.xlarge`: 4 vCPUs**, double ([AWS, general-purpose instances](https://docs.aws.amazon.com/ec2/latest/instancetypes/gp.html)). Round robin gives it the same number of requests as the small ones: the small ones fill up, and the big one sits **half idle**.

**The fix: give every server a weight**, its share by size. With 2 servers, the small one at weight 1 and the big one at weight 2: of every **3 requests, 1 goes to the small one and 2 to the big one**. This is **weighted round robin**.

In Nginx's setting file there is a **list of servers**, one line per server with its inside address and port. On the big server's line you just add `weight=2` (the default weight is 1: "sets the weight of the server, by default, 1", [nginx upstream module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)):

```nginx
upstream tatkal_app {                 # the list of servers (name: EXAMPLE)
    server 10.0.1.1:8080;             # :8080 = your app's port inside the server
    server 10.0.1.2:8080;
    # … one line per server …
    server 10.0.1.10:8080;
    server 10.0.1.11:8080 weight=2;   # the new m7i.xlarge: twice the share
}
```

![Weighted round robin](diagrams/12-weighted-round-robin.svg)

**So far:** round robin gives everyone a turn; weighted round robin gives a bigger server a bigger share, by its size.

## 10. Least connections

### Case 2: the requests are not alike

A **train search** takes a few **milliseconds** (less than the blink of an eye; 1 second = 1,000 milliseconds). A **booking with payment** takes a few **seconds**.

Say there are only 2 servers, Server 1 and Server 2, and requests arrive in turn like this: booking, search, booking, search (EXAMPLE).

1. Round robin gives **Server 1 three bookings**, 3 seconds each, and **Server 2 three searches**, 50 milliseconds each.
2. Server 2 is free within a second (3 × 50 = 150 ms); Server 1 is still busy with its 3 bookings.
3. **The next request still goes to Server 1, because it is Server 1's turn.**

![Round robin keeps feeding the busy server](diagrams/13-unequal-work.svg)

The DMart staff member would never make this mistake: he sends the next customer to the counter **with the fewest people**.

**How busy a server is shows in its connections.** Here, a connection is the line between the load balancer and a server, open until that request's work is done. **Least connections** sends each new request to the server with the **fewest connections open right now**. Nginx: the "next request is assigned to the server with the least number of active connections"; one line, `least_conn;`, in the server list.

Say right now Server 1 has **12** connections, Server 2 has **3**, Server 3 has **7** (EXAMPLE): the new request goes to **Server 2**.

AWS's ALB has the same idea under the name **least outstanding requests** ("outstanding" = sent, answer not back yet): it "routes requests to the targets with the lowest number of in progress requests", and is "commonly used when the requests being received vary in complexity, the registered targets vary in processing capability" ([AWS, ALB target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)).

**The rule is simple:** request times vary → **least connections**; requests all alike → **round robin**.

![Least connections](diagrams/14-least-connections.svg)

**Recap.** Round robin: in turn. Weighted: a bigger share for a bigger server. Least connections: the least busy server.

> **Beyond the video: two more choices you will meet.** (1) **Random of two.** Nginx has `random two least_conn;`: "The optional `two` parameter instructs nginx to randomly select two servers and then choose a server using the specified method. The default method is `least_conn`" ([nginx upstream module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)). Picking the better of two random servers is useful when several load balancers share the same servers and none of them sees every connection. (2) **Weighted random** is the ALB's third algorithm: it "routes requests evenly across healthy targets in the target group, in a random order" and can automatically send less traffic to a server that returns many errors (Automatic Target Weights). Also note that nginx's least connections takes weights into account, and on a tie the tied servers "are tried in turn using a weighted round-robin balancing method".

## 11. Same user, same server: IP hash

**A different need.** In some apps, a server keeps the user's data **in its own memory** (the place inside it where the data of the work in hand lives): for example a note, "this phone is Rahul's, he has logged in" (EXAMPLE).

Then **every request of Rahul's must go to that same server**. Otherwise the other server has no such note, and in the middle of Tatkal Rahul has to log in again ([Ep 12](../ep12-scaling/README.md) told this "login problem").

**At DMart:** say the staff member asks your mobile number and looks at its **last digit**: if it is 7, it is counter 7 every time; if it is 0, counter 10.

A load balancer cannot ask for a mobile number. But just as a courier label carries the **sender's** address, every request's label carries **Rahul's IP address**.

1. The load balancer puts the IP address into a formula that makes a number: the same IP always gives the same number. This formula is a **hash**.
2. A real hash is a very long number; to understand it, take a small one. Say Rahul's IP hashes to **47** (EXAMPLE).
3. Divide 47 by the number of servers, 10: 4 times 10 is 40, and **7 is left**. What is left is the **remainder**.
4. Dividing by 10 always leaves a remainder from 0 to 9, so for this example number the servers 0 to 9: remainder 7 → **Server 7**.
5. Rahul goes to Server 7 today, tomorrow, every time. This is **IP hash**. In Nginx it is one line: `ip_hash;` (nginx: "the client's IP address is used as a hashing key").

![IP hash](diagrams/15-ip-hash.svg)

Sending the same user to the same server every time is called **sticky sessions**: the user sticks to that server.

- **IP hash** is one way.
- A **cookie** is another: a small note the load balancer gives Rahul's phone, which the phone sends back with every request. AWS's ALB does this with its own cookie, `AWSALB`: it "encodes information about the selected target, encrypts the cookie, and includes the cookie in the response to the client" ([AWS, ALB target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html)).

### Three problems with IP hash

**Problem 1: the server count changes.** Before Tatkal you add an **11th server**. Now divide 47 by 11: 4 times 11 is 44, remainder **3**. Rahul now goes to **Server 3**, which does not have his note.

And not just Rahul. Say there are **110 users**, with hashes 0 to 109 (EXAMPLE). Going from 10 to 11 servers, **only 10 of them keep their server**: the other **100 move**, about **91 %**. Go from 10 to 9 servers, and still only **9 of every 90** keep their server: **90 % move**. HAProxy's manual says it of the same method: "If the hash result changes due to the number of running servers changing, many clients will be directed to a different server."

![Most users move when the count changes](diagrams/16-most-users-move.svg)

**The fix is consistent hashing**, which **never divides the hash by the server count**. Picture a round clock: every server and every user is a point on it, by its hash. Each user walks **clockwise** and goes to the first server it meets. When an **11th server** arrives, it takes one spot on the clock, and only the users **just behind it** move to it: about **1 in 11, about 9 %**. Everyone else keeps their server.

![Consistent hashing on a clock](diagrams/17-consistent-hashing.svg)

**Problem 2: one IP for a whole college.** Say a college WiFi has **2,000 students** (EXAMPLE). On the internet the college has just **one address**, so the WiFi router sends everyone's requests from that one IP address (a shared public address: "using the single registered IP address", [RFC 3022](https://www.rfc-editor.org/rfc/rfc3022); [Ep 2](../ep02-subnet-mask-nat/README.md)). Everyone's hash is the same, so is their server: **2,000 students on one server**, while the other 9 relax.

**Problem 3: the IP changes.** Rahul moves from WiFi to mobile data: his IP address changes ("an endpoint migrating to a new network", [RFC 9000 §9](https://www.rfc-editor.org/rfc/rfc9000)), and so does his server.

**That is why most apps keep data like logins not in the servers but in a shared database** (software that saves data, which every server can read). AWS's reliability guidance: "Offload session data to a database, cache, or external files" ([AWS Well-Architected, REL05-BP06](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_mitigate_interaction_failure_stateless.html)). Then **any server will do**, and round robin or least connections is enough.

![Three problems with IP hash, and the fix](diagrams/18-three-problems-and-the-fix.svg)

**Recap.** IP hash gives the same user the same server, but when the server count changes, most users' server changes too. So keep logins in a shared database, and then any algorithm works.

> **Beyond the video: what nginx really hashes, and two settings that help.** (1) nginx's `ip_hash` does not use the whole IPv4 address: "The first three octets of the client IPv4 address, or the entire IPv6 address, are used as a hashing key." So every address that differs only in its last number (a whole block of 256) lands on the same server. (2) To take a server out for a while without reshuffling everyone, nginx says: "it should be marked with the `down` parameter in order to preserve the current hashing of client IP addresses". (3) nginx's general `hash` method has the consistent version built in: "If the `consistent` parameter is specified, the ketama consistent hashing method will be used instead. The method ensures that only a few keys will be remapped to different servers when a server is added to or removed from the group" (all from the [nginx upstream module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html)). On a real ring each server sits at **many** points, so the users spread evenly; in the simulation in section 13 each server has 200 points.

### The whole episode in one breath

The load balancer sits in front of all the servers, and the app knows only its address. L4 reads only the label (IP and port); L7 reads the whole request. And the ways to pick a server are round robin, weighted round robin, least connections, and a hash for the same user.

## 12. Interview questions

Each question says where it comes from:

- **Reported**: a candidate wrote publicly that they were asked it. It does not mean the company still asks it.
- **Tagged**: an interview-prep site lists it under a company. It is not a candidate's own post.
- **Our question**: written by us to test the idea.

The first two are the video's interview round. Try each one before you read the answer.

### From the video

**1. Round robin, least connections and IP hash: when would you use each?**

*Reported · Media.net (online ads) · SRE (Site Reliability Engineer) · Bangalore · round 3, Technical Interview 1 · LeetCode Discuss, posted 2 Aug 2026.* The candidate listed "Different load balancing algorithms (Round Robin, Least Connections, IP Hash, etc.)" among the round's topics, and wrote that the interviewer wanted the reasoning behind the design choices. "When would you use each?" is our follow-up. [The post](https://leetcode.com/discuss/post/8436269/medianet-sre-interview-experience-bangal-sap1/)

**Answer:**

| Algorithm | What it does | Use it when | Watch out for |
|---|---|---|---|
| **Round robin** | each server in turn | servers are alike and requests take about the same work | a slow request still gets its turn on a busy server; give **weights** if the servers differ |
| **Least connections** (ALB: least outstanding requests) | the server with the fewest open connections | request times vary a lot (a 50 ms search vs a 3 s payment) | needs the load balancer to count open connections |
| **IP hash** | hash of the user's IP → always the same server | a server keeps the user's data in its own memory (sticky sessions) | change the server count and most users move (about 91 % going from 10 to 11); a whole college on one IP lands on one server; the IP changes on mobile data |

A strong answer ends with: **keep the session in a shared store**, so the servers keep nothing about the user, and then round robin or least connections is enough; if you must stick users to servers, use **consistent hashing**, which moves only about 1 in N users when a server is added.

**2. Your train-booking app has separate servers for booking and for search. Would you use an L4 or an L7 load balancer, and why?**

*Tagged · Oracle · Software Engineer · Onsite · PracHub, dated 14 Aug 2026 (updated 2 Sep 2026).* PracHub lists the question "Design a Software Load Balancer" under Oracle's Software Engineer onsite round; its text begins "Design an L4 or L7 software load balancer and discuss load-balancing policies and backend health checks." The booking-and-search version is our follow-up. [The question](https://prachub.com/interview-questions/design-a-software-load-balancer)

**Answer: L7**, for example AWS's **ALB**.

1. `/book` requests must go to the booking servers and `/search` requests to the search servers, so the load balancer must read the **path**, and the path is written **inside** the request.
2. An **L4 never opens the parcel**: it reads only the label (IP address and port), so it never sees the path.
3. For L7 you must give the load balancer your app's **certificate and private key**, so that the phone's locked connection is made with it and it can read the request.
4. And if requests are very many: like Meta, a **fast L4 in front, and many L7s behind it**.

A strong answer also says what L4 is still good for: very high volume, traffic that is not HTTP, or when the load balancer must not hold the certificate. (The "policies" part of PracHub's text is section 9-11; the health-check part is the next episode's topic.)

### More practice

**3. You have 4 servers: two `m7i.large` (2 vCPUs) and two `m7i.2xlarge` (8 vCPUs). What weights would you give, and how many of 5,000 requests a second does each get?** *Our question.* Weights by size: 1, 1, 4, 4 (total 10). So of every 10 requests, 1 + 1 to the small ones and 4 + 4 to the big ones: **500, 500, 2,000 and 2,000** a second.

**4. Least connections, and Server A has 8 open connections, B has 5 and C has 5. Where does the next request go?** *Our question.* B and C tie at 5. nginx: "If there are several such servers, they are tried in turn using a weighted round-robin balancing method", so the tie goes to B or C in turn, never to A.

**5. With IP hash on 8 servers (numbered 0-7), a user's hash is 61. Which server? And after a 9th server is added?** *Our question.* 61 ÷ 8 = 7, remainder **5** → Server 5. 61 ÷ 9 = 6, remainder **7** → Server 7: the user moved.

**6. With "hash ÷ server count", what share of users keep their server when 4 servers become 5? And with consistent hashing?** *Our question.* A user keeps their server only if the remainder is the same for 4 and for 5. Among hashes 0-19 that is only 0, 1, 2 and 3: **4 in 20 = 20 % stay, 80 % move**. With consistent hashing the new server takes about **1 in 5 = 20 %** of the users, and everyone else stays.

**7. Behind your load balancer, your server's logs show the same IP address for every user. Why, and how do you get the user's real IP?** *Our question.* The server's connection comes from the load balancer, so it sees the load balancer's address. An L7 load balancer passes the user's address in the **`X-Forwarded-For`** header (the AWS ALB adds it by default); trust it only when your own load balancer added it.

**8. When would you choose an L4 load balancer over an L7?** *Our question.* When you need raw speed and very high volume (AWS NLB: millions of requests per second), when the traffic is not HTTP (a game on UDP, a database connection over TCP), or when the encrypted traffic must pass through untouched so that only your servers hold the private key. Give up: routing by path, host or cookie.

## 13. Try it yourself

1. **See the label of a real request.** `curl` shows the IP address and port it connects to:

```bash
curl -sv -o /dev/null https://github.com/ 2>&1 | grep -E '^\*.*(Trying|Established)'
```

   On 11 Dec 2026 it printed `Trying 20.207.73.82:443...` and `Established connection to github.com (20.207.73.82 port 443) from …`: the destination IP and **port 443** (your own address and port appear after "from"; the IP you get may differ).

2. **See what an L7 load balancer reads.** The same command shows the request's own lines, starting with `>`:

```bash
curl -sv -o /dev/null https://github.com/ 2>&1 | grep '^> '
```

   It printed `> GET / HTTP/2`, `> Host: github.com` and a few more headers: the method, the **path** (`/`) and the host, all inside the lock, which only an L7 that holds the certificate can read.

3. **The algorithms, simulated** (Python, standard library only; numbers are EXAMPLES):

```python
from itertools import cycle

# 1. Round robin: 5,000 requests in one second over 10 servers
servers = [f"Server {i}" for i in range(1, 11)]
turn = cycle(servers)
got = {s: 0 for s in servers}
for _ in range(5000):
    got[next(turn)] += 1
print("round robin:", sorted(set(got.values())), "requests each")

# 2. Weighted round robin: weight 1 for m7i.large, 2 for m7i.xlarge
weights = {"m7i.large": 1, "m7i.xlarge": 2}
turn = cycle([name for name, w in weights.items() for _ in range(w)])
got = {name: 0 for name in weights}
for _ in range(3000):
    got[next(turn)] += 1
print("weighted:", got)

# 3. Least connections: pick the server with the fewest open connections
open_now = {"Server 1": 12, "Server 2": 3, "Server 3": 7}
print("least connections picks:", min(open_now, key=open_now.get))

# 4. Unequal work on 2 servers: a booking (3,000 ms) and a search (50 ms)
#    arrive in turn, one request every 100 ms
def busiest(pick, requests=600):
    ends = {1: [], 2: []}                     # when each open request ends (ms)
    worst = {1: 0, 2: 0}
    for k in range(requests):
        now = k * 100
        for s in ends:                        # finished requests close their connection
            ends[s] = [e for e in ends[s] if e > now]
        s = pick(k, ends)
        ends[s].append(now + (3000 if k % 2 == 0 else 50))
        worst[s] = max(worst[s], len(ends[s]))
    return worst

round_robin = lambda k, ends: 1 + k % 2
least_conn = lambda k, ends: min(ends, key=lambda s: len(ends[s]))
print("most open at once, round robin:     ", busiest(round_robin))
print("most open at once, least connections:", busiest(least_conn))
```

   It prints `[500] requests each`, `{'m7i.large': 1000, 'm7i.xlarge': 2000}`, `Server 2`, then `{1: 15, 2: 1}` for round robin (every booking piles up on Server 1) and `{1: 8, 2: 8}` for least connections.

4. **IP hash vs consistent hashing** (Python, standard library only):

```python
import bisect, hashlib, random

def h(text):                                   # a real hash: same text, same (long) number
    return int(hashlib.md5(text.encode()).hexdigest(), 16)

# 1. IP hash with "hash ÷ servers, keep the remainder" (the video's hash 47)
print("47 % 10 =", 47 % 10, "  47 % 11 =", 47 % 11)
stay = sum(x % 10 == x % 11 for x in range(110))
print(f"10 -> 11 servers: {stay} of 110 stay, {110 - stay} move ({(110 - stay) / 110:.0%})")
stay = sum(x % 10 == x % 9 for x in range(90))
print(f"10 -> 9 servers:  {stay} of 90 stay, {90 - stay} move ({(90 - stay) / 90:.0%})")

# 2. The same with 1 lakh random IP addresses and a real hash
rng = random.Random(13)
ips = [".".join(str(rng.randrange(1, 255)) for _ in range(4)) for _ in range(100_000)]
moved = sum(h(ip) % 10 != h(ip) % 11 for ip in ips)
print(f"{len(ips):,} IPs, ÷ 10 -> ÷ 11: {moved / len(ips):.1%} move")

# 3. Consistent hashing: servers and users are points on a ring (the clock)
def ring(n, points=200):                       # 200 points per server: an even spread
    return sorted((h(f"server-{s}-{p}"), s) for s in range(1, n + 1) for p in range(points))

def owner(r, key):                             # walk clockwise to the first server point
    i = bisect.bisect(r, (h(key),))
    return r[i % len(r)][1]

r10, r11 = ring(10), ring(11)
moved = sum(owner(r10, ip) != owner(r11, ip) for ip in ips)
print(f"consistent hashing, 10 -> 11 servers: {moved / len(ips):.1%} move",
      f"(ideal 1/11 = {1 / 11:.1%})")

# 4. A college: 2,000 students, one public IP address (EXAMPLE)
students = ["203.0.113.50"] * 2000
print("servers used by 2,000 students:", len({h(ip) % 10 for ip in students}))
```

   It prints `47 % 10 = 7   47 % 11 = 3`, then `10 of 110 stay, 100 move (91%)` and `9 of 90 stay, 81 move (90%)`, then `91.1% move` for 1 lakh random IPs, `9.1% move` with consistent hashing, and `servers used by 2,000 students: 1`. Change the server counts and watch the numbers.

## 14. One-page revision

- **31 Dec 2024**: IRCTC's site and app failed for thousands at Tatkal time (third outage that December; cause not given). Question: your app runs on 10 servers, one crashes at 10:00:05; where does Rahul's request go?
- **Load** = the work coming in. **Load balancer** = software in front of all servers that spreads that load. 3 questions: how it picks a server (this episode), how it knows one is dead, what if it dies (Ep 14).
- **Without an LB**: the phone must pick from 10 addresses and learns a server is dead only when its request fails. **DMart**: one line, a staff member sends each customer to an open counter.
- **The walk**: phone → LB (the only address the app knows) → Server 4 (inside address, 10.0.1.4) → LB → phone. From outside only the LB is visible. **3 jobs**: one address, spread requests, skip dead servers. Add or remove servers: the address stays.
- **Parcel**: label outside (IP address + **port**; websites and apps use **443**), message inside. **Layers** 1-7 from the bottom: IP on **3**, port on **4**, HTTP message on **7**.
- **L4** = courier-hub sorter: reads only IP + port, never opens the parcel; very fast. AWS **NLB**: "millions of requests per second". Picks per connection (flow hash).
- **L7** = receptionist: opens and reads the HTTP request, e.g. the **path** (`/book`, `/search`); can send bookings to 3 booking servers, searches to 7 search servers. AWS **ALB** rule: path `/book*` → booking servers, else search servers. Can also read host, headers, method.
- **The lock**: encryption; the phone opens a locked connection only with whoever proves it is your app: **certificate** (ID card, Aadhaar photocopy) + **private key** (the OTP phone). L7 holds both and ends the lock; L4 usually passes the locked parcel through.
- **L7 a little slower than L4**. Big sites: **L4 in front of many L7s** (Meta's **Katran**).
- **Algorithm** = the rule for picking a server. **Round robin**: in turn, then from the top; 5,000/s ÷ 10 = 500 each; default in ALB and Nginx; for alike servers and alike requests.
- **Weighted round robin**: share by size; CPU = Central Processing Unit; **vCPU** = virtual CPU, one worker; m7i.large 2 vCPUs, m7i.xlarge 4; weights 1 and 2 → 1 and 2 of every 3. Nginx: `weight=2` (default 1) in the `upstream` list.
- **Least connections**: unequal requests (search ≈ 50 ms, booking ≈ 3 s) make round robin feed the busy server; send to the fewest open connections (12 / 3 / 7 → Server 2). Nginx `least_conn;`; ALB **least outstanding requests**. Rule: times vary → least connections; all alike → round robin.
- **IP hash**: hash(IP) ÷ server count → **remainder** → server; 47 ÷ 10 → 7 → Server 7. Nginx `ip_hash;`. **Sticky sessions** = same user → same server (IP hash, or a cookie: ALB's `AWSALB`).
- **IP hash's 3 problems**: (1) 11th server: 47 ÷ 11 → 3, and of 110 users only 10 stay (≈ 91 % move); 10 → 9: 90 % move. Fix: **consistent hashing** (a clock; walk clockwise; a new server takes ≈ 1 in 11 ≈ 9 %). (2) a college of 2,000 on one IP → one server. (3) WiFi → mobile data changes the IP and the server.
- **Fix for all**: logins in a **shared database**; any server works; round robin or least connections is enough.
- **Beyond**: the LB's DNS name and nodes (TTL 60 s); `X-Forwarded-For` carries the user's IP; ALB's weighted random; nginx `random two least_conn`; nginx ip_hash keys on the first 3 numbers of an IPv4 address; `down` keeps the hashing; `hash … consistent` (ketama).
- **Interview**: when to use each algorithm (table above) · booking + search servers → **L7**, because the path is inside the request; give it the certificate and key; L4 in front at very large scale.
- Next: Ep 14, health checks and a backup load balancer. How does the load balancer find out that the server which crashed at 10:00:05 is dead, what happens to Rahul's request until then, and what if the load balancer itself crashes?

## Sources

- The moment: Business Today, [report on the IRCTC outage](https://www.businesstoday.in/india/story/irctc-website-down-site-and-app-experience-major-outage-ahead-of-new-year-third-in-a-month-459099-2024-12-31) (31 Dec 2024) · Tatkal timings: IRCTC's statement as quoted by Business Today, [No new Tatkal rules from April 15](https://www.businesstoday.in/india/story/no-new-tatkal-rules-from-april-15-irctc-clears-air-on-social-media-misinformation-471844-2025-04-13) (13 Apr 2025)
- AWS Elastic Load Balancing: [How Elastic Load Balancing works](https://docs.aws.amazon.com/elasticloadbalancing/latest/userguide/how-elastic-load-balancing-works.html) (round robin default, private IPs, DNS and nodes, NLB flow hash) · [What is an Application Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/introduction.html) (layer 7, certificates, adding and removing targets) · [What is a Network Load Balancer?](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/introduction.html) (layer 4, millions of requests per second, flow hash) · [Edit target group attributes](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/edit-target-group-attributes.html) (round robin, least outstanding requests, weighted random, sticky sessions and `AWSALB`) · [Condition types for listener rules](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/rule-condition-types.html) (path patterns) · [HTTP headers and Application Load Balancers](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/x-forwarded-headers.html) (`X-Forwarded-For`) · AWS Well-Architected, [REL05-BP06](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/rel_mitigate_interaction_failure_stateless.html)
- AWS machines: [EC2 instance types: general purpose](https://docs.aws.amazon.com/ec2/latest/instancetypes/gp.html) (m7i.large 2 vCPUs, m7i.xlarge 4 vCPUs, m7i.2xlarge 8 vCPUs) · [CPU options for Amazon EC2 instances](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-optimize-cpu.html) · AWS, [What is a data center?](https://aws.amazon.com/what-is/data-center/)
- Nginx and HAProxy: nginx, [Using nginx as HTTP load balancer](https://nginx.org/en/docs/http/load_balancing.html) · nginx, [Module ngx_http_upstream_module](https://nginx.org/en/docs/http/ngx_http_upstream_module.html) (`weight`, `least_conn`, `ip_hash`, `down`, `hash … consistent`, `random two`) · [haproxy.org](https://www.haproxy.org/) · HAProxy configuration manual 3.6 ([doc/configuration.txt](https://github.com/haproxy/haproxy/blob/master/doc/configuration.txt): `mode tcp`, `mode http`, `balance source`)
- L4 in front of L7: [Katran README](https://github.com/facebookincubator/katran) · Nikita Shirokov and Ranjeeth Dasineni, [Open-sourcing Katran, a scalable network load balancer](https://engineering.fb.com/2018/05/22/open-source/open-sourcing-katran-a-scalable-network-load-balancer/) (Meta Engineering, 22 May 2018)
- Standards: [RFC 791](https://www.rfc-editor.org/rfc/rfc791) (Internet Protocol) · [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293) (TCP, ports) · [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110) (HTTP; port 443) · [RFC 8446](https://www.rfc-editor.org/rfc/rfc8446) (TLS 1.3, §4.4.3) · [RFC 3022](https://www.rfc-editor.org/rfc/rfc3022) (one shared address) · [RFC 9000](https://www.rfc-editor.org/rfc/rfc9000) (§9, moving to a new network) · ISO/IEC 7498-1 (the OSI model)
- Interview questions: [Media.net SRE interview experience (Bangalore), LeetCode Discuss](https://leetcode.com/discuss/post/8436269/medianet-sre-interview-experience-bangal-sap1/) (2 Aug 2026) · [PracHub, Design a Software Load Balancer](https://prachub.com/interview-questions/design-a-software-load-balancer) (tagged Oracle · Software Engineer · Onsite; 14 Aug 2026, updated 2 Sep 2026)
- Your app, Rahul, the crash at 10:00:05, Server 4, every IP address, the 3 + 7 split, the ALB rule and name, 5,000 requests a second, the added `m7i.xlarge`, the request times, the 12 / 3 / 7 connections, hash 47, the 110 and 90 users, the 2,000 students and the numbers in "More practice" are made up to explain the ideas; the facts come from the pages above, checked against the script's fact-check table (7 Dec 2026). The AWS and nginx lines in the "Beyond the video" boxes were re-read on 11 Dec 2026. The `curl` lines and the Python examples of section 13 were run on 11 Dec 2026. The diagrams are drawn by `tools/diagrams_ep13.py`.
