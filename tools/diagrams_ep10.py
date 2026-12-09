"""Draws the Ep 10 (What Happens When You Type a URL?) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep10.py   (writes ep10-type-a-url/diagrams/*.svg)
Real: every time is from one page load in Chrome 145 (new profile, logged out, HTTP/3 off, home WiFi, Sat 28 Nov 2026,
10:28 AM IST, run 7), the DNS rows and TTLs (dig), the headers (curl), the certificate (openssl, 7 Dec 2026).
EXAMPLES: the +3 letter shift, the small numbers of the key share (2, 13, secrets 4 and 5), the attacker and its key
share 7, the replayed sign, the sessionid value."""
import os
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ep10-type-a-url', 'diagrams')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.svg'):
        os.remove(os.path.join(OUT, f))


def seq(d, BX, SX, y, right, title, sub, col=BLUE):
    """One message of a sequence diagram between two lifelines at x = BX and x = SX."""
    if right:
        d.arrow(BX + 4, y, SX - 6, y, col)
    else:
        d.arrow(SX - 4, y, BX + 6, y, col)
    mid = (BX + SX) / 2
    d.text(mid, y - 9, title, 13, col, 800, 'middle')
    if sub:
        d.text(mid, y + 19, sub, 11.5, MIST, 600, 'middle')


# 1. the whole road
d = D(960, 400, 'One Enter, about one second: the whole road (measured 28 Nov 2026)')
row1 = [('1  Address?', ['address or search', 'decided in Chrome']), ('2  https', ['HSTS: never http', 'decided in Chrome']),
        ('3  DNS', ['name -> IP address', ('5 ms', RED)]), ('4  TCP', ['handshake, port 443', ('40 ms', RED)]),
        ('5  TLS 1.3', ['key + certificate', ('43 ms', RED)])]
row2 = [('6  GET', ['the request,', 'headers, cookie']), ('7  Meta', ['edge -> data center', '-> app server']),
        ('8  301', ['redirect to www', ('253 ms', RED)]), ('9  200 + HTML', ['wait 301 ms,', 'download 346 ms']),
        ('10  Render', ['DOM, CSSOM, layout,', 'paint']), ]
for r, row in enumerate((row1, row2)):
    y = 84 + r * 128
    for i, (a, ls) in enumerate(row):
        x = 30 + i * 182
        d.card(x, y, 164, 82, a, ls, ICE2 if r == 0 else WHITE, BLUE if r == 0 else LINE, mono=False, tsize=13.5,
               lsize=11.5)
        if i < 4:
            d.arrow(x + 166, y + 41, x + 180, y + 41, BLUE)
d.path('M840 168 V190 H112 V206', BLUE)
d.chip(700, 330, 230, 34, 'first paint at 1,064 ms', RED2, RED, RED, 13, False, 800)
d.text(30, 338, 'Row 1 = finding and opening the road. Row 2 = asking, the server', 12.5, INK, 600)
d.text(30, 358, 'building the page, and the browser drawing it.', 12.5, INK, 600)
d.text(30, 386, 'Chrome 145, new profile, logged out, home WiFi, HTTP/3 off (TCP + TLS shown separately). Times are each step\'s own.',
       12, MIST, 600)
d.save(OUT, '01-the-road.svg')

# 2. the URL, address or search, and https
d = D(960, 350, 'Before anything is sent: Chrome reads the URL and picks https')
d.text(30, 86, 'The URL (Uniform Resource Locator)', 13, NAVY, 800)
d.box(30, 98, 440, 46, WHITE, LINE, 10)
x0, cw = 46, 9.6
parts = [('https://', MIST, 'not typed', 'added by Chrome'), ('instagram.com', BLUE, 'which server', 'the host'),
         ('/virat.kohli', RED, 'which page', 'the path')]
d.runs(x0, 127, [(p[0], p[1], 800) for p in parts], 16, mono=True)
x = x0
for t, col, a, b in parts:
    w = len(t) * cw
    d.bracket(x + 2, x + w - 2, 152, col)
    d.text(x + w / 2, 182, a, 12, col, 800, 'middle')
    d.text(x + w / 2, 200, b, 11.5, MIST, 600, 'middle')
    x += w
d.text(510, 86, 'Address or search?', 13, NAVY, 800)
d.chip(510, 98, 200, 30, 'instagram.com/virat.kohli', WHITE, LINE, INK, 11.5, True, 600)
d.arrow(712, 113, 734, 113, BLUE)
d.chip(738, 98, 192, 30, 'known ending .com: address', ICE2, BLUE, NAVY, 11.5, False, 700)
d.chip(510, 140, 200, 30, 'virat kohli', WHITE, LINE, INK, 11.5, True, 600)
d.arrow(712, 155, 734, 155, BLUE)
d.chip(738, 140, 192, 30, 'a space: Google search', WHITE, LINE, INK, 11.5, False, 700)
d.text(510, 196, 'Chromium\'s address-bar rule, read in its source code.', 12, MIST, 600)
d.line(30, 222, 930, 222, LINE, 1.4, True)
d.text(30, 252, 'Then http becomes https, still inside Chrome', 13, NAVY, 800)
d.chip(30, 266, 230, 32, 'http://instagram.com/...', WHITE, LINE, MIST, 12, True, 600)
d.line(44, 282, 246, 282, RED, 1.6)
d.arrow(264, 282, 296, 282, RED)
d.chip(300, 266, 240, 32, 'https://instagram.com/...', RED2, RED, RED, 12, True, 700)
d.text(570, 278, 'instagram.com is on Chrome\'s HSTS preload list', 12, INK, 600)
d.text(570, 296, '(HTTP Strict Transport Security): https only.', 12, INK, 600)
d.text(30, 332, 'Nothing has gone to Instagram yet: Chrome knows it is an address, and that it must use https.', 12.5, MIST, 600)
d.save(OUT, '02-url-and-https.svg')

# 3. DNS
d = D(960, 470, 'DNS: the memories first, the full walk only when nobody remembers')
d.text(30, 86, 'First, the memories (caches)', 13, NAVY, 800)
mem = [('1  Chrome\'s cache', 'recent answers it kept'), ('2  The operating system', 'Windows or macOS: its own memory'),
       ('3  The resolver', 'your ISP\'s, e.g. Jio or Airtel')]
for i, (a, b) in enumerate(mem):
    y = 100 + i * 70
    last = i == 2
    d.card(30, y, 270, 54, a, [b], RED2 if last else ICE2, RED if last else ICE, mono=False, tsize=13, lsize=11.5)
    if i < 2:
        d.arrow(165, y + 56, 165, y + 68, BLUE)
d.text(30, 336, 'This load: the resolver remembered it.', 12.5, RED, 800)
d.text(30, 356, 'Answer in 5 ms.', 12.5, RED, 800)
d.text(360, 86, 'Only if no one remembers: the resolver asks, top down', 13, NAVY, 800)
walk = [('Root server', 'a to m.root-servers.net', ['"I don\'t keep every name.', 'For .com, ask the .com servers."']),
        ('The .com servers', 'run by Verisign', ['"instagram.com? Ask Instagram\'s', 'name servers: a.ns ... d.ns.instagram.com"']),
        ('Instagram\'s name server', 'run by Meta', ['"Here is the address."', 'It comes with a TTL of 60 s.'])]
for i, (a, b, ls) in enumerate(walk):
    y = 100 + i * 70
    d.card(360, y, 230, 54, a, [b], WHITE, BLUE, mono=False, tsize=13, lsize=11.5)
    d.text(606, y + 23, ls[0], 12, INK, 600)
    d.text(606, y + 41, ls[1], 12, INK, 600)
    if i < 2:
        d.arrow(475, y + 56, 475, y + 68, BLUE)
d.path('M302 254 H330 V127 H354', MIST, dash=True)
d.line(360, 312, 930, 312, LINE, 1.4, True)
d.text(360, 336, 'Every answer carries a TTL (Time To Live): how long to remember it.', 12.5, NAVY, 700)
d.box(360, 350, 280, 30, WHITE, LINE, 6)
d.text(378, 370, 'com.'.ljust(16) + 'NS'.ljust(4) + '172800', 12, INK, 600, mono=True)
d.text(656, 370, '172,800 s = 2 days', 12.5, BLUE, 800)
d.box(360, 390, 280, 30, RED2, RED, 6)
d.text(378, 410, 'instagram.com.'.ljust(16) + 'A'.ljust(4) + '60', 12, RED, 700, mono=True)
d.text(656, 410, '60 seconds only', 12.5, RED, 800)
d.text(30, 446, 'A short TTL lets Meta choose, every minute, which server to hand you. DNS = Domain Name System; IP = Internet Protocol.',
       12, MIST, 600)
d.save(OUT, '03-dns.svg')

# 4. TCP
d = D(960, 440, 'TCP: three messages on port 443, one round trip of 40 ms')
BX, SX = 200, 780
d.card(BX - 110, 72, 220, 40, 'Laptop (Chrome)', [], ICE2, ICE, mono=False, tsize=13.5)
d.card(SX - 130, 72, 260, 40, 'Instagram\'s server, Chennai', [], ICE2, ICE, mono=False, tsize=13.5)
d.line(BX, 114, BX, 290, LINE, 2)
d.line(SX, 114, SX, 290, LINE, 2)
seq(d, BX, SX, 152, True, 'SYN', 'Synchronize: "I want to connect" (to port 443)')
seq(d, BX, SX, 208, False, 'SYN-ACK', 'Acknowledgement: "got it, yes, come"')
seq(d, BX, SX, 264, True, 'ACK', '"OK"')
d.path(f'M{BX - 22} 152 h-10 v56 h10', BLUE, head=False)
d.text(BX - 40, 172, 'one round', 12.5, NAVY, 800, 'end')
d.text(BX - 40, 190, 'trip: 40 ms', 12.5, RED, 800, 'end')
d.text(30, 322, 'The road the first packet took:', 12.5, NAVY, 800)
road = [('home WiFi router', WHITE, LINE, INK), ('your ISP\'s network', WHITE, LINE, INK), ('Meta\'s network', WHITE, LINE, INK),
        ('...-maa5.fbcdn.net (Chennai)', RED2, RED, RED)]
x = 30
for i, (t, f, s, c) in enumerate(road):
    w = 238 if i == 3 else 180
    d.chip(x, 334, w, 30, t, f, s, c, 11.5, i == 3, 700)
    if i < 3:
        d.arrow(x + w + 2, 349, x + w + 26, 349, BLUE)
    x += w + 30
d.text(30, 396, 'Port 443 = the flat number of the https program on that server; the IP address is the building\'s address.',
       12.5, INK, 600)
d.text(30, 418, 'TCP = Transmission Control Protocol: it numbers the packets, sends lost ones again and puts them back in order.',
       12, MIST, 600)
d.save(OUT, '04-tcp.svg')

# 5. a key, with the +3 example
d = D(960, 290, 'Encryption: scramble with a secret number, the key (EXAMPLE: the key is 3)')
d.chip(30, 92, 110, 50, 'HI', WHITE, NAVY, NAVY, 22, True, 800)
d.arrow(144, 117, 330, 117, BLUE, 'shift each letter 3 ahead', lcol=NAVY, lsize=12, ldy=-12)
d.chip(334, 92, 110, 50, 'KL', RED2, RED, RED, 22, True, 800)
d.arrow(448, 117, 634, 117, BLUE, 'shift each letter 3 back', lcol=NAVY, lsize=12, ldy=-12)
d.chip(638, 92, 110, 50, 'HI', WHITE, NAVY, NAVY, 22, True, 800)
d.text(237, 140, 'H -> K, I -> L', 12, MIST, 600, 'middle')
d.text(772, 112, 'Only someone who', 12.5, INK, 600)
d.text(772, 132, 'knows 3 can turn KL', 12.5, INK, 600)
d.text(772, 152, 'back into HI.', 12.5, INK, 600)
d.line(30, 178, 930, 178, LINE, 1.4, True)
d.text(30, 206, 'Real keys are huge numbers (AES keys are 128 to 256 bits), and the scrambling is far harder than a shift.', 12.5, INK, 600)
d.runs(30, 234, [('The problem: ', RED, 800), ('Chrome and Instagram need the same key. Sent on the road, the key can be read', INK, 600)],
       12.5)
d.text(30, 256, 'by anyone, like everything else on the road.', 12.5, INK, 600)
d.save(OUT, '05-a-key.svg')

# 6. the key share with small numbers
d = D(960, 530, 'The key is never sent: both sides make it, with key shares (EXAMPLE: small numbers)')
d.chip(320, 74, 320, 34, 'public: 2 and 13 (everyone may see them)', BAND, LINE, NAVY, 12.5, False, 800)
d.text(30, 140, 'Chrome', 14, NAVY, 800)
d.text(930, 140, 'Instagram', 14, NAVY, 800, 'end')
L, R, W = 30, 630, 300
rows = [(156, 'secret 4 (never sent)', 'secret 5 (never sent)', True),
        (198, '2⁴ = 2 × 2 × 2 × 2 = 16', '2⁵ = 32', False),
        (240, '16 ÷ 13: remainder 3', '32 ÷ 13: remainder 6', False)]
for y, a, b, hot in rows:
    d.chip(L, y, W, 32, a, RED2 if hot else WHITE, RED if hot else LINE, RED if hot else INK, 12.5, False, 800 if hot else 600)
    d.chip(R, y, W, 32, b, RED2 if hot else WHITE, RED if hot else LINE, RED if hot else INK, 12.5, False, 800 if hot else 600)
d.arrow(L + W + 4, 304, R - 6, 304, BLUE, 'Chrome\'s key share: 3', lcol=NAVY, lsize=12.5)
d.arrow(R - 4, 344, L + W + 6, 344, BLUE, 'Instagram\'s key share: 6', lcol=NAVY, lsize=12.5)
d.chip(L, 378, W, 32, '6⁴ = 1296 = 99 × 13 + 9', WHITE, LINE, INK, 12.5, False, 600)
d.chip(R, 378, W, 32, '3⁵ = 243 = 18 × 13 + 9', WHITE, LINE, INK, 12.5, False, 600)
d.chip(L, 420, W, 36, 'key = 9', ICE2, BLUE, NAVY, 14, False, 800)
d.chip(R, 420, W, 36, 'key = 9', ICE2, BLUE, NAVY, 14, False, 800)
d.card(355, 380, 250, 76, 'The watcher on the road', ['sees 2, 13, 3 and 6', ('no 4, no 5: no 9', RED)], WHITE, RED,
       mono=False, tsize=13, lsize=12)
d.text(30, 488, 'Rule: take the other side\'s key share to the power of your own secret, then the remainder after ÷ 13.', 12.5, INK, 600)
d.text(30, 510, 'Real TLS uses X25519: the same idea on a curve, with a secret of about 77 digits. Nobody can try them all.',
       12, MIST, 600)
d.save(OUT, '06-key-share.svg')

# 7. the attacker in the middle
d = D(960, 310, 'The question the key share leaves open: who sent the 6? (EXAMPLE)')
d.card(30, 92, 180, 60, 'Chrome', ['makes a key with', 'whoever answered'], ICE2, ICE, mono=False, tsize=14, lsize=11.5)
d.card(420, 92, 200, 60, 'Attacker in the middle', ['e.g. a router on the road'], RED2, RED, tcol=RED, mono=False, tsize=13.5,
       lsize=11.5)
d.card(750, 92, 180, 60, 'Instagram', ['the real server'], ICE2, ICE, mono=False, tsize=14, lsize=11.5)
d.arrow(746, 112, 624, 112, BLUE, 'key share 6', lcol=NAVY, lsize=12)
d.arrow(416, 112, 214, 112, RED, 'key share 7: "I\'m Instagram"', lcol=RED, lsize=12)
d.arrow(214, 138, 416, 138, MIST, 'key share 3', lcol=MIST, lsize=11.5, ldy=24)
d.text(30, 214, 'Chrome would make the key with the attacker, who could then open, read and change everything.', 12.5, INK, 600)
d.line(30, 236, 930, 236, LINE, 1.4, True)
d.runs(30, 264, [('The fix: ', BLUE, 800), ('Instagram also sends its certificate and a digital signature that only its private', INK, 600)],
       12.5)
d.text(30, 286, 'key can make. The attacker can copy the certificate, but it cannot make the signature.', 12.5, INK, 600)
d.save(OUT, '07-attacker.svg')

# 8. the certificate and the signature
d = D(960, 470, 'The certificate says who; the signature proves it')
d.box(30, 76, 400, 236, WHITE, NAVY, 12)
d.text(48, 102, 'CERTIFICATE (read 7 Dec 2026)', 12.5, NAVY, 800)
cert = [('name', '*.instagram.com, also instagram.com'), ('owner', 'Meta Platforms, Inc.'),
        ('issued by', 'DigiCert (a Certificate Authority)'), ('public key', 'printed for everyone')]
for i, (k, v) in enumerate(cert):
    y = 116 + i * 38
    d.text(48, y + 20, k, 11.5, MIST, 700)
    d.chip(140, y, 272, 30, v, RED2 if k == 'public key' else BAND, RED if k == 'public key' else LINE,
           RED if k == 'public key' else INK, 11.5, False, 700)
d.chip(140, 270, 272, 30, 'DigiCert\'s sign on the card', ICE2, BLUE, NAVY, 11.5, False, 700)
d.text(470, 96, 'On Instagram\'s server', 13, NAVY, 800)
d.card(470, 108, 200, 62, 'Private key', ['secret number,', 'never leaves the servers'], RED2, RED, tcol=RED, mono=False,
       tsize=13.5, lsize=11.5)
d.arrow(672, 139, 726, 139, RED, 'signs', lcol=RED, lsize=11.5)
d.card(730, 108, 200, 62, 'Signature', ['over all the handshake', 'messages so far'], WHITE, BLUE, mono=False, tsize=13.5,
       lsize=11.5)
d.text(470, 214, 'In Chrome', 13, NAVY, 800)
d.card(470, 226, 200, 62, 'Public key', ['taken from the', 'certificate'], WHITE, BLUE, mono=False, tsize=13.5, lsize=11.5)
d.arrow(672, 257, 726, 257, BLUE, 'checks', lcol=BLUE, lsize=11.5)
d.card(730, 226, 200, 62, 'Match', ['made with Instagram\'s', 'private key'], ICE2, BLUE, mono=False, tsize=13.5, lsize=11.5)
d.arrow(830, 172, 830, 222, BLUE)
d.text(838, 202, 'travels', 11.5, MIST, 600)
d.arrow(432, 257, 466, 257, MIST)
d.line(30, 334, 930, 334, LINE, 1.4, True)
d.runs(30, 362, [('Private key', RED, 800), (' = the only thing that can make the sign (the phone that gets your OTP; the company\'s stamp).', INK, 600)],
       12.5)
d.runs(30, 386, [('Public key', BLUE, 800), (' = its partner: checks a sign, can never make a new one (the stamp\'s sample everyone has).', INK, 600)],
       12.5)
d.text(30, 414, 'The data key does not come from these keys: it comes from the key shares (diagram 6). These keys only prove identity.',
       12, MIST, 600)
d.text(30, 436, 'OTP = One Time Password. The * covers exactly one label (www), so the bare instagram.com is listed on its own too.',
       12, MIST, 600)
d.save(OUT, '08-certificate-signature.svg')

# 9. three attacks that fail
d = D(960, 390, 'Three ways to fake Instagram, and why each one fails')
cols = [('Copies the certificate', ['it has the card, not the private key,', 'so it cannot make', 'the signature'],
         'Chrome closes the connection'),
        ('Replays yesterday\'s sign', ['today\'s messages carry Chrome\'s', 'new random number, so', 'the old sign does not match'],
         'Chrome closes the connection'),
        ('Makes its own certificate', ['for instagram.com, with its own', 'public key: no DigiCert sign on it,', 'DigiCert won\'t issue that'],
         '"Your connection is not private"')]
for i, (a, b, res) in enumerate(cols):
    x = 30 + i * 310
    d.text(x, 88, f'{i + 1}', 15, RED, 800)
    d.card(x, 98, 280, 50, a, [], WHITE, RED, tcol=RED, mono=False, tsize=13.5)
    d.arrow(x + 140, 150, x + 140, 164, MIST)
    d.card(x, 168, 280, 92, 'But', b, WHITE, LINE, mono=False, tsize=12.5, lsize=11.5)
    d.arrow(x + 140, 262, x + 140, 276, MIST)
    d.chip(x, 280, 280, 32, res, RED2, RED, RED, 12, False, 800)
d.text(30, 344, 'Chrome\'s trusted list holds DigiCert\'s public key, which checks DigiCert\'s sign on the card (simplified: an', 12, MIST, 600)
d.text(30, 364, 'intermediate, DigiCert Global G2 TLS RSA SHA256 2020 CA1, signed by the root in the list, DigiCert Global Root G2).',
       12, MIST, 600)
d.save(OUT, '09-three-attacks.svg')

# 10. TLS 1.3 in one round trip
d = D(960, 480, 'TLS 1.3 with Instagram: everything in one round trip, 43 ms')
BX, SX = 220, 790
d.card(BX - 110, 72, 220, 40, 'Chrome', [], ICE2, ICE, mono=False, tsize=13.5)
d.card(SX - 130, 72, 260, 40, 'Instagram\'s server, Chennai', [], ICE2, ICE, mono=False, tsize=13.5)
d.line(BX, 114, BX, 404, LINE, 2)
d.line(SX, 114, SX, 404, LINE, 2)
seq(d, BX, SX, 150, True, 'ClientHello', 'Chrome\'s key share + a new random number')
seq(d, BX, SX, 206, False, 'ServerHello', 'Instagram\'s key share: both sides can now make the key')
d.line(BX, 234, SX, 234, RED, 1.6, True)
d.text((BX + SX) / 2, 250, 'from here on, everything is encrypted', 11.5, RED, 700, 'middle')
seq(d, BX, SX, 282, False, 'Certificate + CertificateVerify', 'the ID card + the signature over all messages so far')
seq(d, BX, SX, 334, False, 'Finished', 'a check over every message')
seq(d, BX, SX, 384, True, 'Finished + GET /virat.kohli', 'the first request goes right along', RED)
d.path(f'M{BX - 22} 150 h-10 v184 h10', BLUE, head=False)
d.text(BX - 40, 234, 'one round', 12.5, NAVY, 800, 'end')
d.text(BX - 40, 252, 'trip:', 12.5, NAVY, 800, 'end')
d.text(BX - 40, 270, '43 ms', 12.5, RED, 800, 'end')
d.text(30, 438, 'Key shares -> the secret key. Certificate + signature -> really Instagram. TLS = Transport Layer Security.',
       12.5, INK, 600)
d.text(30, 460, 'Real values of this load: TLS 1.3, key exchange X25519MLKEM768, data lock AES-128-GCM.', 12, MIST, 600)
d.save(OUT, '10-tls-round-trip.svg')

# 11. TCP + TLS vs QUIC
d = D(960, 290, 'HTTP/3 runs on QUIC: the connection and the key in one round trip')
S = 640 / 83
x0 = 250
d.text(30, 108, 'HTTP/3 off: TCP, then TLS', 12.5, NAVY, 800)
d.chip(x0, 88, 40 * S - 2, 34, 'TCP 40', WHITE, BLUE, NAVY, 12.5, True, 800)
d.chip(x0 + 40 * S, 88, 43 * S - 2, 34, 'TLS 43', ICE2, BLUE, NAVY, 12.5, True, 800)
d.text(x0 + 83 * S + 8, 110, '83 ms', 12.5, NAVY, 800)
d.text(30, 168, 'HTTP/3 on: QUIC', 12.5, NAVY, 800)
d.chip(x0, 148, 43 * S - 2, 34, 'QUIC 43', RED2, RED, RED, 12.5, True, 800)
d.text(x0 + 43 * S + 8, 170, '43 ms: 2 round trips -> 1', 12.5, RED, 800)
d.text(30, 222, 'QUIC\'s first message carries both the "let\'s connect" and the key share. QUIC is a name, said "quick".', 12.5, INK, 600)
d.text(30, 244, 'Measured the same morning: QUIC 42.1-44.2 ms (runs 1-4), TCP + TLS 82.7 ms (run 7). The rest of the timings', 12, MIST, 600)
d.text(30, 264, 'in these notes are from run 7, with HTTP/3 off, so that TCP and TLS show up as separate steps.', 12, MIST, 600)
d.save(OUT, '11-tcp-tls-vs-quic.svg')

# 12. the request in its wrappers
d = D(960, 380, 'The request travels wrapped: an HTTP letter, in a TLS lock, in a TCP/IP box')
d.box(30, 78, 540, 236, ICE2, BLUE, 12)
d.text(48, 102, 'BOX (TCP + IP): to Instagram\'s IP address, port 443', 12.5, NAVY, 800)
d.box(52, 116, 496, 180, BAND, BLUE, 10)
d.text(70, 140, 'LOCK (TLS): everything inside is encrypted', 12.5, BLUE, 800)
d.box(74, 154, 452, 126, WHITE, LINE, 8)
d.text(92, 178, 'LETTER (HTTP)', 12, RED, 800)
d.text(92, 202, 'GET /virat.kohli', 12.5, NAVY, 700, mono=True)
d.text(92, 224, 'Host: instagram.com', 12.5, INK, 600, mono=True)
d.text(92, 246, 'Cookie: sessionid=8f3a...c21', 12.5, INK, 600, mono=True)
d.text(92, 268, '(the cookie value is an EXAMPLE)', 11, MIST, 600)
d.text(610, 102, 'On the road', 13, NAVY, 800)
for k in range(3):
    y = 118 + k * 46
    d.chip(610, y, 120, 32, f'router {k + 1}', WHITE, LINE, INK, 12, False, 700)
    d.text(744, y + 21, 'reads the label only', 12, BLUE, 600)
    if k < 2:
        d.arrow(670, y + 33, 670, y + 44, MIST)
d.text(610, 278, 'The letter inside the lock:', 12.5, RED, 800)
d.text(610, 298, 'no router can read it.', 12.5, RED, 800)
d.text(30, 344, 'Inside out: HTTP letter, TLS lock, TCP/IP box. Wrappers one inside another are called layers.', 12.5, INK, 600)
d.text(30, 366, 'GET = "give me this page"; Host = which website; the cookie carries the session ID that says who you are.', 12, MIST, 600)
d.save(OUT, '12-wrappers.svg')

# 13. inside Meta
d = D(960, 330, 'Where the request goes inside Meta')
stops = [('Chrome', ['your laptop']), ('Edge server', ['Chennai: near users', ('handshakes end here', RED)]),
         ('Meta\'s network', ['its own lines to', 'the data center']), ('Data center', ['thousands of', 'servers']),
         ('Load balancer', ['spreads requests', 'over servers']), ]
for i, (a, ls) in enumerate(stops):
    x = 30 + i * 182
    lit = i == 1
    d.card(x, 84, 160, 78, a, ls, RED2 if lit else WHITE, RED if lit else BLUE, mono=False, tsize=13.5, lsize=11.5)
    if i < 4:
        d.arrow(x + 162, 123, x + 180, 123, BLUE)
d.path('M840 164 V186 H760', BLUE)
d.card(560, 172, 196, 56, 'App server', ['builds your page'], ICE2, BLUE, mono=False, tsize=13.5, lsize=11.5)
d.text(30, 196, 'Both handshakes only went as far as the edge,', 12.5, INK, 600)
d.text(30, 216, 'so each took about 40 ms.', 12.5, INK, 600)
d.line(30, 252, 930, 252, LINE, 1.4, True)
d.text(30, 280, 'Edge server = a Meta server placed near the users (a PoP, Point of Presence). The answer comes back the same way.',
       12.5, INK, 600)
d.text(30, 304, 'Meta: edge proxies end the user\'s connection and forward the request to a data center (Naseer et al., SIGCOMM 2020).',
       12, MIST, 600)
d.save(OUT, '13-inside-meta.svg')

# 14. the two answers
d = D(960, 520, 'The two answers: a 301 to www, then the 200 with the page (curl, 28 Nov 2026)')
d.box(30, 76, 560, 94, NAVY, NAVY, 10)
for i, t in enumerate(['HTTP/2 301', 'location: https://www.instagram.com/virat.kohli', 'content-length: 0']):
    d.text(48, 102 + i * 24, t, 12.5, ICE if i else WHITE, 700 if i == 0 else 600, mono=True)
notes1 = [('301 = Moved Permanently: a redirect', NAVY, 800), ('253 ms, only because www was not typed', RED, 700),
          ('next: same connection, no new handshake', MIST, 600)]
for i, (t, c, w) in enumerate(notes1):
    d.text(612, 102 + i * 24, t, 12, c, w)
d.box(30, 190, 560, 118, NAVY, NAVY, 10)
d.text(48, 216, 'HTTP/2 200', 12.5, WHITE, 700, mono=True)
d.text(48, 240, 'content-encoding: zstd', 12.5, ICE, 600, mono=True)
d.runs(48, 264, [('cache-control: private, no-cache, ', ICE, 600), ('no-store', '#ff8a8e', 800), (', must-revalidate', ICE, 600)],
       12, mono=True)
d.text(48, 288, 'strict-transport-security: max-age=31536000; preload; ...', 12, ICE, 600, mono=True)
notes2 = [('200 = OK: "here is the page"', NAVY, 800), ('zstd = compressed, like a zip file', INK, 600),
          ('no-store = keep no copy of it', RED, 700), ('HSTS: https only, 31,536,000 s = 365 days', INK, 600)]
for i, (t, c, w) in enumerate(notes2):
    d.text(612, 216 + i * 24, t, 12, c, w)
d.text(30, 350, 'The HTML (HyperText Markup Language): the code the page is built from', 13, NAVY, 800)
S = 880 / 806
d.chip(40, 364, 806 * S, 34, '806 KB of HTML (806,072 bytes) after unpacking', BAND, LINE, NAVY, 12.5, False, 700)
d.chip(40, 410, 133.5 * S, 34, '133 KB', RED2, RED, RED, 12.5, False, 800)
d.text(40 + 133.5 * S + 14, 432, 'on the wire (133,496 bytes): about one sixth, thanks to zstd', 12.5, RED, 700)
d.text(30, 474, 'Cookie values are cut. The set-cookie, content-type and other headers are left out here. KB = kilobytes.', 12, MIST, 600)
d.text(30, 496, 'The 301 came at 341 ms; the www request left at 355 ms on the same connection (the certificate covers both names).',
       12, MIST, 600)
d.save(OUT, '14-two-answers.svg')

# 15. rendering
d = D(960, 500, 'From HTML to pixels: DOM, CSSOM, render tree, layout, paint')
d.chip(30, 84, 90, 34, 'HTML', WHITE, LINE, INK, 13, True, 700)
d.arrow(122, 101, 146, 101, BLUE)
d.chip(150, 84, 120, 34, 'DOM', ICE2, BLUE, NAVY, 13, True, 800)
d.chip(30, 140, 90, 34, 'CSS', WHITE, LINE, INK, 13, True, 700)
d.arrow(122, 157, 146, 157, BLUE)
d.chip(150, 140, 120, 34, 'CSSOM', ICE2, BLUE, NAVY, 13, True, 800)
d.path('M272 101 H292 V122 H314', BLUE)
d.path('M272 157 H292 V136 H314', BLUE, head=False)
d.card(318, 100, 150, 58, 'Render tree', ['what is shown + style'], WHITE, BLUE, mono=False, tsize=13.5, lsize=11.5)
d.arrow(470, 129, 494, 129, BLUE)
d.card(498, 100, 130, 58, 'Layout', ['where, how big'], WHITE, BLUE, mono=False, tsize=13.5, lsize=11.5)
d.arrow(630, 129, 654, 129, BLUE)
d.card(658, 100, 120, 58, 'Paint', ['fill the pixels'], WHITE, BLUE, mono=False, tsize=13.5, lsize=11.5)
d.arrow(780, 129, 804, 129, RED)
d.card(808, 100, 122, 58, '1.06 s', ['first paint'], RED2, RED, tcol=RED, mono=False, tsize=14, lsize=11.5)
d.text(30, 204, 'CSS is render-blocking: nothing is drawn until the CSS is in, or you would first see a page without its design.',
       12, RED, 700)
d.line(30, 222, 930, 222, LINE, 1.4, True)
d.text(30, 250, 'The DOM of the profile: boxes inside boxes (simplified)', 13, NAVY, 800)
d.chip(395, 262, 170, 30, 'page', NAVY, NAVY, WHITE, 12.5, False, 800)
kids = [(110, 'profile header', ICE2, BLUE, NAVY), (395, 'posts grid', ICE2, BLUE, NAVY), (680, 'hidden menu', WHITE, MIST, MIST)]
for x, t, f, s, c in kids:
    d.line(480, 292, x + 85, 322, BLUE if t != 'hidden menu' else MIST, 1.6)
    d.chip(x, 322, 170, 30, t, f, s, c, 12.5, False, 800)
for k, t in enumerate(['photo', 'name', 'Follow']):
    x = 30 + k * 112
    d.line(195, 352, x + 50, 384, BLUE, 1.4)
    d.chip(x, 384, 100, 28, t, WHITE, LINE, INK, 11.5, False, 700)
for k in range(3):
    x = 380 + k * 70
    d.line(480, 352, x + 30, 384, BLUE, 1.4)
    d.chip(x, 384, 60, 28, 'post', WHITE, LINE, INK, 11.5, False, 700)
d.text(765, 400, 'not shown, so not in', 11.5, RED, 700, 'middle')
d.text(765, 418, 'the render tree', 11.5, RED, 700, 'middle')
d.text(380, 436, 'layout: rows of 3 posts', 11.5, MIST, 700)
d.text(30, 468, 'DOM = Document Object Model. CSS = Cascading Style Sheets (the design). CSSOM = CSS Object Model.', 12, MIST, 600)
d.text(30, 488, 'JavaScript, the code that runs the page, and the photos are fetched alongside: more than 60 requests in all.', 12, MIST, 600)
d.save(OUT, '15-render.svg')

# 16. where the second goes
d = D(960, 470, 'Where the second goes: one load, to scale (ms after Enter)')
S = 880 / 1100
X0 = 40


def px(ms):
    return X0 + ms * S


segs = [(0, 4.7, '', ICE2, BLUE, NAVY), (4.7, 44.9, '', ICE2, BLUE, NAVY), (44.9, 87.4, '', ICE, BLUE, NAVY),
        (87.5, 340.9, '301: 253', RED2, RED, RED), (340.9, 354.9, '', BAND, LINE, MIST),
        (354.9, 655.8, 'wait: 301', WHITE, BLUE, NAVY), (655.8, 1001.9, 'HTML: 346', ICE2, BLUE, NAVY),
        (1001.9, 1064, '', BAND, LINE, MIST)]
for a, b, t, f, s, c in segs:
    w = max((b - a) * S - 1.5, 1.5)
    if t:
        d.chip(px(a), 138, w, 40, t, f, s, c, 12.5, True, 800)
    else:
        d.box(px(a), 138, w, 40, f, s, 3)
d.bracket(px(0), px(87.4), 126, NAVY, down=False)
d.text(px(0), 104, 'DNS + TCP + TLS: 88 ms (8 %)', 12.5, NAVY, 800)
d.bracket(px(354.9), px(1001.9), 126, BLUE, down=False)
d.text((px(354.9) + px(1001.9)) / 2, 112, 'request -> whole HTML: 647 ms (61 %)', 12.5, BLUE, 800, 'middle')
ticks = [(0, '0'), (87.4, '87'), (340.9, '341'), (655.8, '656'), (1001.9, '1,002'), (1064, '1,064')]
for ms, t in ticks:
    d.line(px(ms), 180, px(ms), 188, MIST, 1.2)
    d.text(px(ms), 204, t, 11, MIST, 700, 'middle', True)
d.text(px(1064) - 4, 226, 'first paint', 11.5, RED, 800, 'end')
d.runs(30, 252, [('DNS 5 · TCP 40 · TLS 43', NAVY, 800), (' (the small blocks on the left) · grey = following the redirect, then parsing', MIST, 600)],
       12)
d.line(30, 274, 930, 274, LINE, 1.4, True)
d.text(30, 302, 'Inside the 301 ms wait: the first byte, the start of the answer (TTFB = Time To First Byte)', 13, NAVY, 800)
S2 = 2.0
d.chip(40, 318, 40 * S2 - 2, 36, '40', WHITE, BLUE, NAVY, 12.5, True, 800)
d.chip(40 + 40 * S2, 318, 260.7 * S2 - 2, 36, 'about 260 inside Instagram', RED2, RED, RED, 12.5, False, 800)
d.text(40 + 300.9 * S2 + 14, 341, 'first byte after 301 ms', 12.5, NAVY, 800)
d.text(40, 376, 'one round trip', 11.5, MIST, 700)
d.text(40 + 40 * S2 + 4, 376, 'edge -> data center -> page built', 11.5, MIST, 700)
d.text(30, 416, 'The handshakes are under 10 % of the second; the biggest part is the page coming from Instagram.', 12.5, INK, 600)
d.text(30, 440, 'Chrome 145, new profile, logged out, HTTP/3 off, home WiFi, Sat 28 Nov 2026, 10:28 AM IST. Load event: 1,334 ms.',
       12, MIST, 600)
d.save(OUT, '16-where-the-second-goes.svg')

# 17. the second visit
d = D(960, 370, 'The same profile again, 48 s later: what is skipped')
S = 880 / 1100
X0 = 40


def bar(y, parts):
    for a, b, t, f, s, c in parts:
        w = max((b - a) * S - 1.5, 1.5)
        if t:
            d.chip(X0 + a * S, y, w, 36, t, f, s, c, 12, True, 800)
        else:
            d.box(X0 + a * S, y, w, 36, f, s, 3)


d.text(30, 90, 'First visit: paint at 1,064 ms', 12.5, NAVY, 800)
bar(100, [(0, 87.4, 'connect', ICE2, BLUE, NAVY), (87.5, 340.9, '301', RED2, RED, RED), (340.9, 354.9, '', BAND, LINE, MIST),
          (354.9, 655.8, 'wait', WHITE, BLUE, NAVY), (655.8, 1001.9, 'HTML', ICE2, BLUE, NAVY), (1001.9, 1064, '', BAND, LINE, MIST)])
d.text(30, 170, 'Second visit: paint at 604 ms (57 % of the time)', 12.5, RED, 800)
bar(180, [(7.6, 320.4, 'wait', WHITE, BLUE, NAVY), (320.4, 588.2, 'HTML', ICE2, BLUE, NAVY), (588.2, 604, '', BAND, LINE, MIST)])
d.text(X0 + 604 * S + 12, 204, 'first byte 320 ms, paint 604 ms', 12, MIST, 700)
d.line(30, 236, 930, 236, LINE, 1.4, True)
skip = [('https: from the HSTS rule learnt on visit 1', BLUE), ('301: from Chrome\'s cache (0.2 ms)', BLUE),
        ('DNS, TCP, TLS: the connection was still open', BLUE), ('photos: from the cache, 50+ ms -> under 4 ms', BLUE)]
d.text(30, 262, 'Skipped', 13, BLUE, 800)
for i, (t, c) in enumerate(skip):
    d.text(30 + (i % 2) * 450, 286 + (i // 2) * 22, t, 12.5, INK, 600)
d.runs(30, 348, [('Still happens: ', RED, 800), ('the server builds the HTML again (no-store), so the wait stays.', INK, 600)], 12.5)
d.save(OUT, '17-second-visit.svg')

print('diagrams written to', OUT)
