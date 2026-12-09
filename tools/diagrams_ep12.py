"""Draws the Ep 12 (Vertical vs Horizontal Scaling) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep12.py           (writes ep12-scaling/diagrams/*.svg)
       python3 tools/diagrams_ep12.py --cover   (after build_pdf.py: writes Ep 12's cover line and topic chips into
                                                 ep12-scaling/notes.html; the same text is Ep 12's entry in
                                                 build_pdf.py's COVERS, so running it twice changes nothing)
Real: every AWS machine size and On-Demand price (Mumbai, Linux, AWS's price data published 24 Nov 2026, months of
730 hours, ₹93 per US dollar), the Railways' numbers (PIB), the AWS docs lines and Figma's own blog posts.
EXAMPLES: your app on AWS Mumbai, Rahul, his session ID, the cloak-room token 47, the AWSALB value, the token text and the
codes 7f3a / c91e, 4 servers at 90 %, the 40 bookings, the 9:45 AM schedule, seat B3 · 47, and 5 % serial work."""
import html, math, os, re, sys
from svgkit import D, ind, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EP = 'ep12-scaling'

BLURB = ('One big server or many small ones? Load and throughput, scaling up on real AWS machines and prices, its three '
         'problems, scaling out behind a load balancer, sessions and the login problem, stateless servers with Redis, '
         'sticky sessions and signed JWTs, auto scaling and draining, and why the database is the hard part. '
         'With real numbers, diagrams, code and interview questions.')
CHIPS = ['load', 'throughput', 'scale up', 'vCPU', 'single point of failure', 'scale out', 'load balancer', 'session',
         'stateless', 'Redis', 'sticky sessions', 'JWT', 'auto scaling', 'draining', 'sharding', 'interview questions']

if '--cover' in sys.argv:
    p = os.path.join(ROOT, EP, 'notes.html')
    page = open(p, encoding='utf-8').read()
    assert '<section class="cover">' in page, 'run build_pdf.py first'
    cover, rest = page.split('</section>', 1)
    cover = re.sub(r'(</h1>\n)<p>.*?</p>', lambda m: m.group(1) + f'<p>{html.escape(BLURB)}</p>', cover, count=1,
                   flags=re.S)
    cover = re.sub(r'<div class="chips">.*?</div>',
                   '<div class="chips">' + ''.join(f'<span>{html.escape(c)}</span>' for c in CHIPS) + '</div>',
                   cover, count=1, flags=re.S)
    open(p, 'w', encoding='utf-8').write(cover + '</section>' + rest)
    print('cover written into', p)
    sys.exit(0)

OUT = os.path.join(ROOT, EP, 'diagrams')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.svg'):
        os.remove(os.path.join(OUT, f))

INR, HOURS = 93, 730                                  # ₹ per US dollar (28 Nov 2026); hours in AWS's month
LADDER = [('m7i.large', 2, 8, 0.10605), ('m7i.xlarge', 4, 16, 0.21210), ('m7i.2xlarge', 8, 32, 0.42420),
          ('m7i.4xlarge', 16, 64, 0.84840), ('m7i.8xlarge', 32, 128, 1.69680), ('m7i.12xlarge', 48, 192, 2.54520),
          ('m7i.16xlarge', 64, 256, 3.39360), ('m7i.24xlarge', 96, 384, 5.09040), ('m7i.48xlarge', 192, 768, 10.18080)]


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

# 1. load and throughput
d = D(960, 340, 'Load and throughput: the Railways\' own numbers for the reservation system',
      'PIB, Ministry of Railways, 29 Jun 2025. The reservation system = PRS, the Passenger Reservation System.')
K = 700 / 150000                                   # px per ticket a minute
d.text(30, 98, 'Old reservation system: capacity', 12.5, NAVY, 800)
d.box(30, 108, 32000 * K, 30, ICE2, BLUE, 6)
d.runs(30 + 32000 * K + 12, 129, [('32,000 tickets a minute', NAVY, 800), ('   (at most)', MIST, 600)], 13)
d.text(30, 166, 'New reservation system (trains move to it in phases from Aug 2026)', 12.5, NAVY, 800)
d.box(30, 176, 150000 * K, 30, RED2, RED, 6)
d.text(30 + 150000 * K - 12, 197, 'over 1.5 lakh tickets a minute ≈ 5x', 13, RED, 800, 'end')
flow(d, 30, 228, [('32,000 a minute', *W), ('÷ 60 seconds', *W), ('≈ 533 a second', *R)])
d.text(520, 249, '← throughput: work finished per second', 12.5, RED, 700)
d.text(30, 296, 'Load = how much work arrives at once. Throughput = how much work is finished per second.', 12.5, INK, 600)
d.text(30, 318, 'Tatkal is the peak (PIB Research, 6 Aug 2026). 1.5 lakh ÷ 32,000 ≈ 4.7: PIB says "roughly five times".', 12, MIST, 600)
d.save(OUT, '01-load-and-throughput.svg')

# 2. two ways to scale
d = D(960, 380, 'The line at the counter grows: a faster clerk, or more counters')
d.box(30, 76, 435, 200, WHITE, LINE, 10)
d.box(495, 76, 435, 200, WHITE, LINE, 10)
d.text(48, 102, 'VERTICAL · SCALE UP', 13, NAVY, 800)
d.text(513, 102, 'HORIZONTAL · SCALE OUT', 13, RED, 800)
d.card(48, 124, 150, 84, 'Counter 1', ['a faster clerk', 'a bigger desk'], ICE2, BLUE, mono=False, tsize=13, lsize=11.5)
d.arrow(352, 166, 206, 166, MIST, w=1.4)
people(d, 230, 186, 15, 14)
d.text(48, 252, 'the same counter, made bigger', 12, MIST, 600)
for i in range(6):
    x = 513 + i * 68
    new = i > 0
    d.chip(x, 124, 58, 40, str(i + 1), RED2 if new else ICE2, RED if new else BLUE, RED if new else NAVY, 13, False, 800)
    people(d, x + 15, 186, 3, 14)
d.text(513, 222, 'counter 1 + 5 new counters: the line splits', 12, RED, 700)
d.text(513, 252, 'more counters side by side', 12, MIST, 600)
d.chip(30, 292, 435, 32, 'vertical = the same machine, but bigger', ICE2, BLUE, NAVY, 12, True, 700)
d.chip(495, 292, 435, 32, 'horizontal = more machines', RED2, RED, RED, 12, True, 700)
d.text(30, 356, 'Scaling = making a system bigger as its load grows. The counter is a server, the clerk its processor (section 2).', 12, MIST, 600)
d.save(OUT, '02-two-ways-to-scale.svg')

# 3. one server
d = D(960, 420, 'One rented server: an m7i.large in AWS Mumbai',
      'Your app running on it is an EXAMPLE; the size and the price are AWS\'s own (Mumbai, Linux, On-Demand, 24 Nov 2026).')
d.card(30, 96, 160, 64, 'Your phone', ['tap: Book Now'], ICE2, ICE, mono=False, tsize=13, lsize=11.5)
d.arrow(194, 114, 394, 114, BLUE, 'request: "book this ticket"', lcol=BLUE)
d.arrow(394, 146, 196, 146, NAVY, 'answer: "ticket booked"', lcol=NAVY, ldy=18)
d.box(400, 84, 530, 196, ICE2, BLUE, 12)
d.text(418, 108, 'Server: m7i.large · ap-south-1 (Mumbai)', 13, NAVY, 800)
for r in range(3):
    for c in range(8):
        mine = r == 0 and c < 2
        d.box(418 + c * 26, 122 + r * 20, 22, 16, RED if mine else WHITE, RED if mine else LINE, 3, 1)
d.text(418, 204, 'one big real CPU: your 2 parts = 2 vCPUs', 12, RED, 700)
d.text(418, 224, 'vCPU = virtual CPU: one thread of a real core,', 11.5, INK, 600)
d.text(418, 242, 'not a chip of its own', 11.5, INK, 600)
d.card(700, 122, 210, 72, 'RAM: 8 GiB', ['the clerk\'s desk:', 'the work in hand'], WHITE, BLUE, mono=False, tsize=13,
       lsize=11.5)
d.text(700, 224, '2 vCPUs = 2 clerks who can do', 11.5, INK, 600)
d.text(700, 242, '2 jobs at the same time', 11.5, INK, 600)
d.text(30, 198, 'CPU = Central Processing Unit:', 12, NAVY, 800)
d.text(30, 216, 'does the real work (the clerk)', 12, INK, 600)
d.text(30, 244, 'RAM = Random Access Memory:', 12, NAVY, 800)
d.text(30, 262, 'the working memory (the desk)', 12, INK, 600)
d.text(30, 308, 'The rent', 12.5, NAVY, 800)
flow(d, 30, 320, [('$0.10605 an hour', *W), ('× ₹93', *W), ('≈ ₹10 an hour', *B), ('× 730 hours', *W),
                  ('≈ ₹7,200 a month', *R)], gap=30)
d.text(30, 380, 'AWS lists memory in GiB (gibibytes): 8 GiB ≈ 8.6 GB. 730 hours = AWS\'s month. ₹93 per US dollar (28 Nov 2026).', 12, MIST, 600)
d.text(30, 400, 'AWS = Amazon Web Services: it rents out servers that sit in its data centers, buildings full of servers.', 12, MIST, 600)
d.save(OUT, '03-one-server.svg')

# 4. the size ladder
d = D(960, 420, 'Scale up: the m7i sizes, one step at a time, up to 96x the small one',
      'AWS price data for Mumbai, Linux, On-Demand (published 24 Nov 2026). Months of 730 hours, ₹93 per US dollar.')
d.text(30, 94, 'size', 11.5, MIST, 700)
d.text(190, 94, 'vCPUs (bar to scale)', 11.5, MIST, 700)
d.text(610, 94, 'memory', 11.5, MIST, 700)
d.text(790, 94, '$ an hour', 11.5, MIST, 700, 'end')
d.text(930, 94, '₹ a month', 11.5, MIST, 700, 'end')
KV = 330 / 192
for i, (name, v, mem, usd) in enumerate(LADDER):
    y = 104 + i * 28
    top = i in (0, 8)
    col = RED if i == 8 else NAVY
    if i % 2:
        d.box(24, y, 912, 26, BAND, BAND, 4, 0)
    d.text(30, y + 18, name, 12, col, 800 if top else 600, mono=True)
    d.box(190, y + 6, max(v * KV, 3), 14, RED2 if i == 8 else ICE2, RED if i == 8 else BLUE, 3, 1)
    d.text(190 + max(v * KV, 3) + 8, y + 18, f'{v}', 12, col, 800)
    d.text(610, y + 18, f'{mem} GiB', 12, INK, 600, mono=True)
    d.text(790, y + 18, f'${usd:.5f}'.rstrip('0'), 12, INK, 600, 'end', mono=True)
    d.text(930, y + 18, '₹' + ind(round(usd * HOURS * INR)), 12, col, 800 if top else 600, 'end', mono=True)
d.text(30, 376, 'm7i.48xlarge: 192 vCPUs and 768 GiB = 96 × m7i.large, and $10.1808 an hour = exactly 96 × $0.10605.', 12.5, INK, 600)
d.text(30, 398, '₹6,91,175 a month ≈ ₹6.9 lakh (the video rounds it to about ₹7 lakh). Same code, just a bigger machine.', 12, MIST, 600)
d.save(OUT, '04-size-ladder.svg')

# 5. one ticket printer (Amdahl)
d = D(960, 420, '96x the size is not 96x the work: inside one machine, some parts are shared')
d.text(36, 90, 'one counter, 192 clerks', 12.5, NAVY, 800)
d.box(36, 100, 216, 166, ICE2, BLUE, 8)
for k in range(192):
    d.dot(48 + (k % 16) * 12.8, 112 + (k // 16) * 12.8, 3.2, NAVY)
for yy in (130, 183, 236):
    d.arrow(256, yy, 300, 184, MIST, w=1.2)
people(d, 312, 184, 3, 11, RED)
d.card(350, 158, 100, 52, 'printer', ['only one'], RED2, RED, mono=False, tsize=13, lsize=11)
d.text(36, 290, 'The clerks wait in the printer\'s line.', 12, INK, 600)
d.text(36, 308, 'In a server: memory, disk and locks', 12, MIST, 600)
d.text(36, 326, 'are shared by all its vCPUs.', 12, MIST, 600)
GX0, GX1, GY0, GY1 = 540, 910, 96, 300
d.line(GX0, GY1, GX1, GY1, NAVY, 1.4)
d.line(GX0, GY0, GX0, GY1, NAVY, 1.4)
for v in (0, 32, 64, 96):
    y = GY1 - v / 96 * (GY1 - GY0)
    d.text(GX0 - 8, y + 4, f'{v}x', 11, MIST, 600, 'end')
    if v:
        d.line(GX0, y, GX1, y, LINE, 1, True)
for n in (2, 48, 96, 144, 192):
    d.text(GX0 + (n - 2) / 190 * (GX1 - GX0), GY1 + 18, str(n), 11, MIST, 600, 'middle')
d.text((GX0 + GX1) / 2, GY1 + 36, 'vCPUs', 11.5, MIST, 700, 'middle')
d.text(GX0 - 30, 84, 'work done, × m7i.large', 11.5, MIST, 700)


def amdahl(n, p=0.95):
    return 1 / ((1 - p) + p / n)


pi = ' '.join(f'{GX0 + (n - 2) / 190 * (GX1 - GX0):.1f},{GY1 - (n / 2) / 96 * (GY1 - GY0):.1f}' for n in range(2, 193))
pa = ' '.join(f'{GX0 + (n - 2) / 190 * (GX1 - GX0):.1f},{GY1 - (amdahl(n) / amdahl(2)) / 96 * (GY1 - GY0):.1f}'
              for n in range(2, 193))
d.raw(f'<polyline points="{pi}" fill="none" stroke="{BLUE}" stroke-width="2" stroke-dasharray="6 5"/>')
d.raw(f'<polyline points="{pa}" fill="none" stroke="{RED}" stroke-width="2.6"/>')
d.text(GX1 - 120, GY0 + 22, 'if nothing were shared: 96x', 11.5, BLUE, 700, 'end')
r = amdahl(192) / amdahl(2)
d.dot(GX1, GY1 - r / 96 * (GY1 - GY0), 4.5, RED)
d.text(GX1 - 6, GY1 - r / 96 * (GY1 - GY0) - 12, f'5 % shared work: ≈ {r:.1f}x', 11.5, RED, 800, 'end')
d.text(30, 376, 'Amdahl\'s law (1967): if part of the work has to go one at a time, more processors help less and less.', 12.5, INK, 600)
d.text(30, 398, 'EXAMPLE curve: 5 % of the work goes one at a time. Real apps differ; the shape does not.', 12, MIST, 600)
d.save(OUT, '05-one-printer.svg')

# 6. three problems of scaling up
d = D(960, 430, 'Scale up is the easiest way (same code), but it has three problems')
for i, (head, col) in enumerate([('1 · Downtime', RED), ('2 · A ceiling', RED), ('3 · Single point of failure', RED)]):
    x = 30 + i * 306
    d.box(x, 72, 288, 270, WHITE, LINE, 10)
    d.text(x + 16, 98, head, 13.5, col, 800)
# 1 downtime
for k, t in enumerate(['stop the server', 'change its type', 'start it again']):
    d.chip(46, 114 + k * 44, 200, 30, t, BAND if k != 1 else RED2, LINE if k != 1 else RED, NAVY, 12, True, 700)
    if k < 2:
        d.arrow(146, 146 + k * 44, 146, 156 + k * 44, MIST, w=1.4)
d.text(46, 258, 'the app is down: a few minutes', 12, RED, 700)
d.text(46, 284, 'So the big machine stays on all day,', 11.5, INK, 600)
d.text(46, 302, 'even for a few minutes of rush, and is', 11.5, INK, 600)
d.text(46, 320, 'paid every hour, busy or idle.', 11.5, INK, 600)
# 2 the ceiling
x2 = 352
d.text(x2, 128, 'm7i.48xlarge', 11.5, NAVY, 700, mono=True)
d.box(x2, 136, 192 / 1920 * 250, 20, ICE2, BLUE, 3)
d.text(x2 + 192 / 1920 * 250 + 8, 151, '192 vCPUs', 12, NAVY, 800)
d.text(x2, 184, 'u7inh-32tb.480xlarge', 11.5, RED, 700, mono=True)
d.box(x2, 192, 250, 20, RED2, RED, 3)
d.text(x2 + 242, 207, '1,920 vCPUs', 12, RED, 800, 'end')
d.line(x2 + 254, 120, x2 + 254, 226, RED, 3)
d.text(x2, 248, 'the biggest machine AWS lists:', 12, INK, 600)
d.text(x2, 266, 'nothing above it (32 TiB of memory)', 12, INK, 600)
d.text(x2, 296, 'sold only on a 3-year plan,', 11.5, MIST, 600)
d.text(x2, 314, 'in US East and US West', 11.5, MIST, 600)
# 3 SPOF
x3 = 658
d.card(x3 + 54, 116, 150, 60, 'one server', ['crashed'], RED2, RED, mono=False, tsize=13, lsize=11.5)
d.dot(x3 + 204, 116, 12, RED)
d.text(x3 + 204, 121, '✗', 13, WHITE, 800, 'middle')
d.arrow(x3 + 129, 180, x3 + 129, 206, RED, w=1.6)
d.chip(x3 + 34, 212, 190, 30, 'the whole site is down', RED2, RED, RED, 12, True, 700)
d.text(x3, 270, 'Everything is on one machine.', 12, INK, 600)
d.text(x3, 288, 'SPOF = single point of failure:', 12, NAVY, 800)
d.text(x3, 306, 'one part whose loss stops it all.', 12, INK, 600)
d.text(30, 376, 'AWS: "You must stop your instance before you can change its instance type." (EC2 User Guide)', 12.5, INK, 600)
d.text(30, 398, 'On-Demand machines are billed per hour from start to stop, whether they do work or sit idle.', 12, MIST, 600)
d.save(OUT, '06-three-problems.svg')

# 7. scale out
d = D(960, 450, 'Scale out: ten copies of the small machine, with a load balancer in front')
d.chip(405, 66, 150, 30, 'requests', BAND, LINE, NAVY, 12, True, 700)
d.arrow(480, 98, 480, 124, BLUE, w=1.8)
d.card(380, 128, 200, 56, 'Load balancer', ['AWS ALB or Nginx'], ICE2, BLUE, mono=False, tsize=13, lsize=11)
for i in range(10):
    x = 52 + i * 86
    down = i == 3
    d.arrow(480, 186, x + 38, 238, RED if down else BLUE, w=1.2, dash=down)
    d.chip(x, 242, 76, 30, 'down' if down else 'm7i.large', RED2 if down else WHITE, RED if down else BLUE,
           RED if down else NAVY, 10.5, True, 700)
d.text(480, 292, 'each server: 2 vCPUs · one is down, the other nine keep serving', 12, MIST, 700, 'middle')
cards = [('Ten copies', ['10 × 2 vCPUs = 20 vCPUs', '10 × $77.42 = $774', ('≈ ₹72,000 a month', RED)], True),
         ('96 copies', ['96 × 2 = 192 vCPUs', '96 × $0.10605 = $10.1808/h', ('= one m7i.48xlarge\'s price', RED)], True),
         ('What you gain', ['one down: the rest keep going', 'add copies without a stop', ('no single machine\'s ceiling', RED)],
          False)]
for i, (a, lines, mono) in enumerate(cards):
    d.card(30 + i * 306, 308, 288, 96, a, lines, WHITE, BLUE, mono=mono, tsize=13, lsize=11.5)
d.text(30, 430, 'Load balancer = it takes every request and sends it to one of the servers, like DMart\'s staff member at the head of the line.', 12, MIST, 600)
d.save(OUT, '07-scale-out.svg')

# 8. session ID like a cloak-room token
d = D(960, 380, 'A session ID works like a cloak-room token',
      'Station cloak room: token 47 is an EXAMPLE. Your app: Rahul and his session ID 8f3a…c21 are EXAMPLES.')
d.text(30, 96, 'Cloak room', 12.5, NAVY, 800)
flow(d, 30, 106, [('hand in a bag', *W), ('you get token 47', *B), ('register: 47 = your bag', *W)])
flow(d, 30, 148, [('show token 47', *W), ('look in the register', *W), ('your bag', *B)])
d.text(30, 210, 'Your app', 12.5, NAVY, 800)
flow(d, 30, 220, [('login: rahul', *W), ('Set-Cookie: sessionid=8f3a…c21', *B), ('list: 8f3a…c21 = rahul', *W)])
flow(d, 30, 262, [('Cookie: sessionid=8f3a…c21', *B), ('look in the list', *W), ('this is Rahul', *R)])
d.text(30, 326, 'Session = the whole logged-in time, login to logout. Cookie = a small note the phone sends with every request.', 12.5, INK, 600)
d.text(30, 348, 'The list is in this one server\'s memory: that is the catch (next diagram). ID = identifier.', 12, MIST, 600)
d.save(OUT, '08-session-id.svg')

# 9. the login problem
d = D(960, 450, 'The login problem: the session is in Server 1\'s memory, the next request lands on Server 2',
      'Rahul, the times and the session ID are EXAMPLES. "please login again" is our own mock screen, not IRCTC\'s.')
d.card(30, 160, 150, 70, 'Rahul\'s phone', ['EXAMPLE'], ICE2, ICE, mono=False, tsize=13, lsize=11)
d.arrow(184, 195, 256, 195, MIST, w=1.6)
d.card(260, 160, 150, 70, 'Load balancer', ['requests in turn'], WHITE, BLUE, mono=False, tsize=13, lsize=11)
d.box(500, 84, 250, 110, WHITE, BLUE, 10)
d.text(518, 108, 'Server 1', 13, NAVY, 800)
d.chip(518, 120, 214, 30, '8f3a…c21 | rahul', ICE2, BLUE, NAVY, 12, True, 700)
d.text(518, 176, 'row written at login', 11.5, MIST, 600)
d.box(500, 220, 250, 110, WHITE, RED, 10)
d.text(518, 244, 'Server 2', 13, NAVY, 800)
d.chip(518, 256, 214, 30, 'no such row', RED2, RED, RED, 12, True, 700)
d.text(518, 312, 'it does not know this ID', 11.5, MIST, 600)
d.arrow(412, 180, 496, 140, BLUE, w=1.6)
d.text(446, 120, '9:58 AM', 11.5, BLUE, 700, 'middle')
d.text(446, 136, 'login', 11.5, BLUE, 700, 'middle')
d.arrow(412, 212, 496, 270, RED, w=1.6)
d.text(424, 266, '10:00', 11.5, RED, 700, 'end')
d.text(424, 282, 'Book Now', 11.5, RED, 700, 'end')
d.arrow(754, 275, 784, 275, RED, w=1.6)
d.chip(788, 258, 142, 34, 'please login again', RED2, RED, RED, 11, True, 800)
d.text(859, 316, 'Tatkal seats gone', 11.5, RED, 700, 'middle')
for k in range(4):
    ok = k % 2 == 0
    d.chip(30 + k * 150, 352, 138, 28, f'request {k + 1} → S{1 if ok else 2} ' + ('✓' if ok else '✗'),
           WHITE if ok else RED2, BLUE if ok else RED, NAVY if ok else RED, 11, True, 700)
d.text(640, 371, 'in turn (round robin)', 11.5, MIST, 700)
d.text(30, 410, 'With 2 servers, 1 request in 2 lands where there is no row; with 10 servers, 9 in 10.', 12.5, INK, 600)
d.text(30, 432, 'Stateful = the user\'s data (state) lives inside one server. To scale out, servers must be stateless.', 12, MIST, 600)
d.save(OUT, '09-login-problem.svg')

# 10. Redis shared store
d = D(960, 400, 'Way 1: keep the sessions in a shared store, Redis, that every server can read',
      'Redis = REmote DIctionary Server: a database (software that saves data) that keeps all its data in RAM, so it is fast.')
d.card(30, 96, 170, 56, 'Server 1', ['login'], WHITE, BLUE, mono=False, tsize=13, lsize=11)
d.card(30, 214, 170, 56, 'Server 2', ['Book Now'], WHITE, BLUE, mono=False, tsize=13, lsize=11)
d.card(380, 120, 230, 120, 'Redis', ['8f3a…c21 → rahul', ('one store for all servers', MIST)], ICE2, BLUE, tsize=14,
       lsize=12)
d.arrow(204, 124, 376, 150, BLUE, w=1.6)
d.text(214, 118, 'writes the session', 11.5, BLUE, 700)
d.arrow(204, 228, 376, 200, NAVY, w=1.6)
d.text(214, 200, 'asks "whose ID?"', 11.5, NAVY, 700)
d.arrow(376, 226, 206, 258, RED, w=1.6)
d.text(290, 274, 'answer: "rahul" ✓', 11.5, RED, 700, 'middle')
d.card(720, 120, 210, 120, 'Redis copy', ['another machine', 'kept in step', ('takes over on failure', RED)],
       WHITE, LINE, mono=False, tsize=13.5, lsize=11.5, dash=True)
d.arrow(614, 180, 716, 180, MIST, 'copies', w=1.6)
d.text(30, 330, 'Servers keep nothing about users, so any request can go to any server: the servers are stateless.', 12.5, INK, 600)
d.text(30, 352, 'One Redis for every session would log everyone out if it went down, so a copy waits on another machine.', 12, MIST, 600)
d.text(30, 372, 'Redis Sentinel: "automatic failover", a replica is promoted to master.', 12, MIST, 600)
d.save(OUT, '10-redis-shared-store.svg')

# 11. sticky sessions
d = D(960, 410, 'Way 2: sticky sessions: the load balancer sends Rahul back to the same server every time',
      'The AWSALB cookie\'s value is an EXAMPLE. ALB = Application Load Balancer (AWS).')
d.card(30, 150, 170, 70, 'Rahul\'s phone', ['keeps AWSALB=…'], ICE2, ICE, mono=False, tsize=13, lsize=11)
d.card(300, 150, 170, 70, 'Load balancer', ['reads AWSALB'], WHITE, BLUE, mono=False, tsize=13, lsize=11)
d.arrow(204, 176, 296, 176, BLUE, w=1.6)
d.arrow(296, 202, 204, 202, NAVY, w=1.6)
d.text(250, 238, 'first answer:', 11, NAVY, 700, 'middle')
d.text(250, 254, 'Set-Cookie AWSALB', 11, NAVY, 700, 'middle', mono=True)
for k, (t, f, s, col) in enumerate([('Server 1', ICE2, BLUE, NAVY), ('Server 2', WHITE, LINE, MIST),
                                    ('Server 3', WHITE, LINE, MIST)]):
    y = 86 + k * 80
    d.card(560, y, 160, 56, t, ['rahul\'s session' if k == 0 else 'not used for Rahul'], f, s, tcol=col, mono=False,
           tsize=13, lsize=11)
    d.arrow(474, 185, 556, y + 28, BLUE if k == 0 else LINE, w=2.4 if k == 0 else 1.2, dash=k > 0)
d.card(760, 86, 170, 76, 'If Server 1 dies', ['its users are', ('logged out', RED)], RED2, RED, tcol=RED, mono=False,
       tsize=13, lsize=11.5)
d.arrow(756, 114, 724, 114, RED, w=1.4)
d.text(30, 330, 'AWS: the ALB "generates a cookie named AWSALB" that encodes the chosen server, encrypted; also called session affinity.', 12, INK, 600)
d.text(30, 352, 'User stuck to one server = sticky. The server is still stateful: the session lives only in its memory.', 12, MIST, 600)
d.text(30, 374, 'Like a cloak room that always sends you back to the counter that has your bag.', 12, MIST, 600)
d.save(OUT, '11-sticky-sessions.svg')

# 12. JWT and its signature
d = D(960, 500, 'Way 3: a signed token (JWT): any server can check it, nobody without the key can forge it',
      'EXAMPLE codes: 7f3a and c91e stand in for the real HS256 signature, which is 43 characters long.')
d.text(30, 96, 'At login: the server signs the token\'s text', 12.5, NAVY, 800)
x = flow(d, 30, 106, [('user: rahul', *W), ('+ secret key', *W), ('formula', *W), ('7f3a', *B)])
d.arrow(x + 4, 122, x + 28, 122, MIST, w=1.6)
d.chip(x + 32, 106, mono_w('user: rahul . 7f3a', 12), 32, 'user: rahul . 7f3a', ICE2, BLUE, NAVY, 12, True, 800)
d.text(30, 172, 'Every request: any server runs the same formula again and compares', 12.5, NAVY, 800)
x = flow(d, 30, 182, [('user: rahul', *W), ('+ key', *W), ('7f3a', *B)])
d.text(x + 16, 203, '= 7f3a at the end of the token: match ✓ request OK', 12.5, NAVY, 800)
d.text(30, 248, 'Rahul edits the text to priya', 12.5, RED, 800)
x = flow(d, 30, 258, [('user: priya', *R), ('+ key', *W), ('c91e', *R)])
d.text(x + 16, 279, '≠ 7f3a at the end of the token: no match ✗ rejected', 12.5, RED, 800)
d.text(30, 324, 'And Rahul cannot make the right code for priya: he does not have the key.', 12, INK, 600)
d.text(30, 362, 'The real format: JWT = JSON Web Token (JSON = JavaScript Object Notation)', 12.5, NAVY, 800)
flow(d, 30, 372, [('header', *W), ('payload: {"user": "rahul"}', *B), ('signature', *R)], gap=30)
d.text(30, 436, 'The text is readable by anyone: the signature catches a change, it hides nothing. Never put a password in a token.', 12.5, RED, 700)
d.text(30, 458, 'Secret key = a long password only the servers know. HS256 = HMAC with SHA-256 (jwt.io, RFC 7519).', 12, MIST, 600)
d.text(30, 478, 'Like a ₹500 note: the shopkeeper checks its security marks by eye, without phoning a bank.', 12, MIST, 600)
d.save(OUT, '12-jwt-signature.svg')

# 13. auto scaling: target tracking
d = D(960, 420, 'Target tracking: AWS adds servers until the average CPU is back near the target',
      'Target: average CPU 50 % (the example in AWS\'s own docs). Four servers at 90 % is an EXAMPLE.')
BASE, HMAX = 300, 170


def gauges(x0, n, pct, step, col, fill):
    for k in range(n):
        x = x0 + k * step
        d.box(x, BASE - HMAX, step - 10, HMAX, WHITE, LINE, 4, 1)
        d.box(x, BASE - pct / 100 * HMAX, step - 10, pct / 100 * HMAX, fill, col, 4, 1.2)
        d.text(x + (step - 10) / 2, BASE + 16, f'{pct} %', 10.5, col, 700, 'middle')


gauges(30, 4, 90, 56, RED, RED2)
gauges(662, 8, 45, 34, BLUE, ICE2)
for x0, x1 in ((30, 244), (662, 924)):
    d.line(x0 - 4, BASE - 0.5 * HMAX, x1 + 4, BASE - 0.5 * HMAX, NAVY, 1.4, True)
d.text(30, 118, 'before: 4 servers', 12.5, RED, 800)
d.text(662, 118, 'after: 8 servers', 12.5, NAVY, 800)
d.text(250, BASE - 0.5 * HMAX + 4, 'target 50 %', 11, NAVY, 700)
for k, (t, c) in enumerate([('4 × 90 = 360', W), ('360 ÷ 50 = 7.2', W), ('no part-servers: round up', W),
                            ('8 servers', R)]):
    d.chip(352, 112 + k * 46, 240, 32, t, *c, 12, True, 700)
    if k < 3:
        d.arrow(472, 146 + k * 46, 472, 156 + k * 46, MIST, w=1.4)
d.text(662, 342, '360 ÷ 8 = 45 % each', 12, NAVY, 700)
d.text(30, 376, 'AWS: "Because it is not possible to add 1.5 instances, we round up." When the rush ends, it removes servers again.', 12, INK, 600)
d.text(30, 398, 'Auto scaling = servers added or removed by load, automatically. Stateless servers make it safe: no login is lost.', 12, MIST, 600)
d.save(OUT, '13-auto-scaling.svg')

# 14. draining
d = D(960, 400, 'Draining: before a server is removed, it gets no new requests and finishes the running ones')
d.card(30, 160, 150, 64, 'Load balancer', ['list of servers'], ICE2, BLUE, mono=False, tsize=13, lsize=11)
for k, (t, lines, f, s) in enumerate([('Server 1', ['new requests ✓'], WHITE, BLUE),
                                      ('Server 2', ['new requests ✓'], WHITE, BLUE),
                                      ('Server 3: draining', ['40 bookings finishing (EXAMPLE)'], RED2, RED)]):
    y = 76 + k * 82
    d.card(360, y, 250, 60, t, lines, f, s, tcol=RED if k == 2 else NAVY, mono=False, tsize=13, lsize=11, dash=k == 2)
    d.arrow(184, 192, 356, y + 30, RED if k == 2 else BLUE, w=1.6, dash=k == 2)
d.text(226, 252, 'no new requests ✗', 11.5, RED, 700, 'middle')
steps = [('1 · off the load balancer\'s list', B), ('2 · running requests finish', B), ('3 · then it is removed', R)]
for k, (t, c) in enumerate(steps):
    d.chip(660, 84 + k * 62, 270, 36, t, *c, 12, False, 700)
    if k < 2:
        d.arrow(795, 122 + k * 62, 795, 144 + k * 62, MIST, w=1.4)
d.text(660, 272, 'step 2 waits up to 300 s by default', 11.5, MIST, 700)
d.text(30, 336, 'Like a DMart cashier\'s Counter Closed board: no new customers, but the line already there is billed.', 12.5, INK, 600)
d.text(30, 358, 'AWS: the ALB target group\'s deregistration delay is 300 s by default. A server stopped at once would cut', 12, MIST, 600)
d.text(30, 378, 'its 40 payments mid-way (EXAMPLE).', 12, MIST, 600)
d.save(OUT, '14-draining.svg')

# 15. scheduled scaling
d = D(960, 380, 'Scheduled scaling: for a rush you know is coming, add servers before it starts',
      'The 9:45 AM schedule and the 8 servers are EXAMPLES. New servers need minutes to be ready (AWS suggests a 300 s warm-up).')
AX0, AX1 = 60, 900


def tx(minute):                                   # minutes after 9:30 AM
    return AX0 + minute / 45 * (AX1 - AX0)


for m, lab in [(0, '9:30'), (15, '9:45'), (30, '10:00'), (45, '10:15')]:
    d.line(tx(m), 96, tx(m), 278, LINE, 1, True)
    d.text(tx(m), 296, lab + ' AM', 11, MIST, 600, 'middle')
d.line(tx(30), 96, tx(30), 278, RED, 2)
d.text(tx(30) + 8, 108, 'Tatkal opens', 12, RED, 800)
d.text(30, 136, 'With a schedule', 12.5, NAVY, 800)
d.box(tx(15), 146, tx(20) - tx(15), 30, BAND, BLUE, 4)
d.text(tx(15) - 8, 166, '9:45: 8 servers start', 11.5, NAVY, 700, 'end')
d.text(tx(17.5), 166, 'warm-up', 11, NAVY, 700, 'middle')
d.box(tx(20), 146, tx(45) - tx(20), 30, ICE2, BLUE, 4)
d.text(tx(37.5), 166, '8 servers ready before 10:00 ✓', 12, NAVY, 800, 'middle')
d.text(30, 214, 'Target tracking only', 12.5, RED, 800)
d.box(tx(30), 224, tx(35) - tx(30), 30, RED2, RED, 4)
d.text(tx(32.5), 244, 'warm-up', 11.5, RED, 700, 'middle')
d.box(tx(35), 224, tx(45) - tx(35), 30, ICE2, BLUE, 4)
d.text(tx(30) - 8, 244, 'CPU jumps at 10:00, servers start', 11.5, RED, 700, 'end')
d.text(tx(40), 244, 'ready, minutes late', 11.5, NAVY, 700, 'middle')
d.text(30, 334, 'AWS: scheduled scaling is for "predictable load changes". Target tracking still handles the surprises.', 12.5, INK, 600)
d.text(30, 356, 'Predictive scaling (Beyond the video, section 8) learns daily or weekly patterns and does this by itself.', 12, MIST, 600)
d.save(OUT, '15-scheduled-scaling.svg')

# 16. the database is the hard part
d = D(960, 548, 'The hard part is the database: Figma\'s path from one database to many')
for i in range(6):
    x = 30 + i * 62
    d.chip(x, 76, 54, 28, 'app', WHITE, BLUE, NAVY, 11.5, True, 700)
    d.arrow(x + 27, 106, 150 + i * 32, 166, MIST, w=1)
d.card(120, 170, 220, 64, 'one database', ['seats · bookings (EXAMPLE)'], RED2, RED, tcol=RED, mono=False, tsize=13.5,
       lsize=11.5)
d.text(440, 92, 'App servers: stateless, so adding or removing them is easy.', 12.5, BLUE, 800)
d.text(440, 132, 'The database: keeping data is its whole job.', 12.5, RED, 800)
d.text(440, 156, 'Put the data on many machines, and every copy', 12, INK, 600)
d.text(440, 174, 'must agree: seat B3 · 47 (EXAMPLE) must never', 12, INK, 600)
d.text(440, 192, 'be sold to two people at once.', 12, INK, 600)
d.text(440, 226, 'So: start the database on one big machine.', 12, NAVY, 700)
d.text(30, 282, 'Figma (a design app that runs in the browser), from its own engineering blog:', 12.5, NAVY, 800)
rows = [('2020', 'one Postgres database (on Amazon RDS) held most data; CPU above 65 % at peak traffic'),
        ('≈ 3x a year', 'database traffic grew about 3x a year: 65 % × 3 = 195 %, past 100 % within a year'),
        ('first', 'the largest machine then: r5.12xlarge → r5.24xlarge (48 → 96 vCPUs)'),
        ('by 2022', 'about a dozen databases, each holding its own group of tables'),
        ('Sep 2023', 'the first table split across many databases (horizontal sharding)')]
for i, (a, b) in enumerate(rows):
    y = 296 + i * 36
    d.chip(30, y, 120, 28, a, RED2 if i == 0 else ICE2, RED if i == 0 else BLUE, RED if i == 0 else NAVY, 11.5, True, 700)
    d.text(166, y + 19, b, 12, INK, 600)
d.text(30, 504, 'Figma: horizontal sharding was "an order of magnitude more complex" than its earlier scaling work (10x).', 12.5, INK, 600)
d.text(30, 528, 'Replication = copies of the data on many machines. Sharding = the data split across many machines. Both: Module 4.', 11.5, MIST, 600)
d.save(OUT, '16-database-figma.svg')

# 17. interview Q3
d = D(960, 380, 'Interview Q3: one load balancer, two servers, and users sometimes have to log in again')
d.chip(30, 150, 100, 30, 'user', ICE2, ICE, NAVY, 12, True, 700)
d.arrow(134, 165, 168, 165, MIST, w=1.4)
d.card(172, 136, 120, 58, 'Load', ['balancer'], WHITE, BLUE, mono=False, tsize=12.5, lsize=12.5)
d.card(340, 80, 150, 64, 'Server 1', ['session: ✓'], ICE2, BLUE, mono=False, tsize=13, lsize=11.5)
d.card(340, 190, 150, 64, 'Server 2', [('session: ✗', RED)], RED2, RED, mono=False, tsize=13, lsize=11.5)
d.arrow(294, 156, 336, 118, BLUE, w=1.6)
d.arrow(294, 176, 336, 214, RED, w=1.6)
d.text(30, 238, 'login on Server 1,', 11.5, BLUE, 700)
d.text(30, 256, 'next request on Server 2', 11.5, RED, 700)
fixes = [('Fix 1 · shared store (Redis)', ['every server reads the session ✓'], ICE2, BLUE),
         ('Fix 2 · sticky sessions', ['same server each time; it dies → logged out'], WHITE, LINE),
         ('Fix 3 · tokens (JWT)', ['the signed token says who you are ✓'], ICE2, BLUE)]
for k, (a, lines, f, s) in enumerate(fixes):
    d.card(540, 72 + k * 76, 390, 64, a, lines, f, s, mono=False, tsize=13, lsize=11.5)
d.text(30, 322, 'Cause: each server keeps sessions in its own memory, and the load balancer sent the next request', 12.5, INK, 600)
d.text(30, 344, 'to the other server, which has no such session. Asked as: Exponent (now Aced), tagged Amazon.', 12.5, INK, 600)
d.save(OUT, '17-login-again.svg')

print('diagrams written to', OUT)
