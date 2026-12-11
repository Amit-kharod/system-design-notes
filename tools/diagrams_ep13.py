"""Draws the Ep 13 (Load Balancing: L4 vs L7 & Algorithms) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep13.py           (writes ep13-lb-algorithms/diagrams/*.svg)
Real: the 31 Dec 2024 IRCTC outage as Business Today reported it, the AWS ALB and NLB defaults and docs lines, the
Nginx and HAProxy settings, Meta's Katran, port 443 (RFC 9110), m7i.large 2 vCPUs and m7i.xlarge 4 vCPUs.
EXAMPLES: your app and its ten servers, Rahul, the crash 5 s after Tatkal opens, Server 4, every IP address
(203.0.113.x outside, 10.0.1.x inside), the 3 booking + 7 search split, 5,000 requests a second, the request times,
the 12 / 3 / 7 connections, hash 47, the 110 and 90 users, the 2,000 students and the ALB rule's names."""
import math, os
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = 'ep13-lb-algorithms'
OUT = os.path.join(ROOT, EP, 'diagrams')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.svg'):
        os.remove(os.path.join(OUT, f))


def mono_w(t, size=11.5):
    """Width of a mono chip that fits text t (JetBrains Mono advance = 0.6 em)."""
    return round(len(t) * size * 0.6 + 20)


def flow(d, x, y, items, h=32, gap=34, size=12):
    """A row of mono chips joined by arrows; items = [(text, fill, stroke, colour)]. Returns the x after the last chip."""
    for i, (t, fill, stroke, col) in enumerate(items):
        w = mono_w(t, size)
        d.chip(x, y, w, h, t, fill, stroke, col, size, True, 700)
        x += w
        if i < len(items) - 1:
            d.arrow(x + 4, y + h / 2, x + gap - 6, y + h / 2, MIST, w=1.6)
            x += gap
    return x


def people(d, x, y, n, dx=14, fill=MIST):
    for k in range(n):
        d.dot(x + k * dx, y, 4.5, fill)


W = (WHITE, LINE, INK)
B = (ICE2, BLUE, NAVY)
R = (RED2, RED, RED)
G = (BAND, LINE, MIST)

# 1. the moment and the question
d = D(960, 400, '31 Dec 2024, and the question of this episode',
      'The outage is real (Business Today). Your app, its ten servers, Rahul and the crash at 10:00:05 are EXAMPLES.')
d.box(30, 84, 400, 176, WHITE, LINE, 10)
d.text(48, 110, '31 Dec 2024 · IRCTC', 14, NAVY, 800)
for k, (t, col) in enumerate([('site and app: thousands could not log in or book', INK),
                              ('around Tatkal time (about 10 AM)', INK),
                              ('the third outage that December', INK),
                              ('cause not given: we do not guess it', RED)]):
    d.text(48, 140 + k * 26, ('· ' if col == INK else '') + t, 12.5, col, 600 if col == INK else 700)
d.box(460, 84, 470, 176, ICE2, BLUE, 10)
d.text(478, 110, 'Your app (EXAMPLE): 10 servers', 14, NAVY, 800)
for i in range(10):
    x, y = 478 + (i % 5) * 58, 128 + (i // 5) * 42
    dead = i == 6
    d.chip(x, y, 50, 32, '✗' if dead else f'S{i + 1}', RED2 if dead else WHITE, RED if dead else BLUE,
           RED if dead else NAVY, 12, True, 800)
d.text(478, 226, '10:00:05: Server 7 crashes', 12, RED, 700)
d.text(478, 246, '5 s after Tatkal opens', 11.5, MIST, 600)
d.card(790, 128, 124, 74, 'Rahul', ['Book Now', ('which server?', RED)], WHITE, BLUE, mono=False, tsize=13, lsize=11.5)
d.arrow(786, 165, 774, 165, RED, w=1.6)
d.text(30, 296, 'The load balancer decides where each request goes. Three questions about it:', 12.5, NAVY, 800)
for k, (t, c) in enumerate([('1 · how it picks a server · TODAY', R), ('2 · how it knows one is dead', G),
                            ('3 · what if it dies', G)]):
    d.chip(30 + k * 306, 312, 288, 34, t, *c, 12, True, 700)
d.text(30, 380, 'Questions 2 and 3, and what happens to Rahul\'s request, are the next episode.', 12, MIST, 600)
d.save(OUT, '01-one-server-down.svg')

# 2. without a load balancer
d = D(960, 400, 'Without a load balancer, the phone itself must pick one of 10 addresses',
      'Every address here is an EXAMPLE (203.0.113.x is a range kept for examples).')
d.box(30, 84, 260, 236, ICE2, BLUE, 10)
d.text(48, 110, 'Rahul\'s phone', 14, NAVY, 800)
d.text(48, 132, 'a list it must keep up to date:', 11.5, MIST, 600)
for k, t in enumerate(['203.0.113.11', '203.0.113.12', '…', '203.0.113.13', '…', '203.0.113.20']):
    d.text(48, 160 + k * 24, t, 12.5, RED if t.endswith('13') else INK, 700 if t.endswith('13') else 600, mono=True)
d.text(48, 306, 'which one? and which are alive?', 11.5, RED, 700)
for i in range(10):
    col, row = i // 5, i % 5
    x, y = 520 + col * 210, 84 + row * 46
    dead = i == 2
    d.chip(x, y, 190, 34, f'203.0.113.{11 + i}' + ('  dead' if dead else ''), RED2 if dead else WHITE,
           RED if dead else BLUE, RED if dead else NAVY, 12, True, 700)
d.arrow(294, 150, 514, 101, BLUE, w=1.4)
d.arrow(294, 170, 514, 147, BLUE, w=1.4)
d.arrow(294, 226, 514, 193, RED, dash=True, w=1.8)
d.text(320, 262, 'request to .13 fails ✗', 12, RED, 700)
d.text(320, 280, 'and the phone keeps trying it', 12, RED, 700)
d.text(30, 352, 'The phone learns that a server is dead only when its own request fails.', 12.5, INK, 600)
d.text(30, 374, 'IP address = Internet Protocol address: every machine\'s address on the internet, like a house address in numbers.', 12, MIST, 600)
d.save(OUT, '02-without-a-load-balancer.svg')

# 3. the DMart picture
d = D(960, 400, 'The picture: a Saturday evening at DMart, one long line and a staff member at its head',
      'One line for all 10 counters is an EXAMPLE picture.')
people(d, 44, 160, 16, 16)
d.text(44, 190, 'one long line', 12, MIST, 700)
d.card(310, 136, 140, 48, 'staff member', ['"counter 4"'], ICE2, BLUE, mono=False, tsize=13, lsize=11.5)
for i in range(10):
    x, y = 520 + (i % 5) * 84, 110 + (i // 5) * 62
    lit, closed = i == 3, i == 8
    d.chip(x, y, 74, 38, 'closed' if closed else f'C{i + 1}', RED2 if lit else (BAND if closed else WHITE),
           RED if lit else LINE if closed else BLUE, RED if lit else MIST if closed else NAVY, 12.5, True, 800)
d.path('M454 160 H809 V154', RED, w=1.8)
d.text(809, 236, 'nobody is sent to a closed counter', 11.5, MIST, 700, 'middle')
d.text(520, 96, 'counters C1 … C10', 11.5, MIST, 700)
d.text(30, 320, 'The customer keeps no list of counters. The staff member knows which are open and sends each next customer.', 12.5, INK, 600)
for k, t in enumerate(['staff member = load balancer', 'counters = servers', 'customers = requests',
                       'closed counter = dead server']):
    d.chip(30 + k * 228, 338, 216, 30, t, *B, 11.5, True, 700)
d.save(OUT, '03-dmart-line.svg')

# 4. Rahul's request, step by step
d = D(960, 440, 'Rahul\'s request, step by step: the app knows only the load balancer\'s address',
      'All addresses and Server 4 are EXAMPLES. Inside addresses (10.0.1.x) work only inside AWS.')
d.box(24, 76, 300, 300, WHITE, LINE, 10, dash=True)
d.text(40, 100, 'the internet', 12, MIST, 700)
d.box(344, 76, 592, 300, BAND, LINE, 10, dash=True)
d.text(360, 100, 'inside AWS, Mumbai', 12, MIST, 700)
d.card(60, 180, 180, 76, 'Rahul\'s phone', ['knows one address:', '203.0.113.10'], ICE2, ICE, mono=False, tsize=13,
       lsize=11.5)
d.card(390, 180, 190, 76, 'Load balancer', ['203.0.113.10', 'chooses a server'], WHITE, BLUE, mono=False, tsize=13,
       lsize=11.5)
for k, (t, lit) in enumerate([('Server 1 · 10.0.1.1', False), ('Server 2 · 10.0.1.2', False),
                              ('Server 4 · 10.0.1.4', True), ('…', False), ('Server 10 · 10.0.1.10', False)]):
    y = 114 + k * 46
    if t == '…':
        d.text(800, y + 21, '…', 14, MIST, 700, 'middle')
        continue
    d.chip(680, y, 240, 32, t, RED2 if lit else WHITE, RED if lit else LINE, RED if lit else NAVY, 12, True, 700)
d.arrow(244, 200, 386, 200, BLUE, '1 · "book this ticket"', lcol=BLUE)
d.arrow(584, 206, 676, 216, BLUE, w=1.8)
d.text(630, 190, '2', 12, BLUE, 800, 'middle')
d.arrow(676, 232, 584, 236, NAVY, w=1.8)
d.text(630, 262, '3', 12, NAVY, 800, 'middle')
d.arrow(386, 240, 244, 240, NAVY, '4 · "ticket booked"', lcol=NAVY, ldy=20)
d.text(30, 404, 'From outside, only the load balancer is visible; the phone never talks to Server 4 itself.', 12.5, INK, 600)
d.text(30, 426, 'AWS: the load balancer "sends the request to the target using its private IP address".', 12, MIST, 600)
d.save(OUT, '04-request-walk.svg')

# 5. three jobs, one address
d = D(960, 380, 'The load balancer\'s 3 jobs, and why the app\'s address never changes')
for k, (a, lines) in enumerate([('1 · One address', ['the app knows only this one', '203.0.113.10 (EXAMPLE)']),
                                ('2 · Spread the requests', ['every request goes to', 'one of the servers']),
                                ('3 · Skip dead servers', ['like the closed counter:', 'nobody is sent there'])]):
    d.card(30 + k * 306, 76, 288, 88, a, lines, ICE2 if k == 0 else WHITE, BLUE, mono=False, tsize=13.5, lsize=11.5)
d.text(30, 214, 'Before Tatkal you add 5 servers and remove 1 (EXAMPLE):', 12.5, NAVY, 800)
flow(d, 30, 228, [('10 servers', *W), ('+ 5', *B), ('− 1', *W), ('14 servers', *B)])
d.text(30, 296, 'and the app still sends everything to', 12.5, INK, 600)
d.chip(258, 278, 190, 30, '203.0.113.10 ✓', *R, 12.5, True, 800)
d.text(30, 344, 'AWS: you can add and remove targets "without disrupting the overall flow of requests to your application".', 12, MIST, 600)
d.save(OUT, '05-three-jobs.svg')

# 6. the parcel and the layers
d = D(960, 470, 'What can a load balancer see? A request travels like a courier parcel',
      'Addresses are EXAMPLES. The 7-layer model is the OSI model (Open Systems Interconnection).')
d.box(30, 88, 380, 250, WHITE, NAVY, 12, 2)
d.text(48, 114, 'the parcel (one request)', 12.5, NAVY, 800)
d.box(48, 128, 344, 76, ICE2, BLUE, 8)
d.text(64, 150, 'LABEL (outside)', 11.5, BLUE, 800)
d.text(64, 172, 'TO 203.0.113.10 · PORT 443', 12.5, NAVY, 700, mono=True)
d.text(64, 192, 'FROM 203.0.113.25 (Rahul)', 12, INK, 600, mono=True)
d.box(48, 220, 344, 96, RED2, RED, 8)
d.text(64, 242, 'THE MESSAGE (inside)', 11.5, RED, 800)
d.text(64, 266, 'POST /book', 12.5, RED, 700, mono=True)
d.text(64, 290, '"book this ticket"', 12, INK, 600)
layers = [(7, 'the message (HTTP)', R), (6, '', G), (5, '', G), (4, 'port (TCP)', B), (3, 'IP address', B),
          (2, '', G), (1, '', G)]
for k, (n, t, c) in enumerate(layers):
    y = 96 + k * 34
    d.chip(470, y, 200, 28, f'layer {n}' + (f' · {t}' if t else ''), *c, 11.5, True, 700)
d.line(680, 198, 690, 198, BLUE, 2)
d.line(690, 198, 690, 260, BLUE, 2)
d.line(680, 260, 690, 260, BLUE, 2)
d.text(702, 224, 'the label: up to layer 4', 12, BLUE, 800)
d.text(702, 242, 'an L4 load balancer reads this', 11.5, BLUE, 600)
d.line(680, 110, 690, 110, RED, 2)
d.text(702, 108, 'the innermost message: layer 7', 12, RED, 800)
d.text(702, 126, 'an L7 load balancer reads this too', 11.5, RED, 600)
d.text(470, 356, 'numbered from the bottom; only 4 and 7 matter here', 11.5, MIST, 700)
d.text(30, 396, 'Port = which app on that machine, like a flat number after a building\'s address.', 12.5, INK, 600)
d.text(30, 418, 'Websites and apps (HTTPS) use port 443 by default (RFC 9110). Each wrapper is a layer: letter, envelope, box.', 12, MIST, 600)
d.text(30, 440, 'IP = Internet Protocol (layer 3) · TCP = Transmission Control Protocol (layer 4) · HTTP = HyperText Transfer Protocol (layer 7).', 12, MIST, 600)
d.save(OUT, '06-parcel-and-layers.svg')

# 7. L4
d = D(960, 380, 'L4 (layer 4) load balancer: reads only the label, never opens the parcel',
      'Like a courier-hub sorter: reads the address and flat number, drops the box in the right van.')
d.box(30, 104, 220, 112, WHITE, NAVY, 10, 1.8)
d.box(44, 118, 192, 50, ICE2, BLUE, 6)
d.text(140, 140, 'TO 203.0.113.10', 11.5, NAVY, 700, 'middle', True)
d.text(140, 158, 'PORT 443', 11.5, NAVY, 700, 'middle', True)
d.chip(44, 178, 192, 28, 'inside: sealed', *G, 11.5, True, 700)
d.arrow(254, 160, 326, 160, BLUE, w=1.8)
d.card(330, 116, 220, 88, 'L4 load balancer', ['reads: IP + port', 'AWS: Network Load Balancer'], ICE2, BLUE,
       mono=False, tsize=13.5, lsize=11.5)
for k in range(3):
    y = 96 + k * 50
    d.chip(700, y, 190, 34, f'Server {k + 1}', *W, 12, True, 700)
    d.arrow(554, 160, 696, y + 17, BLUE, w=1.4)
d.text(30, 264, 'Fast: it does not read the request at all.', 12.5, NAVY, 800)
d.text(30, 290, 'AWS NLB (Network Load Balancer): "It can handle millions of requests per second."', 12.5, INK, 600)
d.text(30, 314, 'HAProxy, mode tcp: "no layer 7 examination will be performed".', 12, MIST, 600)
d.text(30, 338, 'But it cannot tell a booking from a search: that is inside the parcel.', 12, RED, 700)
d.save(OUT, '07-l4-reads-the-label.svg')

# 8. L7
d = D(960, 440, 'L7 (layer 7) load balancer: opens the parcel and reads the request',
      'Like an office receptionist: bills to accounts, job applications to HR. The 3 + 7 split and the names are EXAMPLES.')
d.chip(30, 120, 170, 34, 'POST /book', *R, 13, True, 800)
d.chip(30, 200, 170, 34, 'GET /search', *B, 13, True, 800)
d.arrow(204, 137, 286, 162, RED, w=1.6)
d.arrow(204, 217, 286, 192, BLUE, w=1.6)
d.card(290, 136, 200, 82, 'L7 load balancer', ['reads the path', 'AWS: ALB'], WHITE, NAVY, mono=False, tsize=13.5,
       lsize=11.5)
d.box(600, 84, 330, 70, RED2, RED, 10)
d.text(618, 108, '3 booking servers', 13, RED, 800)
for k in range(3):
    d.chip(618 + k * 62, 118, 54, 26, f'B{k + 1}', WHITE, RED, RED, 11, True, 700)
d.box(600, 176, 330, 100, ICE2, BLUE, 10)
d.text(618, 200, '7 search servers', 13, NAVY, 800)
for k in range(7):
    d.chip(618 + (k % 5) * 62, 210 + (k // 5) * 32, 54, 26, f'S{k + 1}', WHITE, BLUE, NAVY, 11, True, 700)
d.arrow(494, 160, 596, 122, RED, '/book', lcol=RED)
d.arrow(494, 196, 596, 224, BLUE, '/search', lcol=BLUE, ldy=22)
d.text(30, 316, 'The ALB rule (Application Load Balancer, AWS):', 12.5, NAVY, 800)
flow(d, 30, 328, [('IF path is /book*', *R), ('booking-servers', *W)], gap=34, size=12)
flow(d, 450, 328, [('ELSE', *B), ('search-servers', *W)], gap=34, size=12)
d.text(30, 400, 'HTTP = HyperText Transfer Protocol, the language of the web. Path = what the app wants: /search or /book.', 12, INK, 600)
d.text(30, 422, 'GET = ask for something · POST = send something. "*" in an ALB path pattern matches anything after it.', 12, MIST, 600)
d.save(OUT, '08-l7-reads-the-path.svg')

# 9. the lock
d = D(960, 420, 'The lock: an L7 holds your app\'s certificate and private key; an L4 passes the locked parcel on')
d.text(30, 92, 'L7 (for example AWS ALB)', 13, NAVY, 800)
flow(d, 30, 104, [('phone', *W)], size=12)
d.arrow(112, 120, 282, 120, RED, 'locked connection', lcol=RED, w=2.4)
d.card(286, 96, 220, 60, 'L7 load balancer', ['certificate + private key'], RED2, RED, tcol=NAVY, mono=False,
       tsize=13, lsize=11.5)
d.arrow(510, 126, 610, 126, BLUE, 'reads /book', lcol=BLUE)
d.chip(614, 110, 150, 32, 'booking server', *W, 12, True, 700)
d.text(30, 196, 'L4 (usually)', 13, NAVY, 800)
flow(d, 30, 208, [('phone', *W)], size=12)
d.arrow(112, 224, 282, 224, RED, 'locked connection', lcol=RED, w=2.4)
d.card(286, 200, 220, 60, 'L4 load balancer', ['reads only the label'], ICE2, BLUE, mono=False, tsize=13, lsize=11.5)
d.arrow(510, 230, 610, 230, RED, 'still locked', lcol=RED, w=2.4)
d.chip(614, 214, 150, 32, 'server', *W, 12, True, 700)
d.text(780, 226, 'the server holds the', 11, MIST, 700)
d.text(780, 242, 'certificate + key', 11, MIST, 700)
d.text(30, 306, 'Encryption = the request is locked on the way, so nobody in between can read it.', 12.5, INK, 600)
d.text(30, 328, 'Connection = an open line between 2 machines, like a phone call. The phone opens the locked one only with', 12, INK, 600)
d.text(30, 346, 'whoever proves it is your app.', 12, INK, 600)
d.text(30, 374, 'Certificate = the app\'s ID card (like an Aadhaar photocopy: anyone may hold one).', 12, MIST, 600)
d.text(30, 394, 'Private key = the secret that proves the card is yours (like the phone that gets the bank\'s OTP).', 12, MIST, 600)
d.save(OUT, '09-the-lock.svg')

# 10. L4 in front of L7
d = D(960, 420, 'Very big sites: one fast L4 tier in front of many L7 load balancers',
      'Meta (Facebook, Instagram) does this with Katran, its open-source L4 load balancer.')
d.chip(30, 186, 120, 34, 'requests', *G, 12, True, 700)
d.arrow(154, 203, 206, 203, MIST, w=1.8)
d.card(210, 160, 170, 86, 'L4 · Katran', ['fast: reads', 'only the label'], ICE2, BLUE, mono=False, tsize=13.5,
       lsize=11.5)
for k in range(4):
    y = 84 + k * 62
    d.chip(470, y, 150, 40, f'L7 #{k + 1}', WHITE, NAVY, NAVY, 12.5, True, 800)
    d.arrow(384, 203, 466, y + 20, BLUE, w=1.4)
    for j in range(3):
        d.chip(700 + j * 76, y + 5, 66, 30, 'server', *W, 10.5, True, 600)
    d.arrow(624, y + 20, 696, y + 20, MIST, w=1.2)
d.text(30, 362, 'Katran README: an L4 balancer "enables to easily scale out Layer7 load balancers".', 12.5, INK, 600)
d.text(30, 386, 'L4 spreads the flood fast; each L7 behind it reads requests and routes by path.', 12, MIST, 600)
d.save(OUT, '10-l4-in-front-of-l7.svg')

# 11. round robin
d = D(960, 400, 'Round robin: in turn, and after the last server, back to the first',
      'The default in AWS ALB and in Nginx. 5,000 requests a second is an EXAMPLE.')
for k in range(12):
    x = 40 + k * 74
    again = k >= 10
    d.chip(x, 86, 56, 30, f'#{k + 1}', RED2 if again else ICE2, RED if again else BLUE, RED if again else NAVY,
           11.5, True, 800)
for i in range(10):
    x = 40 + i * 90
    d.chip(x, 200, 76, 32, f'S{i + 1}', *W, 12, True, 800)
for k in range(12):
    s = k % 10
    again = k >= 10
    d.arrow(40 + k * 74 + 28, 118, 40 + s * 90 + 38, 196, RED if again else BLUE, w=1.8 if again else 1.1,
            dash=again)
d.text(40, 262, 'requests #11 and #12 start again at S1 and S2', 12, RED, 700)
d.text(30, 306, 'With 10 servers:', 12.5, NAVY, 800)
flow(d, 160, 288, [('5,000 requests a second', *W), ('÷ 10 servers', *W), ('= 500 each', *R)])
d.text(30, 356, 'Best when the servers are alike and every request is about the same work (AWS: requests "similar in', 12, MIST, 600)
d.text(30, 376, 'complexity", targets "similar in processing capability").', 12, MIST, 600)
d.save(OUT, '11-round-robin.svg')

# 12. weighted round robin
d = D(960, 460, 'Weighted round robin: a bigger server gets a bigger share',
      'm7i.large = 2 vCPUs, m7i.xlarge = 4 vCPUs (AWS). Adding the big one, the addresses and port 8080 are EXAMPLES.')
d.text(30, 96, 'Plain round robin', 12.5, RED, 800)
d.card(30, 108, 200, 70, 'm7i.large', ['2 vCPUs · full'], RED2, RED, tsize=13, lsize=11.5)
d.card(250, 108, 200, 70, 'm7i.xlarge', ['4 vCPUs · half idle'], WHITE, LINE, tsize=13, lsize=11.5)
d.text(30, 200, 'equal shares: the small one is full, the big one half idle', 11.5, RED, 700)
d.text(500, 96, 'Weighted: weight 1 and weight 2', 12.5, NAVY, 800)
d.card(500, 108, 200, 70, 'm7i.large', ['weight 1'], WHITE, BLUE, tsize=13, lsize=11.5)
d.card(730, 108, 200, 70, 'm7i.xlarge', ['weight 2'], ICE2, BLUE, tsize=13, lsize=11.5)
for k, (t, x) in enumerate([('#1', 600), ('#2', 800), ('#3', 860)]):
    d.chip(x - 22, 196, 44, 26, t, *B, 11, True, 800)
    d.arrow(x, 194, x, 182, BLUE, w=1.4)
d.text(500, 242, 'of every 3 requests: 1 to the small, 2 to the big', 11.5, NAVY, 700)
d.text(30, 270, 'Nginx setting file (one line per server):', 12.5, NAVY, 800)
d.box(30, 282, 560, 130, WHITE, LINE, 8)
for k, (t, col) in enumerate([('upstream tatkal_app {', NAVY), ('    server 10.0.1.1:8080;', INK),
                              ('    …', MIST), ('    server 10.0.1.10:8080;', INK),
                              ('    server 10.0.1.11:8080 weight=2;', RED), ('}', NAVY)]):
    d.text(46, 304 + k * 19, t, 12, col, 700 if col == RED else 600, mono=True)
d.text(616, 304, 'upstream = the list of servers', 11.5, INK, 600)
d.text(616, 326, ':8080 = the port your app listens on', 11.5, INK, 600)
d.text(616, 344, 'inside the server (EXAMPLE)', 11.5, INK, 600)
d.text(616, 384, 'weight=2 on the big one\'s line', 11.5, RED, 700)
d.text(616, 402, '(default weight: 1)', 11.5, MIST, 600)
d.text(30, 442, 'vCPU = virtual CPU: one part of a big real CPU, one worker (a cashier). CPU = Central Processing Unit.', 12, MIST, 600)
d.save(OUT, '12-weighted-round-robin.svg')

# 13. unequal work
d = D(960, 420, 'When requests take different times, round robin keeps feeding the busy server',
      'EXAMPLE: 2 servers; requests arrive booking, search, booking, search …; a search ≈ 50 ms, a booking with payment ≈ 3 s.')
d.text(30, 96, 'arrival order: 1 B · 2 S · 3 B · 4 S · 5 B · 6 S · 7 B', 12, NAVY, 700, mono=True)
for k, n in enumerate((1, 3, 5)):
    d.chip(30 + k * 70, 124, 60, 32, f'{n} B', *R, 12.5, True, 800)
for k, n in enumerate((2, 4, 6)):
    d.chip(30 + k * 70, 216, 60, 32, f'{n} S', *B, 12.5, True, 800)
d.chip(300, 124, 60, 32, '7 B', RED, RED, WHITE, 12.5, True, 800)
d.arrow(234, 140, 294, 140, MIST, w=1.4)
d.arrow(364, 140, 466, 140, RED, w=1.8)
d.arrow(234, 232, 466, 232, BLUE, w=1.6)
d.text(330, 178, 'request 7: Server 1\'s turn again', 11.5, RED, 700, 'middle')
d.card(470, 104, 460, 72, 'Server 1: 3 bookings, 3 s each', [('still busy, and request 7 joins them', RED)], RED2,
       RED, tcol=RED, mono=False, tsize=13, lsize=12)
d.card(470, 196, 460, 72, 'Server 2: 3 searches, 50 ms each', ['3 × 50 = 150 ms: free well within a second'], ICE2,
       BLUE, mono=False, tsize=13, lsize=12)
d.text(30, 296, 'B = booking (≈ 3 s) · S = search (≈ 50 ms) · ms = millisecond, 1 s = 1,000 ms', 11.5, MIST, 700)
d.text(30, 340, 'Round robin counts turns, not work. In the simulation in "Try it yourself" (one request every 100 ms),', 12, INK, 600)
d.text(30, 360, 'Server 1 ends up with 15 requests open at once and Server 2 with 1. Least connections gives 8 and 8.', 12, INK, 600)
d.text(30, 392, 'A DMart staff member would never do this: he sends you to the counter with the fewest people.', 12, MIST, 600)
d.save(OUT, '13-unequal-work.svg')

# 14. least connections
d = D(960, 420, 'Least connections: the next request goes to the server with the fewest open connections',
      'The 12 / 3 / 7 connections are an EXAMPLE. Here a connection = the line between the load balancer and a server.')
BASE = 260
for k, (name, n) in enumerate([('Server 1', 12), ('Server 2', 3), ('Server 3', 7)]):
    x = 60 + k * 170
    lit = n == 3
    for j in range(n):
        d.box(x, BASE - (j + 1) * 13, 110, 10, RED2 if lit else ICE2, RED if lit else BLUE, 2, 1)
    d.text(x + 55, BASE + 22, name, 12.5, RED if lit else NAVY, 800, 'middle')
    d.text(x + 55, BASE + 40, f'{n} open', 12, RED if lit else INK, 700, 'middle')
d.chip(250, 80, 160, 32, 'new request', *R, 12, True, 800)
d.arrow(330, 114, 285, 214, RED, w=1.8)
d.text(560, 106, 'Nginx: least_conn;', 12.5, NAVY, 800, mono=True)
d.text(560, 128, '"the server with the least number', 11.5, INK, 600)
d.text(560, 146, 'of active connections"', 11.5, INK, 600)
d.text(560, 184, 'AWS ALB: least outstanding requests', 12.5, NAVY, 800)
d.text(560, 206, 'outstanding = sent, answer not back yet', 11.5, INK, 600)
d.text(560, 224, '("lowest number of in progress requests")', 11.5, MIST, 600)
d.text(30, 336, 'The rule:', 12.5, NAVY, 800)
d.chip(110, 318, 330, 30, 'request times vary → least connections', *R, 12, True, 700)
d.chip(460, 318, 300, 30, 'all alike → round robin', *B, 12, True, 700)
d.text(30, 392, 'A connection stays open until the request\'s work is done, so open connections show how busy a server is.', 12, MIST, 600)
d.save(OUT, '14-least-connections.svg')

# 15. IP hash
d = D(960, 440, 'IP hash: the same IP address always lands on the same server',
      'Rahul\'s IP and hash 47 are EXAMPLES (a real hash is a very long number). For this example the servers are numbered 0-9.')
d.text(30, 96, 'Every request from Rahul:', 12.5, NAVY, 800)
flow(d, 30, 108, [('FROM 203.0.113.25', *W), ('hash formula', *W), ('47', *B), ('47 ÷ 10 = 4, remainder 7', *W)],
     gap=30)
for i in range(10):
    lit = i == 7
    d.chip(30 + i * 62, 170, 52, 32, str(i), RED2 if lit else WHITE, RED if lit else LINE, RED if lit else NAVY, 12,
           True, 800)
d.text(660, 191, '→ Server 7, today, tomorrow, every time', 12, RED, 700)
d.text(30, 236, 'hash = a formula: same input, same number · remainder = what is left after dividing', 11.5, MIST, 700)
d.text(30, 280, 'Then an 11th server is added before Tatkal:', 12.5, RED, 800)
flow(d, 30, 292, [('47', *B), ('47 ÷ 11 = 4, remainder 3', *W), ('Server 3', *R)], gap=30)
d.text(470, 313, 'but Rahul\'s login note is on Server 7 ✗', 12.5, RED, 700)
d.text(30, 364, 'Same user → same server is called sticky sessions. IP hash is one way; a cookie is another', 12, INK, 600)
d.text(30, 384, '(AWS ALB: its AWSALB cookie). Nginx: one line, ip_hash; in the server list.', 12, INK, 600)
d.text(30, 414, 'Needed only when a server keeps user data (like a login note) in its own memory.', 12, MIST, 600)
d.save(OUT, '15-ip-hash.svg')

# 16. most users move
d = D(960, 440, 'Divide by the server count, and most users move when the count changes',
      'EXAMPLE users whose hashes are 0-109 (left) and 0-89 (right). Blue = keeps its server, red = moves.')
for h in range(110):
    x, y = 46 + (h % 11) * 30, 100 + (h // 11) * 22
    d.dot(x, y, 7, BLUE if h % 10 == h % 11 else RED)
d.text(30, 344, '10 → 11 servers: 10 of 110 stay, 100 move ≈ 91 %', 13, RED, 800)
for h in range(90):
    x, y = 540 + (h % 9) * 30, 100 + (h // 9) * 22
    d.dot(x, y, 7, BLUE if h % 10 == h % 9 else RED)
d.text(524, 344, '10 → 9 servers: 9 of 90 stay, 81 move = 90 %', 13, RED, 800)
d.text(30, 384, 'Only the users whose remainder is the same for both counts keep their server (hashes 0-9 on the left).', 12, INK, 600)
d.text(30, 406, 'HAProxy\'s docs on the same method: "many clients will be directed to a different server".', 12, MIST, 600)
d.save(OUT, '16-most-users-move.svg')

# 17. consistent hashing
d = D(960, 470, 'Consistent hashing: no dividing; servers and users sit on a clock',
      'Each user walks clockwise to the first server. An 11th server takes only the arc just behind it. Positions are EXAMPLES.')
SA = [8, 40, 75, 110, 140, 178, 212, 250, 290, 325]          # server positions in degrees (clockwise from 12)
NEW = 100                                                    # the 11th server


def pt(cx, cy, r, deg):
    a = math.radians(deg - 90)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def clock(cx, cy, servers, new=None):
    d.raw(f'<circle cx="{cx}" cy="{cy}" r="130" fill="none" stroke="{LINE}" stroke-width="10"/>')
    if new is not None:
        prev = max(s for s in servers if s < new)
        x1, y1 = pt(cx, cy, 130, prev)
        x2, y2 = pt(cx, cy, 130, new)
        d.raw(f'<path d="M{x1:.1f} {y1:.1f} A130 130 0 0 1 {x2:.1f} {y2:.1f}" fill="none" stroke="{RED}" '
              f'stroke-width="10"/>')
    for u in range(3, 360, 6):
        x, y = pt(cx, cy, 104, u)
        moved = new is not None and max(s for s in servers if s < new) < u <= new
        d.dot(x, y, 3.6 if moved else 3, RED if moved else MIST)
    for s in servers:
        x, y = pt(cx, cy, 130, s)
        d.dot(x, y, 8, NAVY)
    if new is not None:
        x, y = pt(cx, cy, 130, new)
        d.dot(x, y, 10, RED)


clock(240, 250, SA)
d.text(240, 245, '10 servers', 13, NAVY, 800, 'middle')
d.text(240, 263, '(navy points)', 11, MIST, 600, 'middle')
clock(710, 250, SA, NEW)
d.text(710, 245, '+ 11th server', 13, RED, 800, 'middle')
d.text(710, 263, '(red point)', 11, MIST, 600, 'middle')
d.text(900, 150, 'only these', 11.5, RED, 700, 'middle')
d.text(900, 166, 'users move', 11.5, RED, 700, 'middle')
d.arrow(890, 174, 826, 236, RED, w=1.4)
d.text(30, 418, 'About 1 user in 11 moves (≈ 9 %), instead of about 91 %. Small grey dots = users; each walks clockwise.', 12.5, INK, 600)
d.text(30, 442, 'Nginx: hash … consistent ("only a few keys will be remapped"). In real use each server sits at many points.', 12, MIST, 600)
d.save(OUT, '17-consistent-hashing.svg')

# 18. the three problems and the fix
d = D(960, 440, 'IP hash: three problems, and the usual fix',
      'The 2,000 students and the network change are EXAMPLES.')
cards = [('1 · The count changes', ['10 → 11 servers:', 'about 91 % of users move', ('their login notes stay behind', RED)]),
         ('2 · One IP for a whole college', ['2,000 students, one address:', 'one hash, one server', ('nine servers idle', RED)]),
         ('3 · The IP changes', ['WiFi → mobile data:', 'a new address, a new hash', ('a new server', RED)])]
for k, (a, lines) in enumerate(cards):
    d.card(30 + k * 306, 80, 288, 112, a, lines, WHITE, RED if k else RED, tcol=NAVY, mono=False, tsize=13,
           lsize=11.5)
d.text(30, 236, 'The fix: keep the login out of the servers', 13, NAVY, 800)
d.card(30, 252, 200, 70, 'any server', ['keeps no login note'], WHITE, BLUE, mono=False, tsize=13, lsize=11.5)
d.arrow(234, 287, 330, 287, BLUE, 'reads', lcol=BLUE)
d.card(334, 252, 240, 70, 'shared database', ['"this phone = Rahul"', 'every server can read it'], ICE2, BLUE,
       mono=False, tsize=13, lsize=11.5)
d.arrow(578, 287, 616, 287, BLUE, w=1.6)
d.chip(620, 270, 310, 34, 'round robin or least connections is enough', *B, 11.5, True, 700)
d.text(30, 370, 'Database = software that saves data. With the login there, any server can answer any request.', 12, INK, 600)
d.text(30, 392, 'AWS Well-Architected (REL05-BP06): "Offload session data to a database, cache, or external files".', 12, MIST, 600)
d.text(30, 414, 'A college network shares one public address (RFC 3022, NAT); a phone on a new network gets a new one.', 12, MIST, 600)
d.save(OUT, '18-three-problems-and-the-fix.svg')

print('diagrams written to', OUT)
