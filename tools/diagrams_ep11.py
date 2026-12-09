"""Draws the Ep 11 (Latency & Throughput) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep11.py           (writes ep11-latency-throughput/diagrams/*.svg)
       python3 tools/diagrams_ep11.py --cover   (after build_pdf.py: puts Ep 11's cover line and topic chips into
                                                 ep11-latency-throughput/notes.html; build_pdf.py's COVERS table has
                                                 no Ep 11 entry yet, and the shared tools are left unchanged)
Real: every network number (ping, curl -w, lanes.py, networkQuality, traceroute) and the RAM / SSD numbers were measured on
Amit's Mac (Apple M4, home WiFi) on Sat 28 Nov 2026, 10:43-11:00 AM IST (the script's measurement log).
EXAMPLES: the highway and its car counts, the 1,000 MB movie, the 100 requests, the chai stall, the CRED and Datadog numbers,
the CDN photo."""
import html, math, os, sys
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = 'ep11-latency-throughput'

BLURB = ('Why the same request takes 22 ms to Mumbai and 236 ms to Virginia: latency, bandwidth and throughput, bits '
         'and bytes, queueing, ping and traceroute, the speed of light in fibre, the three round trips of a new '
         'connection, percentiles and tail latency, the RAM and SSD numbers, and what counts as fast. '
         'With real measurements, diagrams, code and interview questions.')
CHIPS = ['latency', 'bandwidth', 'throughput', 'Mbps vs MB/s', 'queueing', 'ping', 'round trip', 'traceroute',
         'speed of light', '3 round trips', 'p50 / p95 / p99', 'tail latency', "Little's Law", 'interview questions']

if '--cover' in sys.argv:
    p = os.path.join(ROOT, EP, 'notes.html')
    page = open(p, encoding='utf-8').read()
    old_blurb = '<p>Everything in the video, with worked examples, diagrams and interview questions.</p>'
    assert old_blurb in page and '<div class="chips"></div>' in page, 'run build_pdf.py first'
    page = page.replace(old_blurb, f'<p>{html.escape(BLURB)}</p>')
    page = page.replace('<div class="chips"></div>',
                        '<div class="chips">' + ''.join(f'<span>{html.escape(c)}</span>' for c in CHIPS) + '</div>')
    open(p, 'w', encoding='utf-8').write(page)
    print('cover written into', p)
    sys.exit(0)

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


def car(d, x, y, fill=WHITE, stroke=MIST):
    d.box(x, y, 24, 14, fill, stroke, 4, 1.2)


# 1. 22 ms vs 236 ms
d = D(960, 330, 'Same home, same WiFi, same laptop: 22 ms to Mumbai, 236 ms to Virginia',
      'Round trip of a small packet (ping, 30 packets each, Sat 28 Nov 2026). The only difference is the distance.')
d.card(30, 96, 170, 132, 'Laptop', ['home WiFi', 'Apple M4 Mac'], ICE2, ICE, mono=False, tsize=14, lsize=12)
X0, PX = 250, 2.64                               # 0 ms at x 250, 2.64 px per ms (250 ms = 660 px)
rows = [('AWS Mumbai (ap-south-1)', 22, 'average 22.431 ms', ICE2, BLUE, NAVY, 116),
        ('AWS US East, N. Virginia (us-east-1)', 236, 'average 235.554 ms', RED2, RED, RED, 192)]
for name, ms, avg, fill, stroke, col, y in rows:
    d.arrow(204, y + 15, X0 - 6, y + 15, MIST, w=1.4)
    d.text(X0, y - 8, name, 12.5, NAVY, 800)
    d.box(X0, y, ms * PX, 30, fill, stroke, 6)
    if ms < 100:
        d.runs(X0 + ms * PX + 10, y + 20, [(f'{ms} ms', col, 800), (f'   {avg}', MIST, 600)], 13)
    else:
        d.text(X0 + ms * PX - 10, y + 20, f'{ms} ms', 13, col, 800, 'end')
        d.text(X0 + 10, y + 20, avg, 11.5, MIST, 600)
for v in range(0, 251, 50):
    x = X0 + v * PX
    d.line(x, 236, x, 244, MIST, 1.2)
    d.text(x, 260, f'{v} ms', 11, MIST, 600, 'middle')
d.line(X0, 236, X0 + 250 * PX, 236, LINE, 1.2)
d.text(30, 294, 'ms = millisecond = 1/1,000 of a second, so 236 ms is about a quarter of a second.', 12.5, INK, 600)
d.text(30, 314, 'Round trip = there and back. The time it takes is called latency.', 12, MIST, 600)
d.save(OUT, '01-22-vs-236.svg')

# 2. the highway
d = D(960, 390, 'Three words on one road: latency, bandwidth, throughput (Yamuna Expressway, EXAMPLE numbers)')
RY = 96
d.box(30, RY, 900, 90, BAND, LINE, 8)
for k in (1, 2):
    d.line(34, RY + 30 * k, 926, RY + 30 * k, MIST, 1.2, True)
d.box(640, RY - 4, 24, 98, RED2, RED, 4)
d.text(652, 84, 'toll plaza: jam', 12, RED, 800, 'middle')
queue = [560, 586, 612]
for lane in range(3):
    cy = RY + 8 + lane * 30
    for x in queue:
        car(d, x, cy, WHITE, MIST)
    for x in ([320, 440] if lane != 1 else [380, 500]):
        car(d, x, cy)
    for x in ([720, 850] if lane != 2 else [790]):
        car(d, x, cy)
car(d, 120, RY + 8, RED, RED)
d.arrow(150, RY + 15, 196, RY + 15, RED, w=1.6)
d.text(132, 84, 'one car: 2 hours', 12, RED, 800, 'middle')
d.text(30, 206, 'Greater Noida', 12, MIST, 700)
d.text(930, 206, 'Agra', 12, MIST, 700, 'end')
d.text(480, 206, '3 lanes towards Agra', 12, MIST, 700, 'middle')
cards = [('LATENCY', 'one car\'s time', 'Greater Noida → Agra: 2 h', RED2, RED, RED),
         ('BANDWIDTH', 'the most the road can carry', '3 lanes × 1,000 = 3,000 cars/h', ICE2, BLUE, NAVY),
         ('THROUGHPUT', 'what actually arrived', 'jam at the toll: 2,000 cars/h', WHITE, BLUE, NAVY)]
for i, (a, b, c, f, s, col) in enumerate(cards):
    d.card(30 + i * 310, 226, 280, 86, a, [(b, INK), (c, col)], f, s, tcol=col, mono=False, tsize=14, lsize=12)
d.text(30, 344, 'Widen it to 6 lanes: the capacity doubles to 6,000 cars an hour, but one car still needs 2 hours.', 12.5, INK, 600)
d.text(30, 366, 'More bandwidth does not lower latency. The road is real (165 km, 6 lanes, 3 each way); the times and counts are EXAMPLES.', 12, MIST, 600)
d.save(OUT, '02-highway.svg')

# 3. bits and bytes
d = D(960, 340, 'Your plan counts megabits, your download bar counts megabytes: divide by 8')
d.text(30, 88, 'One byte = 8 bits (a bit is one 0 or one 1)', 13, NAVY, 800)
d.bits(30, 100, 0b01000001)
d.text(180, 118, '= 1 byte (this one is the letter A)', 12, MIST, 600)
d.text(30, 176, 'Measured capacity of the home line (macOS networkQuality, 28 Nov 2026)', 13, NAVY, 800)
flow(d, 30, 188, [('74 Mbps', ICE2, BLUE, NAVY), ('÷ 8', WHITE, LINE, INK), ('≈ 9 MB/s', RED2, RED, RED)])
d.text(420, 210, 'what the download bar can show at best', 12, MIST, 600)
d.text(30, 256, 'A 1,000 MB movie (EXAMPLE) at full capacity', 13, NAVY, 800)
flow(d, 30, 268, [('1,000 MB × 8 = 8,000 megabits', WHITE, BLUE, NAVY), ('÷ 74', WHITE, LINE, INK),
                  ('≈ 108 s ≈ 2 min', RED2, RED, RED)])
d.text(930, 118, 'Mbps = megabits per second', 12, INK, 600, 'end')
d.text(930, 138, 'MB = megabytes', 12, INK, 600, 'end')
d.text(930, 158, '1 megabit = 10,00,000 bits (10 lakh)', 12, MIST, 600, 'end')
d.text(930, 324, 'The plan\'s "speed" is this capacity. It is not latency.', 12, MIST, 600, 'end')
d.save(OUT, '03-bits-and-bytes.svg')

# 4. one lane vs ten lanes
d = D(960, 420, 'One connection = one lane: ten lanes give ten times the throughput at the same latency',
      'Measured to AWS Mumbai: keep-alive HTTPS connections, GET /ping for 6 seconds each run (lanes.py, 28 Nov 2026).')
d.card(30, 92, 150, 40, '1 connection', [], ICE2, BLUE, mono=False, tsize=13)
d.box(200, 96, 440, 32, BAND, LINE, 6)
for k in range(9):
    d.box(212 + k * 46, 103, 34, 18, WHITE, BLUE, 4, 1.2)
d.arrow(642, 112, 660, 112, MIST, w=1.4)
d.chip(664, 94, 266, 36, '≈ 43 requests a second', RED2, RED, RED, 12.5, True, 800)
d.text(664, 152, '1,000 ms ÷ 23 ms each = 43', 12, MIST, 600)
d.card(30, 238, 150, 40, '10 connections', [], ICE2, BLUE, mono=False, tsize=13)
for p in range(10):
    y = 176 + p * 17
    d.box(200, y, 440, 13, BAND, LINE, 4, 1)
    for k in range(9):
        d.box(206 + k * 48 + (p * 7) % 24, y + 2.5, 26, 8, WHITE, BLUE, 2, 1)
d.arrow(642, 258, 660, 258, MIST, w=1.4)
d.chip(664, 240, 266, 36, '423-431 requests a second', RED2, RED, RED, 12.5, True, 800)
d.text(664, 298, 'each request still ≈ 23 ms', 12, MIST, 600)
d.text(664, 318, '(two runs: 431.2 and 422.7)', 12, MIST, 600)
d.text(30, 372, 'Throughput × 10, latency the same: as long as the line and the server have capacity left.', 12.5, INK, 600)
d.text(30, 394, 'Latency = the time of one request. Throughput = requests finished per second.', 12, MIST, 600)
d.save(OUT, '04-lanes.svg')

# 5. queueing
d = D(960, 380, 'Queueing: when the line is full, every packet waits its turn, and latency climbs',
      'macOS networkQuality on the same home line, 28 Nov 2026: the round trip to a nearby test server, idle and under full load.')
for i, (lab, n, ms, f, s, col, note) in enumerate([
        ('Line idle', 1, 7.714, ICE2, BLUE, NAVY, '≈ 8 ms'),
        ('Line full (big download + upload)', 11, 236.958, RED2, RED, RED, '237 ms')]):
    y = 104 + i * 96
    d.text(30, y - 8, lab, 12.5, NAVY, 800)
    d.card(330, y, 70, 40, 'router', [], WHITE, MIST, mono=False, tsize=12)
    for k in range(n):
        d.box(306 - k * 24, y + 12, 18, 16, f, s, 3, 1.2)
    d.arrow(404, y + 20, 440, y + 20, MIST, w=1.4)
    w = ms * 1.9
    d.box(450, y + 5, w, 30, f, s, 6)
    if w < 100:
        d.text(450 + w + 10, y + 26, note, 13, col, 800)
    else:
        d.text(450 + w - 10, y + 26, note, 13, col, 800, 'end')
d.text(30, 258, 'packets waiting in line in front of a router on the path', 11.5, MIST, 600)
d.text(450, 92, 'round trip (to scale)', 11.5, MIST, 700)
d.chip(30, 276, 560, 28, 'Idle Latency: 7.714 milliseconds', BAND, LINE, NAVY, 11.5, True, 600)
d.chip(30, 310, 560, 28, 'Responsiveness: Medium (236.958 milliseconds | 253 RPM)', BAND, LINE, NAVY, 11.5, True, 600)
d.text(620, 288, 'RPM = round trips per minute under load:', 12, INK, 600)
d.text(620, 308, '60,000 ms ÷ 253 ≈ 237 ms each,', 12, INK, 600)
d.text(620, 328, 'about the Virginia ping (236 ms).', 12, RED, 700)
d.text(30, 362, 'Capacity left: latency stays the same. Capacity full: queueing, and latency goes up.', 12.5, NAVY, 700)
d.save(OUT, '05-queueing.svg')

# 6. ping and traceroute
d = D(960, 380, 'ping says how long, traceroute says which way (home → AWS Virginia, 28 Nov 2026)')
nodes = [('Laptop', ['home WiFi'], ICE2, ICE), ('ISP routers', ['(not shown)'], WHITE, LINE),
         ('London', ['qcore4.ldn-london', '.as6453.net'], WHITE, BLUE),
         ('New York', ['qcore1.nto-newyork', '.as6453.net'], WHITE, BLUE),
         ('AWS Virginia', ['us-east-1'], RED2, RED)]
for i, (a, lines, f, s) in enumerate(nodes):
    x = 30 + i * 184
    d.card(x, 84, 164, 80, a, lines, f, s, mono=True, tsize=13, lsize=10.5)
    if i < 4:
        d.arrow(x + 166, 124, x + 182, 124, BLUE)
d.bracket(398, 726, 172, BLUE)
d.text(562, 200, 'AS6453 = Tata Communications\' network (an Indian company, Mumbai)', 12, BLUE, 700, 'middle')
d.text(30, 236, 'traceroute: lists the routers on the way (a router reads the address and passes the packet on).', 12.5, INK, 600)
d.arrow(30, 266, 470, 266, BLUE, w=1.8)
d.arrow(470, 280, 30, 280, RED, w=1.8)
d.text(490, 266, 'there', 12, BLUE, 700)
d.text(490, 286, 'and back = one round trip', 12, RED, 700)
d.text(30, 314, 'ping: sends a small packet, the server sends it straight back, ping prints the time. 30 pings to Virginia:', 12.5, INK, 600)
d.chip(30, 326, 620, 30, 'round-trip min/avg/max/stddev = 235.051/235.554/237.343/0.485 ms', BAND, LINE, NAVY, 11.5, True, 600)
d.text(670, 346, 'A game\'s "ping" is the same round trip.', 12, MIST, 600)
d.save(OUT, '06-ping-traceroute.svg')

# 7. the speed of light
d = D(960, 390, 'Physics sets a floor: light in glass fibre covers about 200 km in one millisecond')
d.dot(70, 104, 8, NAVY)
d.dot(890, 104, 8, NAVY)
d.line(70, 104, 890, 104, BLUE, 3)
d.text(70, 132, 'Mumbai', 12.5, NAVY, 800, 'middle')
d.text(890, 132, 'Virginia', 12.5, NAVY, 800, 'middle')
d.chip(380, 89, 200, 30, '≈ 13,000 km', WHITE, BLUE, NAVY, 12.5, True, 800)
d.text(480, 140, 'in a straight line (exactly 12,854 km)', 11.5, MIST, 600, 'middle')
flow(d, 30, 166, [('13,000 km ÷ 200 km per ms = 65 ms one way', WHITE, BLUE, NAVY), ('× 2 = 130 ms round trip', RED2, RED, RED)])
PX = 3.2                                      # px per ms
d.text(30, 238, 'The floor', 12.5, NAVY, 800)
d.box(160, 222, 130 * PX, 26, RED2, RED, 6)
d.text(160 + 130 * PX - 10, 240, '130 ms', 12.5, RED, 800, 'end')
d.text(30, 280, 'Measured ping', 12.5, NAVY, 800)
d.box(160, 264, 236 * PX, 26, ICE2, BLUE, 6)
d.text(160 + 236 * PX - 10, 282, '236 ms', 12.5, NAVY, 800, 'end')
d.line(160 + 130 * PX, 214, 160 + 130 * PX, 298, RED, 1.6, True)
d.text(160 + 130 * PX + 12, 240, 'the extra 106 ms: see below', 11.5, MIST, 600)
d.text(30, 322, 'Why 236 and not 130? The cable does not run in a straight line, packets wait in router queues, and there is the leg from home.', 12, INK, 600)
d.text(30, 344, 'Light: about 3,00,000 km a second in vacuum, about 2,00,000 km a second in glass (refractive index about 1.47).', 12.5, INK, 600)
d.text(30, 366, 'No money buys a round trip under about 130 ms between these two cities (128.5 ms on the exact 12,854 km). Bars to scale.', 12, MIST, 600)
d.save(OUT, '07-speed-of-light.svg')

# 8. three round trips
d = D(960, 520, 'A new connection costs 3 round trips before the answer arrives',
      'curl -w, a new connection each time, 6 runs each (28 Nov 2026). TCP handshake, then TLS 1.3, then the request.')
LX, SX = 150, 600
d.card(LX - 70, 78, 140, 32, 'Laptop', [], ICE2, ICE, mono=False, tsize=13)
d.card(SX - 70, 78, 140, 32, 'Server', [], ICE2, ICE, mono=False, tsize=13)
d.line(LX, 112, LX, 352, LINE, 1.6)
d.line(SX, 112, SX, 352, LINE, 1.6)
msgs = [(122, 'SYN: "connect?"', True, BLUE), (152, 'SYN-ACK: "yes, come in"', False, BLUE),
        (196, 'ACK ("ok") + ClientHello', True, NAVY), (226, 'ServerHello ... Finished', False, NAVY),
        (270, 'Finished + GET /ping', True, RED), (300, 'HTTP/1.1 200 OK: the answer', False, RED)]
for y, lab, out, col in msgs:
    if out:
        d.arrow(LX + 2, y, SX - 4, y + 22, col, w=1.8)
    else:
        d.arrow(SX - 2, y, LX + 4, y + 22, col, w=1.8)
    d.text((LX + SX) / 2, y + 1, lab, 11.5, col, 700, 'middle')
for y0, y1, a, b, col in [(122, 174, '1 · TCP handshake', 'Transmission Control Protocol', BLUE),
                          (196, 248, '2 · TLS handshake (TLS 1.3)', 'the lock: a fresh secret key', NAVY),
                          (270, 322, '3 · the request', 'and the answer', RED)]:
    d.raw(f'<path d="M640 {y0} h8 v{y1 - y0} h-8" fill="none" stroke="{col}" stroke-width="2"/>')
    d.text(662, (y0 + y1) / 2 - 2, a, 12.5, col, 800)
    d.text(662, (y0 + y1) / 2 + 16, b, 11.5, MIST, 600)
d.text(LX - 14, 370, 'time', 11, MIST, 700, 'end')
d.arrow(LX, 352, LX, 372, MIST, w=1.2)
PX = 0.95                                      # px per ms
for i, (city, total, note, f, s, col) in enumerate([
        ('Mumbai', 75, '≈ 75 ms   (3 round trips of 22 ms = 67 ms, + the server\'s own work)', ICE2, BLUE, NAVY),
        ('Virginia', 715, '≈ 715 ms', RED2, RED, RED)]):
    y = 384 + i * 46
    d.text(30, y + 19, city, 12.5, NAVY, 800)
    d.box(130, y, total * PX, 28, f, s, 6)
    if total < 200:
        d.text(130 + total * PX + 10, y + 19, note, 12, col, 800)
    else:
        for k in (1, 2):
            d.line(130 + total * PX * k / 3, y + 4, 130 + total * PX * k / 3, y + 24, RED, 1.4, True)
        for k, part in enumerate(['TCP', 'TLS', 'request']):
            d.text(130 + total * PX * (k + 0.5) / 3, y + 19, part, 11.5, RED, 700, 'middle')
        d.text(130 + total * PX + 10, y + 19, note, 12.5, col, 800)
d.text(30, 500, 'About 3 × the ping: 3 × 236 ≈ 708 ms. On a connection that stays open, the next request needs only one: ≈ 240 ms.', 12, MIST, 600)
d.save(OUT, '08-three-round-trips.svg')

# 9. percentiles
d = D(960, 430, 'Averages lie: 100 requests, sorted from fastest to slowest (EXAMPLE)')
BASE, K, BW = 350, 0.21, 9                       # baseline y, px per ms, bar pitch
times = [100] * 80 + [300] * 15 + [1000] * 4 + [3500]
for i, v in enumerate(times):
    x = 30 + i * BW
    h = min(v * K, 235)
    f, s = (ICE, ICE) if v == 100 else (BLUE, BLUE) if v == 300 else (RED, RED)
    d.raw(f'<rect x="{x}" y="{BASE - h}" width="{BW - 1.5}" height="{h}" fill="{f}" stroke="{s}" stroke-width="0.6"/>')
xl = 30 + 99 * BW
d.raw(f'<path d="M{xl - 2} {BASE - 200} l{BW + 2} -6 M{xl - 2} {BASE - 194} l{BW + 2} -6" stroke="{WHITE}" stroke-width="3"/>')
d.text(930, 104, '3.5 s (bar cut)', 11.5, RED, 700, 'end')
d.line(30, BASE, 930, BASE, NAVY, 1.4)
d.line(30, BASE - 200 * K, 930, BASE - 200 * K, RED, 1.6, True)
d.text(36, BASE - 200 * K - 8, 'average = 200 ms: not one request took 200 ms', 12, RED, 700)
for rank, lab, xa, ya, anchor in [(50, 'p50 = 100 ms (median)', 475, BASE - 100 * K - 34, 'middle'),
                                  (95, 'p95 = 300 ms', 868, BASE - 300 * K - 12, 'end'),
                                  (99, 'p99 = 1 s', 876, BASE - 1000 * K + 14, 'end')]:
    x = 30 + (rank - 1) * BW + (BW - 1.5) / 2
    top = BASE - times[rank - 1] * K
    d.dot(x, top - 6 if rank != 99 else top - 6, 4.5, NAVY)
    d.text(xa, ya, lab, 12.5, NAVY, 800, anchor)
d.line(475, BASE - 100 * K - 30, 475, BASE - 100 * K - 12, NAVY, 1.2)
d.text(30, 372, 'rank 1', 11, MIST, 600)
d.text(930, 372, 'rank 100', 11, MIST, 600, 'end')
d.text(30, 398, '80 took 100 ms · 15 took 300 ms · 4 took 1 s · 1 took 3.5 s. Total 20,000 ms ÷ 100 = 200 ms average.', 12.5, INK, 600)
d.text(30, 418, 'p50 = the 50th request, p95 = the 95th, p99 = the 99th. The slow end on the right is the tail.', 12, MIST, 600)
d.save(OUT, '09-percentiles.svg')

# 10. the tail at scale
d = D(960, 400, 'The Tail at Scale: one slow server in 100 is rare, one slow page out of many servers is not',
      'Each server: 10 ms usually, 1 s once in 100 times. A page waits for all of its servers (Dean and Barroso, 2013).')
GX0, GX1, GY0, GY1 = 80, 560, 96, 320          # the plot area
d.line(GX0, GY1, GX1, GY1, NAVY, 1.4)
d.line(GX0, GY0, GX0, GY1, NAVY, 1.4)
for v in (0, 20, 40, 60):
    y = GY1 - v / 70 * (GY1 - GY0)
    d.text(GX0 - 8, y + 4, f'{v} %', 11, MIST, 600, 'end')
    if v:
        d.line(GX0, y, GX1, y, LINE, 1, True)
for n in (1, 25, 50, 75, 100):
    x = GX0 + (n - 1) / 99 * (GX1 - GX0)
    d.text(x, GY1 + 18, str(n), 11, MIST, 600, 'middle')
d.text((GX0 + GX1) / 2, GY1 + 38, 'servers the page needs', 11.5, MIST, 700, 'middle')
pts = ' '.join(f'{GX0 + (n - 1) / 99 * (GX1 - GX0):.1f},{GY1 - (1 - 0.99 ** n) * 100 / 70 * (GY1 - GY0):.1f}'
               for n in range(1, 101))
d.raw(f'<polyline points="{pts}" fill="none" stroke="{RED}" stroke-width="2.6"/>')
for n, lab, dx, dy, anc in [(10, '10 servers: 9.6 %', 14, 14, 'start'),
                            (50, '50: 39.5 %', -10, -10, 'end'), (100, '100: 63 %', -10, 0, 'end')]:
    x = GX0 + (n - 1) / 99 * (GX1 - GX0)
    y = GY1 - (1 - 0.99 ** n) * 100 / 70 * (GY1 - GY0)
    d.dot(x, y, 4.5, NAVY)
    d.text(x + dx, y + dy, lab, 11.5, NAVY, 700, anc)
d.text(30, 84, 'pages slower than 1 s', 11.5, MIST, 700)
steps = [('1 server', 'fast 99 times in 100 = 0.99'), ('2 servers', '0.99 × 0.99 = 0.98 both fast'),
         ('100 servers', '0.99^100 = 0.366 all fast')]
for i, (a, b) in enumerate(steps):
    d.card(600, 88 + i * 70, 330, 58, a, [b], ICE2 if i < 2 else RED2, BLUE if i < 2 else RED, mono=True,
           tsize=13, lsize=11.5)
d.text(600, 316, '→ 1 − 0.366 = 63 % of pages wait', 12.5, RED, 800)
d.text(600, 336, 'for at least one slow server.', 12.5, RED, 800)
d.text(30, 380, 'Like a family car before a wedding: it leaves only when the last person is ready. Amazon.com\'s page calls 100+ services.', 12, MIST, 600)
d.save(OUT, '10-tail-at-scale.svg')

# 11. the ladder
d = D(960, 350, 'How far is the data? Measured on this Mac, then scaled so that a RAM read = 1 second')
d.text(30, 86, 'read from', 11.5, MIST, 700)
d.text(220, 86, 'measured (log scale: each grid step is 10 × more)', 11.5, MIST, 700)
d.text(800, 86, 'if RAM = 1 second', 11.5, MIST, 700)
BX0, BX1 = 220, 640
lo, hi = 1, 9                                         # log10 of ns: 10 ns .. 1 s
for e in range(lo, hi + 1):
    x = BX0 + (e - lo) / (hi - lo) * (BX1 - BX0)
    d.line(x, 98, x, 270, LINE, 1, True)
for e, lab in [(1, '10 ns'), (3, '1 µs'), (6, '1 ms'), (9, '1 s')]:
    d.text(BX0 + (e - lo) / (hi - lo) * (BX1 - BX0), 290, lab, 11, MIST, 600, 'middle')
rows = [('RAM', 'working memory', 90, '90 ns', '1 second', ICE2, BLUE, NAVY),
        ('SSD', '4 KB random read', 65e3, '65 µs', '≈ 12 minutes', ICE2, BLUE, NAVY),
        ('AWS Mumbai', 'one round trip', 22.431e6, '22 ms', '≈ 3 days', RED2, RED, RED),
        ('AWS Virginia', 'one round trip', 235.554e6, '236 ms', '≈ 1 month', RED2, RED, RED)]
for i, (a, b, ns, m, sc, f, s, col) in enumerate(rows):
    y = 104 + i * 42
    d.text(30, y + 14, a, 12.5, NAVY, 800)
    d.text(30, y + 30, b, 11, MIST, 600)
    w = (math.log10(ns) - lo) / (hi - lo) * (BX1 - BX0)
    d.box(BX0, y + 4, w, 26, f, s, 6)
    d.text(BX0 + w + 10, y + 22, m, 12.5, col, 800)
    d.chip(800, y + 3, 130, 28, sc, WHITE, s, col, 12, False, 800)
d.text(30, 318, 'SSD ≈ 700 × slower than RAM (65,000 ns ÷ 90 ns = 722). A network round trip is far beyond both.', 12.5, INK, 600)
d.text(30, 338, 'So data needed again and again is copied close, for example into RAM: that is caching.', 12, MIST, 600)
d.save(OUT, '11-latency-ladder.svg')

# 12. what counts as fast
d = D(960, 380, 'How fast is fast enough? Nielsen\'s limits, and this episode\'s own numbers')
AX0, AX1 = 40, 920


def lx(sec):                                      # log axis: 10 ms .. 10 s
    return AX0 + (math.log10(sec) + 2) / 3 * (AX1 - AX0)


bands = [(0.01, 0.1, 'up to 0.1 s: feels instant', ICE2, BLUE, NAVY),
         (0.1, 1, 'up to 1 s: the flow of thought stays', BAND, LINE, NAVY),
         (1, 10, 'up to 10 s: attention stays', WHITE, LINE, MIST)]
for a, b, lab, f, s, col in bands:
    d.box(lx(a), 170, lx(b) - lx(a), 40, f, s, 0)
    d.text((lx(a) + lx(b)) / 2, 195, lab, 12, col, 800, 'middle')
for sec, lab in [(0.01, '10 ms'), (0.1, '100 ms'), (1, '1 s'), (10, '10 s')]:
    d.line(lx(sec), 210, lx(sec), 220, MIST, 1.2)
    d.text(lx(sec), 236, lab, 11, MIST, 600, 'middle' if 0.01 < sec < 10 else ('start' if sec == 0.01 else 'end'))
marks = [(0.022, 'Mumbai ping 22 ms', 92), (0.075, 'new connection, Mumbai 75 ms', 122),
         (0.236, 'Virginia ping 236 ms', 92), (0.715, 'new connection, Virginia 715 ms', 122)]
for sec, lab, y in marks:
    d.line(lx(sec), y + 6, lx(sec), 168, RED, 1.4, True)
    d.dot(lx(sec), 168, 4.5, RED)
    d.text(lx(sec), y, lab, 11.5, RED, 700, 'middle')
d.box(30, 264, 900, 70, WHITE, BLUE)
d.text(48, 290, 'Google, 2009: search results shown 400 ms late, on purpose, to some users.', 12.5, NAVY, 800)
d.text(48, 314, 'Over 6 weeks they searched 0.59 % less a day. Even after the delay was removed: still 0.21 % less (5 weeks).', 12, INK, 600)
d.text(30, 364, 'Limits: Jakob Nielsen, Usability Engineering (1993), NN/g. Experiment: J. Brutlag, "Speed Matters for Google Web Search" (2009).', 11.5, MIST, 600)
d.save(OUT, '12-fast-enough.svg')

# 13. Little's Law
d = D(960, 330, 'Little\'s Law: requests in flight = throughput × latency')
d.chip(250, 76, 460, 36, 'L = λ × W   (in flight = arrivals per time × time each stays)', RED2, RED, RED, 12, True, 800)
cards = [('Chai stall (EXAMPLE)', ['5 people a minute', '× 2 minutes each', ('= about 10 there at once', RED)]),
         ('Interview Q1 (EXAMPLE)', ['500 requests ÷ 10 s = 50 / s', '× 0.2 s each', ('= 10 requests in flight', RED)]),
         ('AWS Mumbai (measured)', ['423-431 requests / s', '× 0.023 s each', ('≈ 10 = the 10 connections', RED)])]
for i, (a, lines) in enumerate(cards):
    d.card(30 + i * 310, 132, 280, 110, a, lines, WHITE, BLUE, mono=True, tsize=13.5, lsize=12)
d.text(30, 276, 'Throughput = arrivals per second. Latency = the time each one stays. In flight = how many are inside right now.', 12.5, INK, 600)
d.text(30, 298, 'It holds for any stable system: a shop, a server, a database connection pool (John Little, 1961).', 12, MIST, 600)
d.save(OUT, '13-littles-law.svg')

# 14. p99 from buckets
d = D(960, 330, 'p99 from bucket counts: add up from the bottom until you pass the 990th request',
      '1,000 requests in buckets of 100 ms (EXAMPLE counts). Monitoring tools keep only such counts, not every request.')
buckets = [('0-99 ms', 950, '950'), ('100-199 ms', 45, '950 + 45 = 995'), ('200 ms and more', 5, '995 + 5 = 1,000')]
d.text(30, 94, 'bucket', 11.5, MIST, 700)
d.text(180, 94, 'requests in it', 11.5, MIST, 700)
d.text(640, 94, 'running total', 11.5, MIST, 700)
for i, (name, n, run) in enumerate(buckets):
    y = 106 + i * 50
    hit = i == 1
    d.text(30, y + 22, name, 12.5, NAVY, 800)
    w = max(n / 950 * 380, 3)
    d.box(180, y + 4, w, 28, RED2 if hit else ICE2, RED if hit else BLUE, 4)
    d.text(180 + w + 10, y + 23, f'{n:,}', 12.5, RED if hit else NAVY, 800)
    d.chip(640, y + 2, 200, 32, run, RED2 if hit else WHITE, RED if hit else LINE, RED if hit else INK, 12, True, 700)
d.text(850, 179, '≥ 990', 12.5, RED, 800)
d.text(30, 282, '99 % of 1,000 = the 990th request. 950 < 990 ≤ 995, so p99 lies in the 100-199 ms bucket.', 12.5, INK, 600)
d.text(30, 304, 'Prometheus histograms and Datadog\'s DDSketch work out percentiles from bucket counts like these.', 12, MIST, 600)
d.save(OUT, '14-p99-from-buckets.svg')

# 15. cutting latency for users in India
d = D(960, 440, 'Server in Virginia, users in India: first cut the distance, then cut the round trips')
d.text(30, 88, '1 · Distance (physics: ≈ 130 ms floor per round trip to Virginia)', 13, NAVY, 800)
d.card(30, 104, 200, 62, 'Users in India', ['Mumbai, Delhi, ...'], ICE2, ICE, mono=False, tsize=13, lsize=11.5)
d.card(730, 104, 200, 62, 'Server in Virginia', ['us-east-1'], WHITE, LINE, mono=False, tsize=13, lsize=11.5)
d.arrow(234, 122, 726, 122, MIST, '≈ 715 ms for a new connection (measured)', dash=True, lcol=MIST)
d.card(270, 150, 210, 56, 'CDN server nearby', ['photos and videos'], RED2, RED, mono=False, tsize=13, lsize=11.5)
d.card(500, 150, 210, 56, 'App copy in AWS Mumbai', ['ap-south-1'], RED2, RED, mono=False, tsize=13, lsize=11.5)
d.text(270, 142, 'move a copy close to the users:', 11.5, RED, 700)
d.path('M232 150 H250 V178 H264', RED, w=1.6)
d.text(30, 196, 'a new connection:', 11.5, MIST, 700)
d.text(30, 214, '≈ 715 → ≈ 75 ms', 12.5, RED, 800)
d.text(30, 254, '2 · Round trips (each one saved to Virginia ≈ 236 ms)', 13, NAVY, 800)
ways = [('Keep connections open', 'no handshakes on the next request', '≈ 715 → ≈ 240 ms'),
        ('TLS 1.3', 'the lock takes 1 round trip', 'TLS 1.2 took 2'),
        ('HTTP/3', 'connect + lock in 1 round trip', 'runs on QUIC'),
        ('Batch requests', '10 small requests → 1 big one', '10 round trips → 1')]
for i, (a, b, c) in enumerate(ways):
    d.card(30 + i * 228, 270, 210, 90, f'{i + 1} · {a}', [b, (c, RED)], WHITE, BLUE, mono=False, tsize=12.5, lsize=11)
d.text(30, 396, 'CDN = Content Delivery Network: servers near the users that keep copies of files. The 715, 75 and 240 ms are measured.', 12, MIST, 600)
d.text(30, 418, 'HTTP/3 = the newest version of HTTP (HyperText Transfer Protocol). TLS = Transport Layer Security.', 12, MIST, 600)
d.save(OUT, '15-cut-latency.svg')

print('diagrams written to', OUT)
