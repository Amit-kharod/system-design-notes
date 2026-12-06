"""Draws the Ep 9 (OSI Model & TCP/IP Layers) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep09.py   (writes ep09-osi-layers/diagrams/*.svg)
Real: the request lines, the cipher and the laptop's port 57534 (curl 8.16.0, 28 Nov 2026), the server 57.144.x.x.
EXAMPLES: the courier, the laptop 192.168.1.10, the MAC addresses (RFC 7042's documentation range 00:00:5e:00:53:xx),
the /reels and /direct server groups, the firewall rule and the login form."""
import os
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ep09-osi-layers', 'diagrams')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.svg'):
        os.remove(os.path.join(OUT, f))


def mono_w(t, size=11.5):
    """Width of a mono chip that fits text t (JetBrains Mono advance = 0.6 em)."""
    return round(len(t) * size * 0.6 + 20)


def chips(d, x, y, items, h=30, gap=8, size=11.5):
    """A row of mono chips; items = [(text, fill, stroke, colour)]. Returns the x after the last chip."""
    for t, fill, stroke, col in items:
        w = mono_w(t, size)
        d.chip(x, y, w, h, t, fill, stroke, col, size, True, 600)
        x += w + gap
    return x


# 1. the courier
d = D(960, 360, 'A courier: everyone does one job, and the address on the box never changes (EXAMPLE)')
d.box(30, 84, 330, 176, ICE2, ICE)
d.text(46, 108, 'BOX: the full address in Bengaluru', 12.5, NAVY, 800)
d.box(50, 120, 290, 124, WHITE, LINE)
d.text(66, 144, 'ENVELOPE: your brother\'s name', 12.5, NAVY, 800)
d.box(70, 158, 250, 70, RED2, RED)
d.text(195, 190, 'LETTER + rakhi', 13, RED, 800, 'middle')
d.text(195, 212, 'what you actually send', 11.5, MIST, 600, 'middle')
d.text(30, 286, 'Sent from Jaipur by Speed Post.', 12.5, MIST, 600)
d.text(400, 108, 'How the box travels:', 13, NAVY, 800)
legs = [('Van', 'to the sorting office'), ('Train or flight', 'to Bengaluru'), ('Bike', 'to the door')]
for i, (a, b) in enumerate(legs):
    x = 400 + i * 180
    d.card(x, 124, 160, 64, a, [b], WHITE, BLUE, mono=False, tsize=13, lsize=11.5)
    d.text(x + 80, 208, 'next stop only', 11.5, BLUE, 700, 'middle')
    if i < 2:
        d.arrow(x + 162, 156, x + 178, 156, MIST)
d.chip(400, 226, 520, 30, 'the address on the box: the same on every leg', RED2, RED, RED, 12, False, 700)
d.text(400, 286, 'The van driver never opens the box. You never watch how it travels.', 12.5, INK, 600)
d.text(30, 322, 'The internet is built the same way: every layer does one job and trusts the layer below to do its own.', 12.5, NAVY, 700)
d.text(30, 344, 'Letter = your request · envelope name = the port (which app) · box address = the IP address · vehicles = the links.', 12, MIST, 600)
d.save(OUT, '01-courier.svg')

# 2. swap one layer, nothing above changes
d = D(960, 300, 'Change one layer and the others do not change: swap WiFi for a cable')
names = [('Application', 'GET /virat.kohli/ HTTP/1.1'), ('Transport', 'TCP, ports'), ('Internet', 'IP addresses'),
         ('Link', 'WiFi')]
for side, x0 in ((0, 30), (1, 520)):
    d.text(x0, 86, 'Laptop on WiFi' if side == 0 else 'The same laptop on a cable', 13, NAVY, 800)
    for i, (n, what) in enumerate(names):
        y = 100 + i * 42
        last = i == 3
        if last and side == 1:
            what = 'Ethernet cable'
        fill, stroke = (RED2, RED) if last and side == 1 else (ICE2, ICE)
        d.box(x0, y, 410, 36, fill, stroke, 8)
        d.text(x0 + 16, y + 23, n, 13, NAVY, 800)
        d.text(x0 + 394, y + 23, what, 12, RED if last and side == 1 else INK, 600, 'end', True)
d.arrow(446, 244, 512, 244, RED)
d.text(30, 290 - 6, 'Only the bottom layer changed. Chrome\'s request on top is byte for byte the same: nothing above changed.', 12.5, MIST, 600)
d.save(OUT, '02-swap-a-layer.svg')

# 3. the request, 93 bytes
d = D(960, 320, 'The real request is 93 bytes: every letter and space is one byte, every line ends in 2 more')
rows = [('GET /virat.kohli/ HTTP/1.1', '26 + 2 = 28', 'give me this page'),
        ('Host: www.instagram.com', '23 + 2 = 25', 'which website'),
        ('User-Agent: curl/8.16.0', '23 + 2 = 25', 'who is asking'),
        ('Accept: */*', '11 + 2 = 13', 'what reply is OK'),
        ('', '0 + 2 = 2', 'the empty line: end')]
d.box(30, 80, 420, 30 * len(rows) + 20, NAVY, NAVY, 10)
d.text(480, 74, 'bytes', 11.5, MIST, 700)
d.text(640, 74, 'meaning', 11.5, MIST, 700)
for i, (t, n, m) in enumerate(rows):
    y = 110 + i * 30
    if t:
        d.text(48, y, t, 13, WHITE, 600, mono=True)
    d.text(436, y, '\\r\\n', 11, ICE, 600, 'end', True)
    d.text(480, y, n, 12.5, BLUE, 700, mono=True)
    d.text(640, y, m, 12.5, INK, 600)
d.chip(480, 254, 150, 34, '= 93 bytes', RED2, RED, RED, 14, True, 800)
d.text(650, 276, 'the courier\'s letter', 12.5, RED, 700)
d.text(30, 276, '\\r\\n = two invisible characters (carriage return,', 12, MIST, 600)
d.text(30, 296, 'line feed) at the end of every line.', 12, MIST, 600)
d.save(OUT, '03-request-93-bytes.svg')

# 4. encapsulation: the staircase
d = D(960, 440, 'Encapsulation: every layer puts its own label (header) around what it got from above')
H = 40
rowsy = [80 + i * 58 for i in range(5)]
# row 1: the request
y = rowsy[0]
d.chip(326, y, 284, H, 'GET /virat.kohli/ ... (93)', WHITE, NAVY, NAVY, 12, True, 700)
# row 2: TLS
y = rowsy[1]
d.chip(264, y, 60, H, 'hdr 5', ICE2, BLUE, NAVY, 11.5, True, 700)
d.chip(326, y, 284, H, '93 bytes, scrambled', BAND, BLUE, BLUE, 12, True, 700)
d.chip(612, y, 34, H, '1', ICE2, BLUE, NAVY, 11.5, True, 700)
d.chip(648, y, 92, H, 'tag 16', ICE2, BLUE, NAVY, 11.5, True, 700)
# row 3: TCP
y = rowsy[2]
d.chip(186, y, 76, H, 'TCP 20', ICE2, BLUE, NAVY, 12, True, 800)
d.chip(264, y, 476, H, 'TLS record (115)', WHITE, LINE, INK, 12, True, 600)
# row 4: IP
y = rowsy[3]
d.chip(108, y, 76, H, 'IP 20', ICE2, BLUE, NAVY, 12, True, 800)
d.chip(186, y, 554, H, 'TCP segment (135)', WHITE, LINE, INK, 12, True, 600)
# row 5: the frame
y = rowsy[4]
d.chip(30, y, 76, H, 'Eth 14', RED2, RED, RED, 12, True, 800)
d.chip(108, y, 632, H, 'IP packet (155)', WHITE, LINE, INK, 12, True, 600)
d.chip(742, y, 58, H, 'FCS 4', RED2, RED, RED, 11.5, True, 800)
totals = [('request', '93', NAVY), ('TLS record', '115', BLUE), ('TCP segment', '135', BLUE), ('IP packet', '155', BLUE),
          ('frame', '173', RED)]
for (name, n, col), y in zip(totals, rowsy):
    d.runs(820, y + 26, [(n + ' ', col, 800), (name, INK, 600)], 13)
for i in range(4):
    d.arrow(470, rowsy[i] + H + 1, 470, rowsy[i + 1] - 2, MIST, w=1.4)
d.text(30, 382, 'Minimum sizes, from each standard: TLS 1.3 adds 5 + 1 + 16 = 22, TCP 20, IPv4 20, Ethernet 14 + 4 = 18.', 12.5, INK, 600)
d.text(30, 404, 'Real TCP and IP headers can carry options (each up to 60 bytes). FCS = Frame Check Sequence. Boxes not to scale.', 12, MIST, 600)
d.text(30, 426, 'Each label is read only by the same layer on the other side; for everyone else it is just the inside of the box.', 12, MIST, 600)
d.save(OUT, '04-encapsulation.svg')

# 5. what each label says
d = D(960, 470, 'What each label carries (the request to Instagram, 28 Nov 2026)')
lay = [
    ('TLS record', '+22', [('header 5', ICE2, ICE, NAVY), ('inner type 1', ICE2, ICE, NAVY),
                           ('tag 16 = the tamper seal', RED2, RED, RED)],
     'Encrypts the 93 bytes. Cipher chosen by Instagram: TLS_CHACHA20_POLY1305_SHA256.'),
    ('TCP header', '+20', [('src port 57534', WHITE, BLUE, NAVY), ('dst port 443', WHITE, BLUE, NAVY),
                           ('seq', WHITE, LINE, INK), ('ack', WHITE, LINE, INK), ('flags', WHITE, LINE, INK),
                           ('window', WHITE, LINE, INK), ('checksum', WHITE, LINE, INK)],
     'Which app (ports) and the order of the bytes (sequence numbers). At least 20, up to 60 with options.'),
    ('IPv4 header', '+20', [('from 192.168.1.10', WHITE, BLUE, NAVY), ('to 57.144.x.x', WHITE, BLUE, NAVY),
                            ('protocol 6 = TCP', WHITE, LINE, INK), ('TTL 64', WHITE, LINE, INK)],
     'The address on the box. Protocol 6 = "TCP inside" (17 = UDP). TTL = Time To Live, minus 1 at every router.'),
    ('Frame (WiFi)', '+MAC', [('to 00:00:5e:00:53:01 (router)', RED2, RED, RED), ('from 00:00:5e:00:53:0a', WHITE, LINE, INK),
                              ('type 0x0800 = IPv4', WHITE, LINE, INK)],
     'The outermost wrapper. MAC = Media Access Control. "To" is the next device only, not Instagram.'),
]
for i, (name, plus, items, note) in enumerate(lay):
    y = 80 + i * 92
    d.chip(30, y, 140, 34, name, NAVY, NAVY, WHITE, 12.5, False, 800)
    d.text(100, y + 54, plus, 12, BLUE, 800, 'middle', True)
    chips(d, 186, y + 2, items)
    d.text(186, y + 56, note, 12, MIST, 600)
d.text(30, 452, 'The IP address of the laptop (192.168.1.10) and both MAC addresses are EXAMPLES; the port 57534 and the cipher are real.', 12, MIST, 600)
d.save(OUT, '05-labels.svg')

# 6. hop by hop
d = D(960, 470, 'Hop by hop: a new frame at every router, the same IP packet all the way')
nodes = [('Laptop', '192.168.1.10'), ('Home router', 'NAT'), ('ISP router', 'Jio or Airtel'), ('More routers', '...'),
         ('Instagram', '57.144.x.x')]
cx = []
for i, (a, b) in enumerate(nodes):
    x = 30 + i * 186
    cx.append(x + 70)
    lit = i == 1
    d.card(x, 84, 156, 62, a, [b], RED2 if lit else ICE2, RED if lit else ICE, mono=False, tsize=13, lsize=11.5)
    if i < 4:
        d.arrow(x + 158, 115, x + 184, 115, BLUE)
d.text(30, 180, 'The frame (Link layer): taken off and made again at every router, with new MAC addresses', 12.5, NAVY, 800)
hops = ['laptop -> router', 'router -> ISP', 'ISP -> next', 'last -> server']
fills = [ICE2, WHITE, ICE2, WHITE]
for i, t in enumerate(hops):
    mid = (cx[i] + cx[i + 1]) / 2 + 8
    d.chip(mid - 84, 192, 168, 30, t, fills[i], BLUE, NAVY, 11.5, True, 600)
d.text(30, 258, 'The IP packet (Internet layer): the same box end to end', 12.5, NAVY, 800)
d.chip(100, 270, 760, 30, 'to 57.144.x.x on every hop', WHITE, BLUE, NAVY, 12, True, 700)
froms = [('from 192.168.1.10', WHITE, LINE, INK), ('from 203.0.113.7', RED2, RED, RED),
         ('from 203.0.113.7', WHITE, LINE, INK), ('from 203.0.113.7', WHITE, LINE, INK)]
ttls = ['TTL 64', 'TTL 63', 'TTL 62', 'TTL lower']
for i, (t, f, s, c) in enumerate(froms):
    mid = (cx[i] + cx[i + 1]) / 2 + 8
    d.chip(mid - 84, 310, 168, 30, t, f, s, c, 11.5, True, 600)
    d.chip(mid - 84, 348, 168, 30, ttls[i], WHITE, LINE, MIST, 11.5, True, 600)
d.text(30, 410, 'Only the home router changes the packet\'s sender: NAT (Network Address Translation) swaps the home address', 12.5, INK, 600)
d.text(30, 430, 'and port for its outside address, because home addresses do not work on the internet. Every router lowers TTL by 1.', 12.5, INK, 600)
d.text(30, 454, 'Home router: inside 192.168.1.1, outside 203.0.113.7 (EXAMPLES). In the data centre the last hop is usually an Ethernet cable.', 12, MIST, 600)
d.save(OUT, '06-hop-by-hop.svg')

# 7. the byte bar
d = D(960, 250, 'At least 173 bytes reach the server, and your request is only 93 of them')
scale = 880 / 173
segs = [('request 93', 93, RED2, RED, RED), ('TLS 22', 22, ICE2, BLUE, NAVY), ('TCP 20', 20, WHITE, BLUE, NAVY),
        ('IP 20', 20, ICE2, BLUE, NAVY), ('Eth 18', 18, WHITE, BLUE, NAVY)]
x = 40
for t, n, f, s, c in segs:
    w = n * scale
    d.chip(x, 90, w - 2, 46, t, f, s, c, 12.5, True, 800)
    x += w
d.bracket(40, 40 + 93 * scale - 2, 142, RED)
d.text(40 + 93 * scale / 2, 172, '93: the request (54%)', 12.5, RED, 700, 'middle')
d.bracket(40 + 93 * scale, 920, 142, BLUE)
d.text(40 + 93 * scale + 80 * scale / 2, 172, '80: labels', 12.5, BLUE, 700, 'middle')
d.text(30, 212, '22 + 20 + 20 + 18 = 80 bytes of labels on a 93-byte request: 173 bytes in all, at minimum sizes.', 12.5, INK, 600)
d.text(30, 234, 'The 18 = an Ethernet header of 14 (6 to + 6 from + 2 type) and a 4-byte check number at the end.', 12, MIST, 600)
d.save(OUT, '07-byte-bar.svg')

# 8. unwrap at the server
d = D(960, 330, 'De-encapsulation: on the server every layer reads only its own label and hands the rest up')
steps = [('Frame', 'Link', ['makes the check again', 'match: frame off', ('no match: dropped', RED)]),
         ('IP', 'Internet', ['to = my address?', 'protocol 6:', 'give it to TCP']),
         ('TCP', 'Transport', ['port 443:', 'the web server', 'bytes put in order']),
         ('TLS', 'Application (TLS)', ['decrypt the bytes', 'check the 16-byte', 'tag: nothing changed']),
         ('Web server', 'Application (HTTP)', ['the same 93 bytes', 'GET /virat.kohli/', 'HTTP/1.1 ...'])]
for i, (a, sub, lines) in enumerate(steps):
    x = 30 + i * 182
    last = i == 4
    d.card(x, 84, 164, 120, a, lines, RED2 if last else WHITE, RED if last else BLUE, mono=False, tsize=13.5, lsize=11.5)
    d.text(x + 82, 222, sub, 11.5, MIST, 700, 'middle')
    if i < 4:
        d.arrow(x + 166, 144, x + 180, 144, BLUE)
sizes = ['173', '155', '135', '115', '93']
for i, n in enumerate(sizes):
    x = 30 + i * 182
    d.chip(x + 42, 236, 80, 28, n + ' bytes', BAND, LINE, NAVY, 11.5, True, 700)
d.text(30, 296, 'Sending wraps from the top down (encapsulation); receiving unwraps from the bottom up (de-encapsulation).', 12.5, INK, 600)
d.text(30, 318, 'The check number (FCS) is made by the network chip from the whole frame; one flipped bit and it does not match.', 12, MIST, 600)
d.save(OUT, '08-unwrap.svg')

# 9. OSI vs TCP/IP
d = D(960, 500, 'OSI has 7 layers, TCP/IP has 4: the same jobs, cut differently')
osi = [(7, 'Application', 'HTTP, DNS'), (6, 'Presentation', 'encryption, compression'),
       (5, 'Session', 'open and close the conversation'), (4, 'Transport', 'TCP, UDP, ports'),
       (3, 'Network', 'IP, routers'), (2, 'Data Link', 'frames, MAC, switches'),
       (1, 'Physical', 'bits as signals: radio, light')]
d.text(30, 86, 'OSI (ISO 7498, 1984)', 13, NAVY, 800)
d.text(250, 86, 'what it does, examples', 12, MIST, 700)
d.text(700, 86, 'TCP/IP (RFC 1122, 1989)', 13, NAVY, 800)
Y0, RH = 98, 50


def rowy(n):
    return Y0 + (7 - n) * RH


for n, name, ex in osi:
    y = rowy(n)
    hot = n in (4, 7)
    d.chip(30, y, 200, 42, f'{n}  {name}', RED2 if hot else ICE2, RED if hot else ICE, RED if hot else NAVY, 13, False, 800)
    d.chip(240, y, 300, 42, ex, WHITE, LINE, INK, 12, False, 600)
tcpip = [('Application', 'HTTP, DNS, TLS', 7, 5), ('Transport', 'TCP, UDP', 4, 4), ('Internet', 'IP, routers', 3, 3),
         ('Link', 'WiFi, Ethernet, MAC', 2, 1)]
for name, ex, top, bot in tcpip:
    y1, y2 = rowy(top), rowy(bot) + 42
    d.card(700, y1, 230, y2 - y1, name, [ex], ICE2, BLUE, mono=False, tsize=13.5, lsize=11.5)
    d.path(f'M548 {(y1 + y2) / 2} H692', BLUE, w=1.6)
    if top != bot:
        d.raw(f'<path d="M560 {y1 + 4} h-8 v{y2 - y1 - 8} h8" fill="none" stroke="{BLUE}" stroke-width="2"/>')
d.text(30, 466, 'Remember OSI from the bottom: Please Do Not Throw Samosa Pakoda Away (P D N T S P A).', 12.5, INK, 600)
d.text(30, 488, '"Layer 4" and "layer 7" in interviews are OSI numbers. The internet itself runs on the 4 TCP/IP layers.', 12, MIST, 600)
d.save(OUT, '09-osi-vs-tcpip.svg')

# 10. where TLS sits
d = D(960, 300, 'TLS does not fit one OSI layer neatly')
for i, (n, name) in enumerate([(6, 'Presentation'), (5, 'Session'), (4, 'Transport')]):
    d.chip(30, 84 + i * 52, 220, 44, f'{n}  {name}', ICE2, ICE, NAVY, 13, False, 800)
d.card(270, 84, 120, 148, 'TLS', ['spans', '4 to 6'], RED2, RED, mono=False, tsize=16, lsize=12)
notes = [('its encryption: a Presentation job (6)', 106), ('its handshake opens a secure conversation, like Session (5)', 158),
         ('its name: Transport Layer Security (4)', 210)]
for t, y in notes:
    d.arrow(394, y - 4, 428, y - 4, RED)
    d.text(436, y, t, 12.5, INK, 600)
d.text(30, 266, 'In TCP/IP it is simply Application: TLS runs on top of TCP as a library inside the app', 12.5, NAVY, 700)
d.text(30, 288, '(curl 8.16.0 on the Mac links OpenSSL/3.5.5). OSI is a teaching model; real protocols do not always fit it.', 12, MIST, 600)
d.save(OUT, '10-where-tls-sits.svg')

# 11. L4 vs L7 load balancers
d = D(960, 440, 'An L4 load balancer reads only the outside; an L7 one opens TLS and reads the HTTP request')
for side in (0, 1):
    x0 = 30 if side == 0 else 500
    d.text(x0, 88, 'L4 (layer 4): IP and port only' if side == 0 else 'L7 (layer 7): reads the request', 13.5,
           NAVY, 800)
    x = chips(d, x0, 100, [('IP 57.144.x.x', WHITE, BLUE, NAVY), ('port 443', WHITE, BLUE, NAVY)])
    if side == 0:
        d.chip(x, 100, 430 - (x - x0), 30, 'encrypted: cannot read', BAND, LINE, MIST, 11.5, True, 600)
        d.card(x0, 156, 430, 58, 'L4 load balancer', ['picks a server from IP + port'], ICE2, BLUE, mono=False, tsize=13.5, lsize=11.5)
        for k in range(3):
            d.chip(x0 + k * 148, 262, 134, 34, f'server {k + 1}', WHITE, LINE, INK, 12, False, 700)
            d.arrow(x0 + 215, 216, x0 + k * 148 + 67, 258, BLUE, w=1.6)
        d.text(x0, 324, 'Very fast, but it does not know which page you asked for.', 12, MIST, 600)
    else:
        d.chip(x, 100, 430 - (x - x0), 30, 'GET /reels/...', RED2, RED, RED, 11.5, True, 700)
        d.card(x0, 156, 430, 58, 'L7 load balancer', ['opens TLS, reads the HTTP path, host, headers'], ICE2, BLUE,
               mono=False, tsize=13.5, lsize=11.5)
        d.chip(x0, 262, 200, 34, 'reels servers', RED2, RED, RED, 12, False, 700)
        d.chip(x0 + 230, 262, 200, 34, 'messages servers', WHITE, LINE, INK, 12, False, 700)
        d.arrow(x0 + 150, 216, x0 + 100, 258, RED, w=1.6)
        d.arrow(x0 + 280, 216, x0 + 330, 258, BLUE, w=1.6)
        d.text(x0 + 100, 316, '/reels/...', 11.5, RED, 700, 'middle', True)
        d.text(x0 + 330, 316, '/direct/...', 11.5, BLUE, 700, 'middle', True)
        d.text(x0, 344, 'Server groups are an EXAMPLE.', 12, MIST, 600)
d.line(30, 366, 930, 366, LINE, 1.4, True)
d.text(30, 394, 'AWS: Network Load Balancer = layer 4 · Application Load Balancer = layer 7 (AWS docs).', 12.5, INK, 700)
d.text(30, 418, 'Instagram (Meta) has both: L4 balancers (Katran) in front of L7 balancers, then the servers.', 12.5, INK, 600)
d.save(OUT, '11-l4-vs-l7.svg')

# 12. firewall vs WAF
d = D(960, 340, 'A normal firewall checks IP and port; a WAF reads the whole HTTP request')
d.text(30, 88, 'Firewall (layers 3 and 4): the society gate guard', 13, NAVY, 800)
d.chip(30, 104, 420, 32, 'ALLOW   TCP   port 443', ICE2, BLUE, NAVY, 12.5, True, 700)
d.chip(30, 142, 420, 32, 'DENY    everything else', WHITE, LINE, INK, 12.5, True, 700)
d.text(30, 200, 'It sees addresses, ports and the protocol.', 12, MIST, 600)
d.text(30, 220, 'An attack hidden inside an allowed request to', 12, MIST, 600)
d.text(30, 240, 'port 443 passes straight through. (Rule: EXAMPLE)', 12, MIST, 600)
d.text(500, 88, 'WAF (layer 7): reads what is inside', 13, NAVY, 800)
d.box(500, 104, 430, 132, WHITE, LINE)
d.text(518, 130, 'Login (EXAMPLE)', 12.5, NAVY, 800)
d.chip(518, 142, 394, 28, 'username:  amit', WHITE, LINE, INK, 12, True, 600)
d.chip(518, 178, 394, 28, "password:  ' OR '1'='1", RED2, RED, RED, 12, True, 700)
d.text(518, 226, 'SQL typed into the password box', 11.5, RED, 700)
d.chip(780, 250, 150, 32, 'BLOCKED', RED, RED, WHITE, 13, False, 800)
d.text(500, 272, 'The WAF reads the request body and', 12, MIST, 600)
d.text(500, 292, 'spots SQL injection.', 12, MIST, 600)
d.text(30, 324, 'WAF = Web Application Firewall. SQL = Structured Query Language, the database\'s language.', 12.5, INK, 600)
d.save(OUT, '12-firewall-vs-waf.svg')

# 13. the outage, layer by layer
d = D(960, 480, '4 Oct 2021: debugging the outage from the bottom up')
d.text(30, 88, 'What the phone showed', 13, NAVY, 800)
checks = [('Application: DNS', 'instagram.com -> ?  (no answer)', 'x', RED2, RED),
          ('Internet', 'YouTube plays: IP works', 'ok', ICE2, BLUE),
          ('Link', 'WiFi full', 'ok', ICE2, BLUE)]
for i, (a, b, mark, f, s) in enumerate(checks):
    y = 104 + i * 64
    d.card(30, y, 300, 54, a, [b], f, s, mono=False, tsize=13, lsize=11.5)
    d.chip(340, y + 12, 50, 30, mark, s if mark == 'x' else WHITE, s, WHITE if mark == 'x' else BLUE, 13, True, 800)
d.text(30, 316, 'Check from the bottom: Link ok, Internet ok,', 12, MIST, 600)
d.text(30, 336, 'so the error shows up in DNS.', 12, MIST, 600)
d.text(450, 88, 'What had really happened (Meta, 5 Oct 2021)', 13, NAVY, 800)
chain = ['A maintenance command took down the backbone:', 'the network joining all of Meta\'s data centres.',
         'Rule of Meta\'s DNS servers: no data centres',
         '-> stop telling routers the way to us.',
         'Routing tables lost the lines to Meta\'s DNS servers.',
         'The DNS servers were running, but no road led to them.']
for k in range(3):
    y = 104 + k * 78
    d.box(450, y, 480, 62, WHITE, BLUE if k < 2 else RED)
    d.text(468, y + 26, chain[2 * k], 12.5, INK, 600)
    d.text(468, y + 46, chain[2 * k + 1], 12.5, INK, 600)
    if k < 2:
        d.arrow(690, y + 64, 690, y + 76, BLUE)
d.chip(450, 350, 230, 34, 'DNS failing = the symptom', WHITE, RED, RED, 12.5, False, 800)
d.chip(700, 350, 230, 34, 'routing = the cause', RED2, RED, RED, 12.5, False, 800)
d.text(30, 420, 'About 9:10 PM to 2:58 AM IST: WhatsApp, Instagram and Facebook down for about six hours.', 12.5, INK, 600)
d.text(30, 442, 'Resolvers kept asking: Cloudflare saw 30x more DNS queries than usual. The routes were BGP announcements.', 12, MIST, 600)
d.text(30, 464, 'Sources: Meta Engineering, "More details about the October 4 outage"; Cloudflare blog, 4 Oct 2021.', 12, MIST, 600)
d.save(OUT, '13-outage-debug.svg')

# 14. switch vs router
d = D(960, 400, 'A switch works inside one network by MAC; a router joins networks by IP')
d.text(30, 88, 'Switch: Link layer (OSI layer 2)', 13, NAVY, 800)
d.card(150, 104, 170, 50, 'Switch', ['MAC -> port table'], ICE2, BLUE, mono=False, tsize=13, lsize=11.5)
for k in range(3):
    x = 30 + k * 150
    d.chip(x, 200, 130, 30, f'laptop {k + 1}', WHITE, LINE, INK, 12, False, 700)
    d.line(235, 154, x + 65, 200, BLUE, 1.6)
tab = [('...53:0a', 'port 1'), ('...53:0b', 'port 2'), ('...53:0c', 'port 3')]
for k, (m, p) in enumerate(tab):
    d.chip(30, 248 + k * 30, 200, 26, f'{m}  ->  {p}', BAND if k else RED2, LINE if k else RED, NAVY if k else RED, 11.5, True, 600)
d.text(244, 266, 'A frame to ...53:0a goes', 12, MIST, 600)
d.text(244, 286, 'out of port 1 only.', 12, MIST, 600)
d.text(500, 88, 'Router: Internet layer (OSI layer 3)', 13, NAVY, 800)
d.card(500, 120, 130, 56, 'Home network', ['192.168.1.x'], WHITE, LINE, mono=False, tsize=12.5, lsize=11.5)
d.card(800, 120, 130, 56, 'ISP network', ['the internet'], WHITE, LINE, mono=False, tsize=12.5, lsize=11.5)
d.card(660, 120, 110, 56, 'Router', ['reads the IP'], ICE2, BLUE, mono=False, tsize=13, lsize=11.5)
d.arrow(632, 148, 656, 148, BLUE)
d.arrow(772, 148, 796, 148, BLUE)
d.chip(500, 200, 430, 30, 'to 57.144.x.x  ->  send it towards the ISP', RED2, RED, RED, 11.5, True, 700)
d.text(500, 266, 'It looks up the destination IP in its routing', 12, MIST, 600)
d.text(500, 286, 'table and puts the packet in a new frame.', 12, MIST, 600)
d.line(30, 340, 930, 340, LINE, 1.4, True)
d.runs(30, 372, [('MAC: changes at every hop', RED, 800), ('  (Link, layer 2)   ·   ', MIST, 600),
                 ('IP: the same end to end', BLUE, 800), ('  (Internet, layer 3; NAT at home is the exception)', MIST, 600)], 12.5)
d.save(OUT, '14-switch-vs-router.svg')

print('diagrams written to', OUT)
