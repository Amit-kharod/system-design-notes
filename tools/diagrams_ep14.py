"""Draws the Ep 14 (Health Checks & Backup Load Balancer) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep14.py           (writes ep14-lb-health-checks/diagrams/*.svg)
Real: Jeff Dean's numbers (LADIS 2009 slides), the Tatkal timings, the AWS ALB health-check defaults (30 s, 5 s, 5, 2,
200), fail open, the 300 s deregistration delay, HAProxy's defaults (check, inter 2s, fall 3, rise 2), free nginx's
max_fails=1 / fail_timeout=10s, keepalived / VRRP timing (advert every 1 s, 3 x 1 s + skew), Mumbai's three
Availability Zones and the two-zone minimum of an ALB.
EXAMPLES: your app, its 10 servers, Rahul, every IP address, the POST /book line, the shared database, 5,000 requests a
second, the /health route, Server 6's crash, the 10-second interval, the 9:30 AM restart of Server 9, its 40 bookings and
the ALB's name."""
import os
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = 'ep14-lb-health-checks'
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


def servers(d, x, y, n=10, step=58, w=50, h=34, dead=(), slow=(), labels=None, size=11):
    """A row of n server chips S1..Sn; dead ones red, slow ones dashed blue."""
    for i in range(n):
        name = labels[i] if labels else f'S{i + 1}'
        if i + 1 in dead:
            d.chip(x + i * step, y, w, h, name + ' ✗', RED2, RED, RED, size, True, 800)
        elif i + 1 in slow:
            d.chip(x + i * step, y, w, h, name, BAND, BLUE, NAVY, size, True, 700)
        else:
            d.chip(x + i * step, y, w, h, name, WHITE, BLUE, NAVY, size, True, 700)


W = (WHITE, LINE, INK)
B = (ICE2, BLUE, NAVY)
R = (RED2, RED, RED)

# 1. things will crash
d = D(960, 400, 'Machines fail every day: Jeff Dean\'s numbers for one Google cluster',
      'Jeff Dean (Google), "Designs, Lessons and Advice from Building Large Distributed Systems", LADIS 2009 slides.')
d.text(30, 96, 'a cluster = thousands of machines working together', 12.5, NAVY, 800)
dead_cells = {(1, 5), (3, 17), (5, 9), (6, 22)}
for r in range(8):
    for c in range(26):
        bad = (r, c) in dead_cells
        d.box(30 + c * 15, 108 + r * 15, 12, 12, RED if bad else ICE2, RED if bad else BLUE, 2, 0.8)
d.text(30, 250, 'red = a machine that failed today', 11.5, RED, 700)
d.text(470, 96, 'Slide "The Joys of Real Hardware"', 12.5, NAVY, 800)
d.chip(470, 108, 460, 34, 'Typical first year for a new cluster: ~1000 machine failures', ICE2, BLUE, NAVY, 11.5, True,
       700)
flow(d, 470, 160, [('≈ 1,000 a year', *W), ('÷ 365 days', *W), ('≈ 2.7 ≈ 3 a day', *R)], gap=30)
d.text(470, 222, 'our arithmetic: 1,000 ÷ 365 = 2.74', 11.5, MIST, 600)
d.chip(470, 240, 300, 32, '"Things will crash. Deal with it!"', RED2, RED, RED, 12, True, 800)
d.text(782, 261, '(same slides)', 11.5, MIST, 600)
d.text(30, 306, 'Yet you have hardly ever seen Google Search down. How does an app keep running while machines fail?',
       12.5, INK, 700)
d.text(30, 330, 'This episode: (1) the load balancer finds a dead server and stops sending it requests: health checks;', 12,
       INK, 600)
d.text(30, 350, '(2) the load balancer itself has a copy, so its own crash does not stop the app.', 12, INK, 600)
d.text(30, 380, 'Nothing here says how Google is built: the slides give only the numbers above.', 11.5, MIST, 600)
d.save(OUT, '01-things-will-crash.svg')

# 2. the example
d = D(960, 430, 'The example: your app on 10 servers, and one crashes 5 seconds after Tatkal opens',
      'EXAMPLE: your app, its 10 servers, the crash and Rahul. Tatkal opens one day before the journey: AC 10:00 AM, non-AC 11:00 AM.')
d.card(30, 120, 150, 70, 'Rahul\'s phone', ['Book Now · 10:00:05'], ICE2, ICE, mono=False, tsize=13, lsize=11)
d.arrow(184, 155, 296, 155, BLUE, 'request', lcol=BLUE)
d.card(300, 120, 150, 70, '?', ['which server?'], WHITE, BLUE, mono=False, tsize=16, lsize=11)
d.box(540, 76, 390, 226, BAND, LINE, 12, dash=True)
d.text(556, 98, 'your app: 10 servers (EXAMPLE)', 11.5, MIST, 700)
for i in range(10):
    y = 108 + (i % 5) * 38
    x = 556 + (i // 5) * 186
    bad = i == 5
    d.chip(x, y, 172, 30, f'Server {i + 1}' + (' · crashed' if bad else ''), RED2 if bad else WHITE,
           RED if bad else BLUE, RED if bad else NAVY, 11.5, True, 700)
d.arrow(454, 155, 536, 155, BLUE, w=1.8)
flow(d, 30, 236, [('10:00:00 Tatkal opens', *W), ('10:00:05 Server 6 crashes', *R)], gap=26, size=11.5)
d.text(30, 326, 'Server = a computer an app runs on. Request = a message from the phone to a server.', 12.5, INK, 600)
d.text(30, 348, 'Load = the work coming to the servers. The software in front of all the servers that spreads the load', 12.5,
       INK, 600)
d.text(30, 368, 'over them, and decides where each request goes, is the load balancer.', 12.5, INK, 600)
d.chip(30, 386, 300, 30, '1 · how does it know one is dead?', ICE2, BLUE, NAVY, 12, True, 700)
d.chip(344, 386, 260, 30, '2 · what if it dies itself?', ICE2, BLUE, NAVY, 12, True, 700)
d.text(618, 406, 'the two questions of this episode', 11.5, MIST, 700)
d.save(OUT, '02-the-example.svg')

# 3. front door
d = D(960, 440, 'The front door: the phone knows only the load balancer\'s address',
      'All addresses, the POST /book line and the shared database are EXAMPLES. 203.0.113.x and 10.0.1.x are documentation / private ranges.')
d.card(30, 150, 160, 76, 'Rahul\'s phone', ['203.0.113.25', 'knows one address'], ICE2, ICE, tsize=13, lsize=11)
d.arrow(194, 188, 286, 188, BLUE, 'POST /book', lcol=BLUE)
d.card(290, 150, 180, 76, 'Load balancer', ['203.0.113.10', 'the one address outside'], WHITE, BLUE, tsize=13,
       lsize=11)
d.box(510, 78, 250, 300, BAND, LINE, 12, dash=True)
d.text(524, 100, 'inside AWS Mumbai only', 11.5, MIST, 700)
for i in range(10):
    y = 112 + (i % 5) * 50
    x = 524 + (i // 5) * 118
    d.chip(x, y, 108, 32, f'10.0.1.{i + 1}', WHITE, BLUE, NAVY, 11, True, 700)
d.arrow(474, 188, 520, 188, BLUE, w=1.6)
d.card(800, 150, 130, 76, 'Database', ['one, shared', 'by all 10'], ICE2, BLUE, mono=False, tsize=13, lsize=11)
d.arrow(764, 188, 796, 188, MIST, w=1.4)
d.text(30, 270, 'Request line:', 12, NAVY, 800)
d.runs(124, 270, [('POST ', INK, 600), ('/book', RED, 800), (' HTTP/1.1', INK, 600)], 12.5, mono=True)
d.line(162, 275, 199, 275, RED, 2)
d.text(30, 296, 'path = the part that says what the app wants', 11.5, RED, 700)
d.text(30, 410, 'Like the DMart staff member at the head of one long line: every customer comes to him first, and he never sends anyone to a closed counter.',
       11.5, MIST, 600)
d.text(30, 390, 'Real load balancers: AWS\'s ready-made ALB (Application Load Balancer), or free Nginx and HAProxy on your own servers.',
       12, INK, 600)
d.save(OUT, '03-front-door.svg')

# 4. round robin
d = D(960, 330, 'Round robin: in turn, then from the top. The default in AWS\'s ALB and in Nginx',
      'Algorithm = the rule a load balancer uses to pick a server. 5,000 requests a second is an EXAMPLE.')
for i in range(12):
    srv = i % 10
    x = 30 + i * 76
    again = i >= 10
    d.chip(x, 88, 64, 28, f'req {i + 1}', RED2 if again else WHITE, RED if again else LINE, RED if again else INK, 11,
           True, 700)
    d.arrow(x + 32, 118, x + 32, 142, RED if again else MIST, w=1.4)
    d.chip(x, 146, 64, 28, f'S{srv + 1}', ICE2, BLUE, NAVY, 11.5, True, 800)
d.text(790, 196, 'after S10, back to S1', 11.5, RED, 700)
flow(d, 30, 222, [('5,000 requests a second', *W), ('÷ 10 servers', *W), ('= 500 each, every second', *B)])
d.text(30, 290, 'Default = what runs if you change nothing. AWS: "The default routing algorithm is round robin."', 12.5,
       INK, 600)
d.text(30, 310, 'nginx.org: with no method set, "it defaults to round-robin".', 12, MIST, 600)
d.save(OUT, '04-round-robin.svg')

# 5. a health check
d = D(960, 360, 'A health check: every few seconds the load balancer asks each server, "are you OK?"',
      'The /health route and the 9:59:30 AM clock are EXAMPLES. A status code is a three-digit result number (RFC 9110).')
d.card(30, 110, 170, 70, 'Load balancer', ['every few seconds'], ICE2, BLUE, mono=False, tsize=13, lsize=11)
d.card(440, 110, 170, 70, 'Server 6', ['9:59:30 AM · healthy'], WHITE, BLUE, mono=False, tsize=13, lsize=11)
d.arrow(204, 130, 436, 130, BLUE, 'GET /health', lcol=BLUE)
d.arrow(436, 162, 204, 162, NAVY, '200 OK', lcol=NAVY, ldy=18)
d.box(650, 96, 280, 100, WHITE, LINE, 8)
d.text(664, 118, 'in the server\'s code (EXAMPLE)', 11, MIST, 700)
d.text(664, 142, 'route GET /health:', 12, NAVY, 700, mono=True)
d.text(664, 162, '  return 200, "OK"', 12, INK, 600, mono=True)
d.text(664, 182, '  # a small, quick answer', 11.5, MIST, 600, mono=True)
d.text(30, 236, 'The answers the load balancer can get', 12.5, NAVY, 800)
flow(d, 30, 248, [('200 OK in time', *B), ('pass ✓', *B)], gap=30)
flow(d, 330, 248, [('no answer in 5 s', *R), ('fail ✗', *R)], gap=30)
flow(d, 640, 248, [('another code: 503', *R), ('fail ✗', *R)], gap=30)
d.text(30, 314, 'Health check = a small request the load balancer sends to each server on a fixed path, again and again.', 12.5,
       INK, 600)
d.text(30, 336, 'Like the DMart staff member glancing along the counters: no cashier at a counter, no customers sent there.', 12,
       MIST, 600)
d.save(OUT, '05-health-check.svg')

# 6. ALB defaults
d = D(960, 440, 'AWS ALB defaults: check every 30 s, wait 5 s, out after 2 fails in a row, back after 5 passes',
      'AWS, "Health checks for Application Load Balancer target groups" (instance and IP targets). The path /health is ours.')
rows = [('Path', '/health', 'AWS default: /'), ('Interval', '30 s', 'time between 2 checks'),
        ('Timeout', '5 s', 'no answer → fail'), ('Unhealthy threshold', '2', 'fails in a row → out'),
        ('Healthy threshold', '5', 'passes in a row → back'), ('Success codes', '200', 'what counts as OK')]
d.box(30, 80, 400, 34 + 36 * len(rows), WHITE, BLUE, 10)
d.text(46, 102, 'Health check settings', 13, NAVY, 800)
for i, (k, v, note) in enumerate(rows):
    y = 114 + i * 36
    if i % 2 == 0:
        d.box(38, y, 384, 32, BAND, BAND, 4, 0)
    d.text(48, y + 21, k, 12, INK, 700)
    d.text(214, y + 21, v, 12.5, RED if i in (1, 2, 3, 4) else NAVY, 800, mono=True)
    d.text(292, y + 21, note, 11, MIST, 600)


def ticks(x, y, marks, label, col=NAVY):
    d.text(x, y - 10, label, 12, col, 800)
    for k, m in enumerate(marks):
        ok = m == '✓'
        d.chip(x + k * 40, y, 32, 28, m, ICE2 if ok else RED2, BLUE if ok else RED, NAVY if ok else RED, 13, False, 800)


ticks(470, 110, ['✓', '✓', '✗', '✓', '✓'], 'One miss is not death: one late answer can happen to anyone')
d.text(680, 129, '→ stays in', 12, NAVY, 700)
ticks(470, 190, ['✓', '✓', '✗', '✗'], 'Two fails in a row: unhealthy, no new requests', RED)
d.text(640, 209, '→ out', 12, RED, 800)
ticks(470, 270, ['✓', '✓', '✓', '✓', '✓'], 'A server that comes back: 5 passes in a row')
d.text(680, 289, '→ back in', 12, NAVY, 700)
flow(d, 470, 320, [('5 × 30 s', *W), ('= 150 s', *W), ('= 2.5 minutes', *B)], gap=28)
d.text(30, 400, 'A check every 30 s, wait 5 s for the answer, 2 fails in a row → out, 5 passes in a row → back.', 12.5,
       INK, 700)
d.text(30, 422, 'Each check is one box above, 30 s apart. A new server must pass one check before it gets any requests.', 12,
       MIST, 600)
d.save(OUT, '06-alb-defaults.svg')

# 7. the Tatkal minute
d = D(960, 420, 'Server 6 crashes at 10:00:05. With ALB defaults, the load balancer can take about a minute to know',
      'Server 6\'s crash and 5,000 requests a second are EXAMPLES. Detection = interval × unhealthy threshold, at most.')
X0, X1 = 70, 900


def tx(s):                                        # seconds after 10:00:00
    return X0 + s / 70 * (X1 - X0)


d.line(X0, 200, X1, 200, NAVY, 1.6)
for s in range(0, 71, 10):
    d.line(tx(s), 195, tx(s), 205, NAVY, 1.4)
    d.text(tx(s), 224, f'+{s} s' if s else '10:00:00', 11, MIST, 600, 'middle')
d.box(tx(5), 150, tx(60) - tx(5), 34, RED2, RED, 4)
d.text((tx(5) + tx(60)) / 2, 172, 'every 10th request still goes to Server 6: 500 a second fail', 12, RED, 800, 'middle')
d.dot(tx(5), 200, 7, RED)
d.text(tx(5), 110, 'crash', 11.5, RED, 800, 'middle')
d.text(tx(5), 126, '+5 s', 11.5, RED, 700, 'middle')
for s, lab in ((30, 'check 1 ✗'), (60, 'check 2 ✗')):
    d.chip(tx(s) - 44, 106, 88, 28, lab, RED2, RED, RED, 11.5, True, 800)
d.chip(tx(60) + 8, 236, 150, 28, 'unhealthy: out', ICE2, BLUE, NAVY, 11.5, True, 800)
d.arrow(tx(60), 206, tx(60) + 20, 234, MIST, w=1.2)
d.text(30, 296, 'Up to about 1 minute × 500 a second:', 12.5, NAVY, 800)
flow(d, 290, 278, [('500 × 60', *W), ('up to 30,000 errors', *R)], gap=28)
d.text(30, 334, 'in the very first minute of Tatkal; if Rahul\'s request was one of them, he got an error too.', 12.5, INK,
       600)
d.text(30, 368, 'The error: 502 (the server reset the connection) or 504 (no connection within 10 s), says AWS\'s ALB troubleshooting page.',
       12, MIST, 600)
d.text(30, 390, '502 / 504 = the server behind the load balancer did not answer properly. Our mock error screen is in the video only.',
       12, MIST, 600)
d.save(OUT, '07-tatkal-minute.svg')

# 8. faster checks
d = D(960, 390, 'Shorter checks, fewer errors: how long a dead server keeps getting requests',
      'At most interval × fails in a row. 500 requests a second to the dead server (EXAMPLE).')
K = 640 / 60
rows = [('ALB defaults', '30 s × 2 fails', 60, '≈ 60 s → up to 30,000 errors', R),
        ('ALB, interval 10 s', '10 s × 2 fails', 20, '≈ 20 s → about 10,000 errors', B),
        ('HAProxy defaults', '2 s × 3 fails', 6, '≈ 6 s', B)]
for i, (name, how, s, res, (f, st, col)) in enumerate(rows):
    y = 90 + i * 70
    d.text(30, y + 14, name, 12.5, NAVY, 800)
    d.text(30, y + 34, how, 11.5, MIST, 700, mono=True)
    d.box(200, y, s * K, 36, f, st, 6)
    d.text(200 + s * K + 10 if s < 40 else 200 + s * K - 10, y + 23, res, 12, col, 800, 'start' if s < 40 else 'end')
for s_ in (0, 20, 40, 60):
    d.line(200 + s_ * K, 290, 200 + s_ * K, 296, MIST, 1.2)
    d.text(200 + s_ * K, 284, f'{s_} s', 10.5, MIST, 600, 'middle')
d.line(200, 293, 200 + 60 * K, 293, MIST, 1)
d.text(30, 330, 'HAProxy checks a server only when its line has "check":', 12, INK, 600)
d.chip(400, 312, 440, 28, 'server s6 10.0.1.6:8080 check inter 2s fall 3 rise 2', ICE2, BLUE, NAVY, 11.5, True, 700)
d.text(30, 364, 'inter 2s, fall 3 and rise 2 are HAProxy\'s own defaults, written out: every 2 s, out after 3 fails, back after 2 passes.',
       12, MIST, 600)
d.save(OUT, '08-faster-checks.svg')

# 9. not too fast
d = D(960, 420, 'Not too fast either: a slow server marked dead pushes its load onto the rest',
      'EXAMPLE numbers: 5,000 requests a second over 10 servers. 5,000 ÷ 9 and 5,000 ÷ 8 are our arithmetic.')
steps = [('10 servers', 'busy, 500 each', (), ()), ('1 slow 6 s, marked dead', '5,000 ÷ 9 ≈ 556 each', (6,), ()),
         ('the rest slow down too', '5,000 ÷ 8 = 625 each', (6, 3), ())]
for k, (head, sub, dead, _) in enumerate(steps):
    y = 84 + k * 82
    d.text(30, y + 22, head, 12.5, RED if k else NAVY, 800)
    d.text(30, y + 42, sub, 11.5, MIST, 700, mono=True)
    servers(d, 240, y + 8, dead=dead, step=66, w=58, size=11)
d.text(30, 342, 'AWS Builders\' Library: "Taking servers out of service during an overload can cause a downward spiral."',
       12.5, INK, 600)
d.chip(30, 360, 330, 32, 'catch a dead server fast', ICE2, BLUE, NAVY, 12, True, 700)
d.text(480, 381, '⇄', 18, NAVY, 800, 'middle')
d.chip(600, 360, 330, 32, 'do not panic on one delay', ICE2, BLUE, NAVY, 12, True, 700)
d.save(OUT, '09-not-too-fast.svg')

# 10. what /health should check, and fail open
d = D(960, 420, 'What should /health check? The server itself, not the shared database',
      'AWS Builders\' Library, "Implementing health checks"; AWS ALB docs (fail open). The 1-minute slowdown is an EXAMPLE.')
d.box(30, 80, 430, 190, WHITE, BLUE, 10)
d.text(48, 106, 'Good: local checks', 13, NAVY, 800)
for k, t in enumerate(['✓ the program is running', '✓ the disk is not full', '✓ it can answer at all']):
    d.chip(48, 122 + k * 42, 260, 32, t, ICE2, BLUE, NAVY, 12, True, 700)
d.text(48, 254, 'only this server\'s own problems', 11.5, MIST, 700)
d.box(500, 80, 430, 190, WHITE, RED, 10)
d.text(518, 106, 'Risky: /health also checks the database', 13, RED, 800)
servers(d, 518, 122, n=10, step=40, w=34, h=28, dead=range(1, 11), labels=[''] * 10, size=10)
d.text(518, 172, 'the shared database is slow for 1 minute', 11.5, RED, 700)
d.text(518, 190, '→ all 10 servers fail /health together', 11.5, RED, 700)
d.chip(518, 206, 394, 32, 'ALB: all unhealthy → send to all (fail open)', RED2, RED, RED, 11.5, True, 800)
d.text(518, 256, 'AWS: "the load balancer fails open"', 11.5, MIST, 700)
d.text(30, 306, 'Fail open = when every server fails its check, the ALB ignores health and spreads requests over all of them,',
       12.5, INK, 600)
d.text(30, 326, 'by its algorithm. Reason: some errors are better than the whole app down.', 12.5, INK, 600)
d.text(30, 360, 'The Builders\' Library warns that a dependency check makes one shared failure take every server out together:',
       12, MIST, 600)
d.text(30, 380, '"a cascading failure". So the load balancer\'s check stays local; the database is watched by other monitoring.',
       12, MIST, 600)
d.save(OUT, '10-what-health-checks.svg')

# 11. active vs passive
d = D(960, 380, 'Two kinds of health check: active (the load balancer asks) and passive (it watches real requests)')
d.box(30, 66, 430, 236, WHITE, BLUE, 10)
d.text(48, 92, 'ACTIVE · AWS ALB, HAProxy', 13, NAVY, 800)
d.card(48, 110, 120, 50, 'LB', ['asks'], ICE2, BLUE, mono=False, tsize=13, lsize=11)
d.card(320, 110, 120, 50, 'Server', ['answers'], WHITE, BLUE, mono=False, tsize=13, lsize=11)
d.arrow(172, 124, 316, 124, BLUE, 'GET /health', lcol=BLUE)
d.arrow(316, 148, 172, 148, NAVY, '200 OK', lcol=NAVY, ldy=18)
d.text(48, 200, 'separate small requests on a fixed', 12, INK, 600)
d.text(48, 218, 'path, every interval, busy or not', 12, INK, 600)
d.text(48, 252, 'HAProxy turns it on per server: check', 11.5, MIST, 700)
d.text(48, 270, 'ALB: always on, settings per target group', 11.5, MIST, 700)
d.box(500, 66, 430, 236, WHITE, RED, 10)
d.text(518, 92, 'PASSIVE · free Nginx', 13, RED, 800)
flow(d, 518, 110, [('1 real request fails', *R), ('skip it 10 s', *W)], gap=26, size=11.5)
flow(d, 518, 156, [('then 1 real request', *W), ('OK → back', *B)], gap=26, size=11.5)
d.chip(518, 206, 394, 30, 'server 10.0.1.6:8080 max_fails=1 fail_timeout=10s;', ICE2, BLUE, NAVY, 11, True, 700)
d.text(518, 260, 'those are nginx\'s defaults, written out', 11.5, MIST, 700)
d.text(518, 278, 'active checks are only in paid NGINX Plus', 11.5, MIST, 700)
d.text(30, 336, 'Active = the load balancer asks on its own. Passive = no extra requests, but a real user\'s request is the one that fails.',
       12, INK, 600)
d.text(30, 358, 'And if every server is unhealthy, the ALB fails open (diagram 10).', 12, MIST, 600)
d.save(OUT, '11-active-passive.svg')

# 12. draining
d = D(960, 400, 'Draining: you remove Server 9 for new code without cutting the bookings running on it',
      'EXAMPLE: the 9:30 AM restart and the 40 bookings. Real: the ALB\'s deregistration delay, 300 s by default.')
steps = [('9:30 AM · you: remove Server 9', W), ('draining: no new requests', R), ('40 bookings finish', B),
         ('out (≤ 300 s, or once empty)', W), ('restart with new code', W), ('health checks ✓ → back in', B)]
for k, (t, c) in enumerate(steps):
    x = 30 + (k % 3) * 310
    y = 96 + (k // 3) * 96
    d.chip(x, y, 280, 40, t, *c, 12, True, 700)
    if k % 3 < 2:
        d.arrow(x + 284, y + 20, x + 306, y + 20, MIST, w=1.6)
d.path('M 790 140 C 790 170, 160 160, 160 188', MIST, w=1.6)
d.text(30, 264, 'Stopped at once instead, the 40 payments would be cut in the middle. AWS: if a draining server closes a', 12.5,
       INK, 600)
d.text(30, 284, 'connection before the delay is over, the client gets a 500-level error.', 12.5, INK, 600)
d.text(30, 320, 'Like a DMart cashier\'s "Counter Closed" board: no new customers, but the people already in line are billed.',
       12, MIST, 600)
d.text(30, 342, 'AWS: deregistration delay, default 300 seconds = 5 minutes; if the server has no requests left, it leaves at once.',
       12, MIST, 600)
d.text(30, 372, 'Health check catches a dead server; thresholds stop false alarms; draining lets running requests finish.',
       12.5, NAVY, 800)
d.save(OUT, '12-draining.svg')

# 13. single point of failure
d = D(960, 380, 'Question 2: if the one load balancer dies, the whole app is down, though all 10 servers are fine',
      'EXAMPLE addresses. The servers have only inside addresses, so the phone cannot reach them on its own.')
d.card(30, 140, 160, 70, 'Rahul\'s phone', ['knows 203.0.113.10'], ICE2, ICE, mono=False, tsize=13, lsize=11)
d.arrow(194, 175, 296, 175, RED, w=1.8)
d.card(300, 140, 170, 70, 'Load balancer ✗', ['crashed'], RED2, RED, tcol=RED, mono=False, tsize=13, lsize=11)
d.box(520, 76, 410, 200, BAND, LINE, 12, dash=True)
d.text(536, 98, 'healthy, but unreachable from outside', 11.5, MIST, 700)
for i in range(10):
    d.chip(536 + (i % 5) * 78, 116 + (i // 5) * 60, 68, 34, f'S{i + 1} ✓', WHITE, BLUE, NAVY, 11.5, True, 700)
d.chip(536, 240, 220, 28, 'no address the phone knows', WHITE, LINE, MIST, 11, True, 700)
d.text(30, 310, 'Single point of failure (SPOF) = one part whose loss stops everything.', 12.5, INK, 700)
d.text(30, 332, 'In DMart, if the staff member goes home, customers may walk to a counter by themselves. Rahul\'s phone cannot:',
       12, MIST, 600)
d.text(30, 352, 'it knows only the load balancer\'s address.', 12, MIST, 600)
d.save(OUT, '13-spof.svg')

# 14. virtual IP
d = D(960, 420, 'The fix: two load balancer machines and one address that can move, the virtual IP',
      'EXAMPLE address 203.0.113.10. keepalived = the free tool on both machines that moves the address (it uses VRRP).')
d.card(30, 160, 160, 70, 'Rahul\'s phone', ['knows 203.0.113.10'], ICE2, ICE, mono=False, tsize=13, lsize=11)
d.box(290, 80, 250, 130, ICE2, BLUE, 12)
d.text(306, 104, 'MAIN · HAProxy + keepalived', 12.5, NAVY, 800)
d.chip(306, 120, 218, 32, 'holds 203.0.113.10', RED2, RED, RED, 12, True, 800)
d.text(306, 186, 'does all the work', 11.5, NAVY, 700)
d.box(290, 250, 250, 110, WHITE, LINE, 12, dash=True)
d.text(306, 274, 'BACKUP · HAProxy + keepalived', 12.5, MIST, 800)
d.text(306, 300, 'waits, ready to take the address', 11.5, MIST, 700)
d.text(306, 340, 'listens for "I\'m OK"', 11.5, MIST, 700)
d.arrow(194, 188, 286, 150, BLUE, w=1.8)
for k in range(3):
    d.arrow(450 + k * 34, 214, 450 + k * 34, 246, BLUE, w=1.4, dash=True)
d.text(306, 236, '"I\'m OK" every 1 s', 11.5, BLUE, 700)
d.box(580, 80, 350, 280, WHITE, LINE, 10)
d.text(598, 104, 'Servers S1 … S10', 12.5, NAVY, 800)
for i in range(10):
    d.chip(598 + (i % 5) * 64, 120 + (i // 5) * 46, 56, 32, f'S{i + 1}', WHITE, BLUE, NAVY, 11, True, 700)
d.arrow(544, 150, 594, 150, BLUE, w=1.6)
d.text(598, 240, 'Only the machine holding the', 12, INK, 600)
d.text(598, 258, 'address answers it. If MAIN stops,', 12, INK, 600)
d.text(598, 276, 'BACKUP takes the same address,', 12, INK, 600)
d.text(598, 294, 'so the phone needs no change.', 12, INK, 600)
d.text(30, 392, 'DMart: the customers go to whoever holds the "BILLING" board; if he leaves, the other staff member picks up the same board.',
       11.5, MIST, 600)
d.save(OUT, '14-virtual-ip.svg')

# 15. failover timeline
d = D(960, 380, 'Failover: the backup takes the address a little over 3 s after the last "I\'m OK", under 4 s in all',
      'keepalived.conf manual and RFC 9568 (VRRP v3): timeout = 3 × advert interval + skew. Backup priority 100 assumed.')
T0, T1 = 70, 900


def ts(s):
    return T0 + s / 6 * (T1 - T0)


d.line(T0, 200, T1, 200, NAVY, 1.6)
for s in range(7):
    d.line(ts(s), 195, ts(s), 205, NAVY, 1.4)
    d.text(ts(s), 224, f'{s} s', 11, MIST, 600, 'middle')
for s in (0, 1):
    d.chip(ts(s) - 34, 150, 68, 28, 'I\'m OK', ICE2, BLUE, NAVY, 11, True, 700)
    d.arrow(ts(s), 180, ts(s), 194, BLUE, w=1.4)
d.text(ts(1) + 50, 112, 'MAIN stops just after 1 s', 11.5, RED, 800)
d.dot(ts(1.15), 200, 7, RED)
for s in (2, 3, 4):
    d.chip(ts(s) - 34, 150, 68, 28, 'missed', RED2, RED, RED, 11, True, 700)
d.box(ts(1), 240, ts(4.61) - ts(1), 30, BAND, BLUE, 4)
d.text((ts(1) + ts(4.61)) / 2, 260, '3 × 1 s + skew 0.61 s = 3.61 s', 12, NAVY, 800, 'middle')
d.chip(ts(4.61) + 6, 240, 200, 30, 'BACKUP takes 203.0.113.10', RED2, RED, RED, 11.5, True, 800)
d.text(30, 314, 'Skew = (256 − priority) ÷ 256 × interval = (256 − 100) ÷ 256 × 1 s ≈ 0.61 s: a short safety wait.', 12.5,
       INK, 600)
d.text(30, 336, 'Switching from the main machine to the backup is called failover. Requests flow again in under 4 s.', 12.5,
       INK, 600)
d.text(30, 358, 'keepalived\'s manual: at priority 128 the backup "would normally wait 3.5 seconds before taking over".', 12,
       MIST, 600)
d.save(OUT, '15-failover.svg')

# 16. ALB across Availability Zones
d = D(960, 470, 'AWS\'s ALB is not one machine: a node in each zone you pick, at least 2, behind one name',
      'AWS Mumbai (ap-south-1) zone IDs aps1-az1, aps1-az2, aps1-az3. The load balancer\'s name is an EXAMPLE.')
d.chip(30, 80, mono_w('tatkal-app-lb-1234567890.ap-south-1.elb.amazonaws.com', 12) , 32,
       'tatkal-app-lb-1234567890.ap-south-1.elb.amazonaws.com', ICE2, BLUE, NAVY, 12, True, 700)
d.text(30, 136, 'The phone looks the name up (DNS, like a contact name giving a number) and gets one node\'s address.', 12,
       INK, 600)
zones = [('aps1-az1', True, True), ('aps1-az2', True, False), ('aps1-az3', False, False)]
for k, (z, node, fire) in enumerate(zones):
    x = 30 + k * 306
    d.box(x, 160, 288, 180, RED2 if fire else WHITE, RED if fire else BLUE, 12, dash=not node)
    d.text(x + 16, 184, 'Availability Zone ' + z, 12.5, RED if fire else NAVY, 800)
    d.text(x + 16, 204, 'own power and network', 11.5, MIST, 700)
    if node:
        d.chip(x + 16, 218, 160, 30, 'ALB node' + (' ✗' if fire else ' ✓'), RED2 if fire else ICE2,
               RED if fire else BLUE, RED if fire else NAVY, 12, True, 800)
    else:
        d.text(x + 16, 238, 'not picked for this ALB', 11.5, MIST, 700)
    for i in range(3):
        d.chip(x + 16 + i * 58, 268, 50, 28, 'srv', WHITE, RED if fire else LINE, RED if fire else MIST, 10.5, True, 700)
    if fire:
        d.text(x + 16, 324, 'fire or power cut: this zone is down', 11.5, RED, 800)
    elif node:
        d.text(x + 16, 324, 'keeps taking requests ✓', 11.5, NAVY, 800)
d.text(30, 376, 'Availability Zone = a separate group of data centers, many kilometers from the others. Mumbai has 3.', 12.5,
       INK, 600)
d.text(30, 398, 'AWS: an ALB needs "at least two or more Availability Zones" and runs one load balancer node (a copy) in each.',
       12, MIST, 600)
d.text(30, 420, 'So it has no single fixed IP address: its DNS name returns the node addresses (with a 60 s TTL, the time a', 12,
       MIST, 600)
d.text(30, 440, 'phone may keep that answer). If one zone has a problem, the node in the other zone keeps serving.', 12, MIST, 600)
d.save(OUT, '16-alb-zones.svg')

# 17. interview answers
d = D(960, 420, 'The interview round: the two answers on one page')
d.box(30, 64, 430, 290, WHITE, BLUE, 10)
d.text(48, 90, 'Q1 · add and remove servers easily', 13, NAVY, 800)
items = [('add', 'passes its health check → gets requests'), ('remove', 'drain first, then take it out'),
         ('dead', 'health checks take it out'), ('', 'right interval, timeout, thresholds'),
         ('app', 'knows only the LB\'s address'), ('', '→ nothing changes for the app')]
for k, (a, b) in enumerate(items):
    y = 108 + k * 38
    if a:
        d.chip(48, y, 72, 28, a, ICE2, BLUE, NAVY, 11.5, True, 800)
    d.text(132, y + 19, b, 12, INK, 600)
d.box(500, 64, 430, 290, WHITE, RED, 10)
d.text(518, 90, 'Q2 · is the load balancer a SPOF?', 13, RED, 800)
d.text(518, 118, 'Yes, if it is one machine.', 12.5, RED, 800)
d.chip(518, 136, 394, 30, 'Fix 1 · main + backup + virtual IP', ICE2, BLUE, NAVY, 12, True, 800)
d.text(518, 186, 'keepalived (VRRP) moves the address:', 12, INK, 600)
d.text(518, 204, 'failover in a few seconds (≈ 3.6 s)', 12, INK, 600)
d.chip(518, 226, 394, 30, 'Fix 2 · a managed LB in 2+ zones', ICE2, BLUE, NAVY, 12, True, 800)
d.text(518, 276, 'AWS ALB: a node in each zone, one DNS', 12, INK, 600)
d.text(518, 294, 'name; a zone fails, the other serves', 12, INK, 600)
d.text(30, 396, 'Q1: Media.net, SDE 1, manager\'s round, 2021 (Naukri Code360). Q2: GitHub, SDE 2, design round, Jan 2022 (LeetCode).',
       11.5, MIST, 600)
d.save(OUT, '17-interview-answers.svg')

print('diagrams written to', OUT)
