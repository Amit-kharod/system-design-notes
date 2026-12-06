"""Draws the Ep 7 (HTTP/1.1 vs HTTP/2 vs HTTP/3) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep07.py   (writes ep07-http-versions/diagrams/*.svg)
Real numbers: the 66 requests of instagram.com/virat.kohli (Chrome, logged out, 28 Nov 2026), the uidai.gov.in and
wikipedia.org tests (18 requests at once, 28 Nov 2026), the 245 KB image, curl's 43 ms TCP and 45 ms TLS to Instagram,
Instagram's alt-svc header and Cloudflare Radar's India numbers. EXAMPLES: the 50 ms round trip and every timing built
from it, the 2 KB CSS file, HPACK row 62, the connection ID and the Jio address."""
import os
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ep07-http-versions', 'diagrams')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.svg'):
        os.remove(os.path.join(OUT, f))

# 1. the 66 requests of one profile page
d = D(960, 360, 'One profile page = 66 requests (instagram.com/virat.kohli, Chrome, logged out, 28 Nov 2026)')
stacks = [(1, 'HTML', 'the page\'s structure', 'www.instagram.com'),
          (2, 'CSS', 'the design', 'static.cdninstagram.com'),
          (22, 'JavaScript', 'the page\'s code', 'static.cdninstagram.com'),
          (23, 'photos', 'posts and the profile photo', 'scontent-...cdninstagram.com'),
          (18, 'data calls', '17 fetch/XHR + 1 log beacon', 'www.instagram.com')]
for i, (n, name, what, host) in enumerate(stacks):
    x = 30 + i * 182
    lit = n == 1
    d.box(x, 84, 168, 150, RED2 if lit else ICE2, RED if lit else ICE, 10)
    d.text(x + 84, 130, str(n), 34, RED if lit else NAVY, 800, 'middle')
    d.text(x + 84, 162, name, 15, NAVY, 800, 'middle')
    d.text(x + 84, 184, what, 11.5, MIST, 600, 'middle')
    d.text(x + 84, 218, host, 10, BLUE, 600, 'middle', True)
d.text(30, 272, '1 + 2 + 22 + 23 + 18 = 66. A request = the browser asking a server: "give me this file". Every file is its own request.', 12.5, INK, 600)
d.text(30, 298, 'Not just Instagram: in HTTP Archive\'s 2025 crawl of 16.2 million websites, half of all mobile pages make more', 12.5, MIST, 500)
d.text(30, 320, 'than 72 requests (the median mobile page = 72, desktop = 77).', 12.5, MIST, 500)
d.text(30, 344, 'Do these 66 go one by one, or all at once? HTTP/1.1, HTTP/2 and HTTP/3 give three different answers.', 12.5, NAVY, 700)
d.save(OUT, '01-sixty-six-requests.svg')

# 2. the versions on a timeline
d = D(960, 260, 'Five dates: how HTTP grew (RFC = Request for Comments, the internet\'s rule books)')
d.line(50, 140, 910, 140, LINE, 3)
ev = [('1996', 'HTTP/1.0', 'RFC 1945', 'one connection per request'),
      ('1997', 'HTTP/1.1', 'RFC 2068', 'keep-alive by default'),
      ('2009', 'SPDY', 'Google, in Chrome', 'the experiment'),
      ('2015', 'HTTP/2', 'RFC 7540', 'one connection, streams'),
      ('2022', 'HTTP/3', 'RFC 9114 (QUIC 2021)', 'on QUIC, over UDP')]
for i, (yr, name, rfc, note) in enumerate(ev):
    x = 110 + i * 185
    lit = name == 'HTTP/3'
    d.dot(x, 140, 8, RED if lit else BLUE)
    d.text(x, 108, yr, 16, NAVY, 800, 'middle')
    d.chip(x - 82, 158, 164, 32, name, RED2 if lit else ICE2, RED if lit else ICE, NAVY, 13.5, True, 800)
    d.text(x, 212, rfc, 11.5, BLUE, 700, 'middle')
    d.text(x, 232, note, 11.5, MIST, 600, 'middle')
d.save(OUT, '02-versions-timeline.svg')

# 3. HTTP/1.0 vs HTTP/1.1 keep-alive, in round trips
d = D(960, 430, 'Counting round trips (EXAMPLE: one round trip = 50 ms; download time not counted)')
d.text(30, 92, 'HTTP/1.0 (1996): a new TCP connection for every request, closed after the response', 13.5, RED, 800)
x = 30
for i in range(5):
    d.box(x, 106, 70, 30, RED2, RED, 5)
    d.text(x + 35, 126, 'hs', 12, RED, 700, 'middle', True)
    d.box(x + 72, 106, 70, 30, ICE2, BLUE, 5)
    d.text(x + 107, 126, 'req', 12, NAVY, 700, 'middle', True)
    x += 150
d.text(x + 10, 126, '... 66 times', 13, MIST, 700)
d.text(30, 162, '66 x (handshake 50 + request 50) = 66 x 100 = 6,600 ms = 6.6 s, and half of it only handshakes.', 12.5, INK, 600)
d.line(30, 186, 930, 186, LINE, 1.4, True)
d.text(30, 218, 'HTTP/1.1 (1997): keep-alive. The connection stays open, one handshake, then one request at a time', 13.5, BLUE, 800)
d.box(30, 232, 70, 30, RED2, RED, 5)
d.text(65, 252, 'hs', 12, RED, 700, 'middle', True)
x = 102
for i in range(9):
    d.box(x, 232, 70, 30, ICE2, BLUE, 5)
    d.text(x + 35, 252, f'req {i + 1}', 11.5, NAVY, 700, 'middle', True)
    x += 72
d.text(x + 8, 252, '... req 66', 12.5, MIST, 700)
d.text(30, 288, '50 + 66 x 50 = 3,350 ms = about 3.3 s. The handshakes are gone, but the requests still wait in one line.', 12.5, INK, 600)
d.line(30, 312, 930, 312, LINE, 1.4, True)
d.text(30, 344, 'hs = the TCP handshake: one round trip (there and back) before the connection is ready.', 12.5, MIST, 500)
d.text(30, 368, 'req = one request and its response: one more round trip. Real TCP set-up from a home WiFi in India to Instagram', 12.5, MIST, 500)
d.text(30, 390, 'was 43 ms (curl, 28 Nov 2026), so 50 ms is a fair round number. Encryption (TLS) adds more: section 5.', 12.5, MIST, 500)
d.save(OUT, '03-http10-vs-keepalive.svg')

# 4. six connections per origin
d = D(960, 470, 'Browsers open 6 connections per origin: 66 requests in 6 lanes (EXAMPLE: all from one domain)')
d.card(30, 96, 150, 290, 'Laptop', ['Chrome'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.card(780, 96, 150, 290, 'Server', ['one domain'], ICE2, ICE, mono=False, tsize=14, lsize=12)
for i in range(6):
    y = 104 + i * 46
    d.box(196, y, 568, 34, WHITE, LINE, 17)
    d.box(204, y + 6, 40, 22, RED2, RED, 5)
    d.text(224, y + 22, 'hs', 11, RED, 700, 'middle', True)
    for k in range(11):
        d.box(250 + k * 46, y + 6, 40, 22, ICE2, BLUE, 5)
        d.text(270 + k * 46, y + 22, str(i + 1 + k * 6), 10.5, NAVY, 700, 'middle', True)
d.text(30, 416, '66 / 6 = 11 requests per lane. 1 round for the handshakes + 11 rounds = 12 x 50 = 600 ms (round trips only).', 12.5, INK, 600)
d.text(30, 440, 'Chrome\'s limit is 6 per origin for HTTP/1.0 and 1.1 only. The 1999 rules (RFC 2616) said 2; RFC 9112 sets no number.', 12.5, MIST, 500)
d.save(OUT, '04-six-connections.svg')

# 5. the real tests: uidai (HTTP/1.1) vs wikipedia (HTTP/2)
d = D(960, 430, 'Real test, 28 Nov 2026: 18 requests fired at once from the page itself (Chrome)')
d.text(30, 90, 'uidai.gov.in  (http/1.1)', 14, RED, 800, mono=True)
d.text(30, 110, '6 connections: 6 went at once, 12 waited for a free one', 12, MIST, 600)
for i in range(18):
    y = 124 + i * 15
    start = 1 if i < 6 else 33 + (i - 6) * 12
    x0 = 120 + start * 1.6
    d.box(x0, y, 60, 11, ICE2 if i < 6 else RED2, BLUE if i < 6 else RED, 3, 1)
d.text(30, 132, 'req 1-6', 11, BLUE, 700)
d.text(30, 222, 'req 7-18', 11, RED, 700)
d.text(150, 412, 'start: 1-2 ms', 11, MIST, 600, 'middle')
d.text(410, 412, 'the other 12: 33-175 ms', 11, MIST, 600, 'middle')
d.text(300, 160, 'every entry: http/1.1', 12, RED, 700, mono=True)
d.line(500, 84, 500, 400, LINE, 1.4, True)
d.text(530, 90, 'en.wikipedia.org  (h2)', 14, BLUE, 800, mono=True)
d.text(530, 110, '1 connection: all 18 started at 4-5 ms', 12, MIST, 600)
for i in range(18):
    y = 124 + i * 15
    d.box(560, y, 60, 11, ICE2, BLUE, 3, 1)
d.text(560, 412, '4-5 ms', 11, MIST, 600, 'middle')
d.text(650, 200, 'no queue,', 13, NAVY, 700)
d.text(650, 220, 'no new connection', 13, NAVY, 700)
d.text(650, 252, 'every entry: h2', 12, BLUE, 700, mono=True)
d.save(OUT, '05-real-test-uidai-wikipedia.svg')

# 6. head-of-line blocking at the HTTP level
d = D(960, 340, 'Head-of-line blocking at the HTTP level (HTTP/1.1): the one in front is stuck, so all behind wait')
d.card(30, 92, 140, 150, 'Laptop', ['6 connections', 'all busy'], ICE2, ICE, mono=False, tsize=14, lsize=12)
for i in range(3):
    y = 92 + i * 52
    d.box(190, y, 560, 40, WHITE, LINE, 20)
    lit = i == 0
    d.box(200, y + 6, 330, 28, ICE2, BLUE, 6)
    d.text(365, y + 25, 'backgroundServiceBottom.webp  245 KB' if lit else 'another big file', 12, NAVY, 700, 'middle', True)
    if lit:
        d.chip(560, y + 6, 150, 28, 'style.css  2 KB', RED2, RED, RED, 12, True, 800)
d.text(770, 112, '<- waits for the', 12.5, RED, 700)
d.text(770, 130, '   245 KB in front', 12.5, RED, 700)
d.text(470, 256, '... and three more lanes, also full', 12, MIST, 600, 'middle')
d.text(30, 292, 'The 245 KB image is real (the biggest file on uidai.gov.in, 28 Nov 2026); the 2 KB CSS file is an EXAMPLE.', 12.5, INK, 600)
d.text(30, 316, 'Like a billing counter: a full trolley in front, and you hold one packet of Maggi.', 12.5, MIST, 500)
d.save(OUT, '06-hol-http11.svg')

# 7. HTTP/2: frames, streams, multiplexing
d = D(960, 470, 'HTTP/2: one connection, every response cut into frames with a stream number (multiplexing)')
d.card(30, 96, 140, 150, 'Laptop', ['1 connection'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.card(790, 96, 140, 150, 'Server', ['instagram.com'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.box(186, 140, 588, 62, WHITE, BLUE, 31, 2)
seq = [(1, 'photo'), (3, 'JS'), (5, 'CSS'), (1, 'photo'), (3, 'JS'), (1, 'photo'), (5, 'CSS'), (3, 'JS'), (1, 'photo')]
fills = {1: (ICE2, BLUE), 3: (RED2, RED), 5: (BAND, NAVY)}
for i, (sid, what) in enumerate(seq):
    f, s = fills[sid]
    d.box(204 + i * 62, 152, 56, 38, f, s, 6)
    d.text(232 + i * 62, 168, f'{sid}', 12, s, 800, 'middle', True)
    d.text(232 + i * 62, 183, what, 10, INK, 600, 'middle')
d.text(480, 128, 'frames of three files, mixed on one connection', 12.5, NAVY, 700, 'middle')
d.text(480, 226, 'the stream number puts each frame back in its own file', 12.5, BLUE, 700, 'middle')
d.text(30, 280, 'One frame, opened (RFC 9113 §4.1): a fixed 9-byte header, then the data', 13, NAVY, 800)
parts = [('Length', '3 bytes', 150), ('Type', '1', 80), ('Flags', '1', 80), ('Stream ID', '4 bytes', 150),
         ('data (a piece of the response)', '', 380)]
x = 30
for name, size, w in parts:
    lit = name == 'Stream ID'
    d.card(x, 296, w, 56, name, [size] if size else [], RED2 if lit else (WHITE if name.startswith('data') else ICE2),
           RED if lit else (LINE if name.startswith('data') else ICE), mono=False, tsize=12.5, lsize=11.5)
    x += w + 6
d.text(30, 390, 'Streams opened by the browser get odd numbers: 1, 3, 5... (RFC 9113 §5.1.1). One request + its response = one stream.', 12.5, INK, 600)
d.text(30, 414, 'Frames are binary: numbers, not text lines like "GET /virat.kohli/ HTTP/1.1". Faster to read, fewer mistakes.', 12.5, MIST, 500)
d.text(30, 438, 'Round trips (EXAMPLE 50 ms): one handshake + one round for all 66 requests = 100 ms.', 12.5, MIST, 500)
d.save(OUT, '07-http2-frames.svg')

# 8. HPACK
d = D(960, 370, 'HPACK: both sides keep the same table, so a repeated header becomes one number')
d.text(30, 90, 'Request 1 sends the header in full (about 125 bytes):', 13, NAVY, 800)
d.chip(30, 102, 900, 34, 'user-agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) ... Chrome/142.0.0.0 Safari/537.36',
       WHITE, LINE, INK, 12, True, 600)
d.text(30, 168, 'and both sides write it into their table (EXAMPLE row):', 13, NAVY, 800)
for k, (who, x) in enumerate((('browser\'s table', 30), ('server\'s table', 500))):
    d.text(x, 196, who, 12.5, BLUE, 800)
    d.chip(x, 206, 70, 30, '2', ICE2, ICE, NAVY, 12, True, 700)
    d.chip(x + 76, 206, 354, 30, ':method GET   (fixed table)', WHITE, LINE, INK, 12, True, 600)
    d.chip(x, 242, 70, 30, '62', RED2, RED, RED, 12, True, 800)
    d.chip(x + 76, 242, 354, 30, 'user-agent: Mozilla/5.0 ...', WHITE, RED, INK, 12, True, 600)
d.text(30, 306, 'Request 2 onward: only "62", which fits in 1 byte. Same for cookies, which repeat on every request.', 13, RED, 800)
d.text(30, 332, 'Rows 1-61 are a fixed table written into the RFC (row 2 = :method GET); new rows start at 62 (RFC 7541).', 12.5, MIST, 500)
d.text(30, 354, 'HPACK = header compression for HTTP/2. HTTP/3 uses a cousin made for QUIC, QPACK (RFC 9204).', 12.5, MIST, 500)
d.save(OUT, '08-hpack.svg')

# 9. TCP head-of-line blocking vs QUIC streams
d = D(960, 470, 'One lost packet: TCP stalls every HTTP/2 stream; QUIC stalls only the stream it belonged to')
d.text(30, 88, 'HTTP/2 on TCP: one ordered line of bytes. TCP does not know about streams.', 13.5, RED, 800)
row = [('JS', 'ok'), ('photo', 'lost'), ('CSS', 'ok'), ('JS', 'ok'), ('CSS', 'ok')]
for i, (what, st) in enumerate(row):
    x = 30 + i * 120
    lost = st == 'lost'
    d.box(x, 104, 110, 46, WHITE if lost else ICE2, RED if lost else BLUE, 8, 2, dash=lost)
    d.text(x + 55, 124, f'packet {i + 1}', 11, MIST, 600, 'middle')
    d.text(x + 55, 141, what + (' (lost)' if lost else ''), 12.5, RED if lost else NAVY, 800, 'middle')
d.arrow(640, 127, 700, 127, RED)
d.card(706, 100, 224, 54, 'Browser gets: packet 1', [('2-5 wait for the resend', RED)], RED2, RED, mono=False, tsize=12.5,
       lsize=12)
d.text(30, 180, 'The JS and CSS packets have arrived, but TCP hands bytes over only in order. Everything waits for packet 2.', 12.5, INK, 600)
d.line(30, 204, 930, 204, LINE, 1.4, True)
d.text(30, 236, 'HTTP/3 on QUIC: every stream keeps its own order', 13.5, BLUE, 800)
lanes = [('photo stream', True), ('JS stream', False), ('CSS stream', False)]
for i, (name, lost) in enumerate(lanes):
    y = 252 + i * 50
    d.text(30, y + 26, name, 12.5, NAVY, 800)
    for k in range(4):
        x = 150 + k * 110
        miss = lost and k == 1
        wait = lost and k > 1
        d.box(x, y, 100, 36, WHITE if miss else (BAND if wait else ICE2), RED if (miss or wait) else BLUE, 7, 1.6,
              dash=miss)
        d.text(x + 50, y + 23, 'lost' if miss else ('waits' if wait else 'ok'), 12, RED if (miss or wait) else NAVY,
               700, 'middle')
    d.arrow(596, y + 18, 650, y + 18, RED if lost else BLUE)
    d.text(660, y + 23, 'stops until the resend' if lost else 'goes to the browser now', 12.5, RED if lost else BLUE,
           700)
d.text(30, 428, 'HTTP/1.1: blocked at the HTTP level. HTTP/2: at the TCP level, all streams. HTTP/3: only that one stream.', 12.5, NAVY, 700)
d.text(30, 452, 'RFC 9114 §1.1 and §2; the packets and their contents are an EXAMPLE.', 12, MIST, 500)
d.save(OUT, '09-tcp-hol-vs-quic.svg')

# 10. why not fix TCP: where TCP and QUIC live
d = D(960, 340, 'Why not fix TCP? It lives in the operating system, and the boxes on the path know only its old form')
d.box(30, 84, 300, 200, WHITE, LINE, 12)
d.text(180, 108, 'Laptop or phone', 14, NAVY, 800, 'middle')
d.card(50, 120, 260, 56, 'Chrome (an app)', [('QUIC lives here: updates with Chrome', BLUE)], ICE2, BLUE, mono=False,
       tsize=13, lsize=11.5)
d.card(50, 190, 260, 74, 'Operating system', ['TCP and UDP live here', ('changes take years to spread', RED)], WHITE, LINE,
       mono=False, tsize=13, lsize=11.5)
hops = ['home WiFi router', 'ISP router', 'office firewall']
for i, h in enumerate(hops):
    x = 370 + i * 190
    d.card(x, 150, 170, 60, h, ['TCP ok  UDP ok', ('new protocol: blocked', RED)], WHITE, LINE, mono=False, tsize=12.5,
           lsize=11.5)
    d.arrow(x - 26 if i else 334, 180, x - 4, 180, MIST)
d.text(30, 312, 'Google\'s QUIC paper (SIGCOMM 2017): a simple TCP change takes "upwards of a decade" to be widely deployed.', 12.5, INK, 600)
d.text(370, 248, 'So QUIC rides on UDP, which already passes', 12.5, BLUE, 700)
d.text(370, 268, 'almost every network, and adds order and resend itself.', 12.5, BLUE, 700)
d.save(OUT, '10-why-not-fix-tcp.svg')

# 11. set-up round trips
d = D(960, 420, 'Before the first request: TCP + TLS = two round trips; QUIC = one; 0-RTT = none')
rows = [('HTTP/2 (TCP + TLS 1.3)', [('TCP 43 ms', 172, RED2, RED), ('TLS 45 ms', 180, RED2, RED)], 'real, curl to Instagram'),
        ('HTTP/3 (QUIC)', [('QUIC + TLS, 1 round trip', 180, ICE2, BLUE)], 'half the wait'),
        ('HTTP/3, 0-RTT', [], 'request in the first packet')]
for i, (name, segs, note) in enumerate(rows):
    y = 96 + i * 82
    d.text(30, y + 26, name, 13.5, NAVY, 800)
    x = 280
    for t, w, f, s in segs:
        d.box(x, y, w, 40, f, s, 8)
        d.text(x + w / 2, y + 25, t, 12, s, 800, 'middle')
        x += w + 4
    d.chip(x, y, 150, 40, 'first request', NAVY, NAVY, WHITE, 12.5, False, 800)
    d.text(x + 164, y + 25, note, 12, MIST, 600)
d.text(30, 352, '0-RTT works only if you connected to the same server before, and for at most 7 days (RFC 9001 §4.6).', 12.5, INK, 600)
d.text(30, 376, 'TCP 43 ms + TLS 45 ms: curl from a Mac on home WiFi to www.instagram.com, 28 Nov 2026. The QUIC bar is drawn', 12.5, MIST, 500)
d.text(30, 398, 'as one round trip of the same size, not measured. TLS = Transport Layer Security: it scrambles every byte.', 12.5, MIST, 500)
d.save(OUT, '11-setup-round-trips.svg')

# 12. connection migration
d = D(960, 440, 'WiFi to 4G: TCP sees a new connection; QUIC keeps it alive with a connection ID')
d.text(30, 90, 'A TCP connection = four numbers', 13.5, NAVY, 800)
four = [('phone address', True), ('phone port', False), ('server address', False), ('server port', False)]
for i, (t, lit) in enumerate(four):
    d.chip(30 + i * 180, 104, 170, 34, t, RED2 if lit else ICE2, RED if lit else ICE, RED if lit else NAVY, 12.5, False,
           700)
d.text(30, 166, 'At home: 203.0.113.7 (the home router).  On Jio 4G: a new Jio address (EXAMPLE values).', 12.5, INK, 600)
d.text(30, 190, 'One number changed, so for TCP this is a new connection: handshake again, TLS again, requests start over.', 12.5, RED, 700)
d.line(30, 214, 930, 214, LINE, 1.4, True)
d.text(30, 246, 'QUIC: every packet carries a connection ID', 13.5, BLUE, 800)
d.card(30, 262, 260, 90, 'Home WiFi', ['from 203.0.113.7', ('conn ID 7c1e...', BLUE)], ICE2, ICE, mono=True, tsize=13,
       lsize=12)
d.arrow(296, 307, 380, 307, BLUE, 'walk out', ldy=-10)
d.card(386, 262, 260, 90, 'Jio 4G', ['from a Jio address', ('conn ID 7c1e...', BLUE)], ICE2, ICE, mono=True, tsize=13,
       lsize=12)
d.arrow(652, 307, 736, 307, BLUE)
d.card(742, 262, 188, 90, 'Instagram', ['same ID:', 'same connection'], WHITE, BLUE, mono=False, tsize=13, lsize=12)
d.text(30, 390, 'This is connection migration (RFC 9000 §9): the reel keeps playing, no new handshake.', 12.5, INK, 600)
d.text(30, 414, 'Port = which door on the machine, the program the data is for. The connection ID value is an EXAMPLE.', 12.5, MIST, 500)
d.save(OUT, '12-connection-migration.svg')

# 13. alt-svc and the fallback
d = D(960, 470, 'How Chrome learns that a site speaks HTTP/3, and what happens when UDP is blocked')
d.card(30, 84, 150, 60, 'Chrome', ['first visit'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.card(780, 84, 150, 60, 'Instagram', ['www.instagram.com'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.arrow(186, 100, 774, 100, BLUE)
d.text(480, 92, '1  over TCP + TLS: GET /   (h2)', 12.5, BLUE, 700, 'middle')
d.arrow(774, 128, 186, 128, BLUE)
d.text(480, 148, '2  HTTP/2 200 ... plus this header:', 12.5, BLUE, 700, 'middle')
d.chip(250, 160, 460, 36, 'alt-svc: h3=":443"; ma=86400', RED2, RED, RED, 14, True, 800)
labels = [('h3', 'HTTP/3 is here too'), (':443', 'on UDP port 443'), ('ma=86400', '86,400 s = remember it 1 day')]
for i, (a, b) in enumerate(labels):
    x = 120 + i * 260
    d.text(x, 222, a, 12.5, RED, 800, mono=True)
    d.text(x + (40 if i < 2 else 80), 222, b, 12, MIST, 600)
d.arrow(186, 260, 774, 260, BLUE)
d.text(480, 252, '3  next request: Chrome tries QUIC on UDP 443  ->  h3', 12.5, BLUE, 700, 'middle')
d.line(30, 292, 930, 292, LINE, 1.4, True)
d.text(30, 324, 'An office network that blocks UDP (interview question 3):', 13.5, NAVY, 800)
d.card(30, 340, 150, 60, 'Chrome', ['office WiFi'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.card(420, 340, 150, 60, 'Firewall', [('UDP blocked', RED)], RED2, RED, mono=False, tsize=13, lsize=12)
d.card(780, 340, 150, 60, 'Instagram', ['still loads'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.arrow(186, 356, 414, 356, RED, dash=True)
d.text(300, 348, 'QUIC try: no answer', 11.5, RED, 700, 'middle')
d.path('M186 386 C 300 430, 680 430, 774 386', BLUE)
d.text(480, 440, 'stays on TCP: the page loads over HTTP/2 (RFC 9114 §3.1)', 12.5, BLUE, 700, 'middle')
d.save(OUT, '13-alt-svc-fallback.svg')

# 14. who uses what today
d = D(960, 330, 'Who uses what today: Cloudflare Radar, human traffic, 21-27 Nov 2026 (read 28 Nov)')
data = [('India', [8.8, 56.6, 34.6]), ('Worldwide', [8.3, 57.8, 33.9])]
names = ['HTTP/1.x', 'HTTP/2', 'HTTP/3']
cols = [(WHITE, MIST), (ICE2, BLUE), (RED2, RED)]
for r, (where, vals) in enumerate(data):
    y = 96 + r * 84
    d.text(30, y + 30, where, 14, NAVY, 800)
    x = 150
    for k, v in enumerate(vals):
        w = v / 100 * 760
        f, s = cols[k]
        d.box(x, y, w, 46, f, s, 6)
        d.text(x + w / 2, y + 20, names[k], 11.5 if w < 80 else 12.5, s, 800, 'middle')
        d.text(x + w / 2, y + 37, f'{v} %', 11.5, INK, 700, 'middle')
        x += w
d.text(30, 290, 'About 1 request in 3 already travels over UDP, on QUIC. The rest is mostly HTTP/2; HTTP/1.x is under 1 in 10.', 12.5, INK, 600)
d.text(30, 314, 'Source: radar.cloudflare.com/adoption-and-usage/in ("HTTP/1.x vs. HTTP/2 vs. HTTP/3").', 12, MIST, 500)
d.save(OUT, '14-today-cloudflare.svg')

print('diagrams written to', OUT)
