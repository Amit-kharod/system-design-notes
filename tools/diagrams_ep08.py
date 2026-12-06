"""Draws the Ep 8 (How HTTPS Works) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep08.py   (writes ep08-https/diagrams/*.svg)
Real lines: curl 8.16.0 and OpenSSL 3.5.5 against www.instagram.com on Sat 28 Nov 2026, 10:13 AM IST (Amit's Mac, Apple M4);
speed numbers from `openssl speed` on the same Mac. EXAMPLES: the cafe WiFi, the plain-HTTP Instagram request and its cookie,
the 1 MB photo, the Holi colours (a picture only), the year of the leaked key."""
import os
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ep08-https', 'diagrams')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.svg'):
        os.remove(os.path.join(OUT, f))

YEL = '#e8b630'   # the one shared Holi colour (the Diffie-Hellman picture only)


def message(d, x, y, w, rows, gap=30, size=13):
    """rows = [(text, label, colour)]; text in mono on a dark block, the label to its right."""
    d.box(x, y, w, gap * len(rows) + 20, NAVY, NAVY, 10)
    for i, (t, lab, col) in enumerate(rows):
        yy = y + 30 + i * gap
        if t:
            d.text(x + 18, yy, t, size, WHITE, 600, mono=True)
        if lab:
            d.text(x + w + 18, yy, lab, 12.5, col, 700)


def tick(d, x, y, col=BLUE):
    d.path(f'M{x} {y} l5 5 l10 -11', col, w=2.6, head=False)


def cross(d, x, y, col=RED):
    d.path(f'M{x} {y - 6} l11 11 M{x + 11} {y - 6} l-11 11', col, w=2.6, head=False)


def lock(d, x, y, col=BLUE):
    """A small padlock, its body's top-left at (x, y)."""
    d.raw(f'<path d="M{x + 4} {y} v-5 a6 6 0 0 1 12 0 v5" fill="none" stroke="{col}" stroke-width="2.2"/>')
    d.raw(f'<rect x="{x}" y="{y}" width="20" height="15" rx="3" fill="{col}"/>')


def paint(d, x, y, cols, r=13):
    """A bowl of mixed Holi colours: overlapping discs, the first one's centre at (x, y)."""
    for i, c in enumerate(cols):
        d.raw(f'<circle cx="{x + i * 15}" cy="{y}" r="{r}" fill="{c}" stroke="{WHITE}" stroke-width="2"/>')


# 1. who can read a plain HTTP request in the cafe
d = D(960, 430, 'On open cafe WiFi, a plain HTTP request can be read at every step',
      'Open WiFi = no password, so nothing on the air is encrypted. The network name Cafe_Free_WiFi is an EXAMPLE.')
hops = [('Your laptop', 'Chrome, logged in'), ('Cafe router', 'Cafe_Free_WiFi'), ('ISP', 'Jio, Airtel ...'),
        ('Instagram\'s server', 'www.instagram.com')]
for i, (a, b) in enumerate(hops):
    x = 30 + i * 236
    d.card(x, 82, 190, 60, a, [b], ICE2, ICE, mono=False, tsize=14, lsize=12)
    if i < 3:
        d.arrow(x + 194, 112, x + 230, 112, BLUE)
    if i in (1, 2):
        d.chip(x + 45, 152, 100, 26, 'can read', RED2, RED, RED, 12, False, 700)
d.card(30, 200, 190, 66, 'The next table', ['another laptop', 'reads it in the air'], WHITE, RED, mono=False, tsize=14,
       lsize=12, dash=True)
d.path('M125 146 L125 196', RED, dash=True)
message(d, 266, 200, 420, [('GET /direct/inbox/ HTTP/1.1', 'which page', BLUE),
                           ('Host: www.instagram.com', 'which website', BLUE),
                           ('Cookie: sessionid=8f3a...c21', 'the session cookie', RED)])
d.text(266, 330, 'EXAMPLE: the request if Instagram went over plain HTTP. It never does today.', 12, MIST, 600)
d.text(30, 366, 'Session cookie = a random code the server gives you at login. Whoever holds it is you, for the server.', 12.5, INK, 600)
d.text(30, 390, 'Firesheep (2010) picked exactly this cookie out of the air. With HTTPS the same request travels inside TLS:',
       12.5, MIST, 500)
d.text(30, 412, 'the router, the ISP and the next table see only scrambled bytes.', 12.5, MIST, 500)
d.save(OUT, '01-cafe-wifi.svg')

# 2. the three jobs of TLS
d = D(960, 270, 'TLS has three jobs: the one in the middle can\'t read, can\'t change, can\'t pretend')
jobs = [('1  Can\'t read', ['ENCRYPTION', 'the WiFi sees only noise']),
        ('2  Can\'t change', ['INTEGRITY', 'one changed byte is caught']),
        ('3  Can\'t pretend', ['AUTHENTICATION', 'the certificate proves who']),]
for i, (t, ls) in enumerate(jobs):
    d.card(30 + i * 310, 78, 280, 110, t, [(ls[0], BLUE), ls[1]], ICE2 if i < 2 else RED2, ICE if i < 2 else RED,
           mono=False, tsize=16, lsize=13)
d.text(30, 222, 'TLS = Transport Layer Security. HTTPS = HTTP inside TLS, on port 443. SSL (Secure Sockets Layer) is TLS\'s old name.',
       12.5, INK, 600)
d.text(30, 246, 'Jobs 1 and 2 come from the keys (sections 3 to 6); job 3 from the certificate (sections 7 to 9).', 12.5, MIST, 500)
d.save(OUT, '02-three-jobs.svg')

# 3. symmetric vs asymmetric
d = D(960, 420, 'Symmetric: one key. Asymmetric: two keys, a public one and a private one')
d.box(30, 74, 440, 300, WHITE, LINE, 12)
d.box(490, 74, 440, 300, WHITE, LINE, 12)
d.text(50, 102, 'SYMMETRIC: one key locks and opens', 13.5, NAVY, 800)
d.card(50, 120, 150, 56, 'Browser', [], ICE2, ICE, mono=False, tsize=14)
d.card(300, 120, 150, 56, 'Server', [], ICE2, ICE, mono=False, tsize=14)
d.arrow(204, 148, 296, 148, BLUE)
d.text(250, 134, 'locked with K', 11, MIST, 600, 'middle')
d.chip(75, 186, 100, 28, 'key K', ICE2, BLUE, NAVY, 12.5, True, 700)
d.chip(325, 186, 100, 28, 'key K', ICE2, BLUE, NAVY, 12.5, True, 700)
d.card(50, 230, 400, 68, 'The problem', [('the server needs K too, and sent over the', RED), ('cafe WiFi, K can be copied on the way', RED)],
       RED2, RED, mono=False, tsize=14, lsize=12)
d.text(50, 326, 'Example: AES (Advanced Encryption Standard).', 12, INK, 600)
d.text(50, 346, 'Very fast: about 10.7 GB a second on an Apple M4.', 12, MIST, 600)
d.text(510, 102, 'ASYMMETRIC: a public key and a private key', 13.5, NAVY, 800)
d.card(510, 120, 150, 56, 'Browser', [], ICE2, ICE, mono=False, tsize=14)
d.card(760, 120, 150, 56, 'Instagram', [], ICE2, ICE, mono=False, tsize=14)
d.arrow(664, 148, 756, 148, BLUE)
d.text(710, 134, 'locked', 11, MIST, 600, 'middle')
d.chip(510, 186, 150, 28, 'public key', ICE2, BLUE, NAVY, 12, True, 700)
d.chip(760, 186, 150, 28, 'private key', RED2, RED, RED, 12, True, 700)
d.card(510, 230, 400, 68, 'Like a post-office letter box', ['anyone can drop a letter in: the public key', 'only the postman\'s key opens it: the private key'],
       ICE2, BLUE, mono=False, tsize=14, lsize=12)
d.text(510, 326, 'Example: RSA (Rivest, Shamir, Adleman).', 12, INK, 600)
d.text(510, 346, 'Nothing secret is sent, but slow.', 12, MIST, 600)
d.text(30, 404, 'So HTTPS uses both: asymmetric only to agree on the key and prove who the server is, symmetric for all the data.',
       12.5, NAVY, 700)
d.save(OUT, '03-symmetric-asymmetric.svg')

# 4. the speed gap
d = D(960, 300, 'Why not RSA for everything? Opening a 1 MB photo (EXAMPLE), measured on an Apple M4',
      'openssl speed, 28 Nov 2026. Bars to scale.')
d.text(30, 104, 'AES-128-GCM', 13, NAVY, 800)
d.box(170, 90, 3, 22, BLUE, BLUE, 1, 1)
d.text(184, 106, 'about 0.098 ms: the bar is too thin to see', 12.5, BLUE, 700)
d.text(30, 150, 'RSA-2048', 13, NAVY, 800)
d.box(170, 136, 640, 22, RED, RED, 4, 1)
d.text(822, 152, 'about 1.44 s', 12.5, RED, 800)
d.text(30, 200, 'AES:  1,048,576 bytes / 10.67 GB a second = 0.098 ms', 12.5, INK, 600, mono=True)
d.text(30, 224, 'RSA:  245 bytes per operation -> 1,048,576 / 245 = 4,280 operations', 12.5, INK, 600, mono=True)
d.text(30, 248, '      4,280 / 2,979 operations a second = 1.44 s', 12.5, INK, 600, mono=True)
d.text(30, 280, 'About 14,600 times slower. So asymmetric maths only ever touches the small key, never the data.', 12.5, NAVY, 700)
d.save(OUT, '04-speed.svg')

# 5. Diffie-Hellman with Holi colours
d = D(960, 470, 'Making the same key without sending it: Diffie-Hellman, as Holi colours (a picture only)')
d.text(140, 92, 'Browser', 14, NAVY, 800, 'middle')
d.text(480, 92, 'The WiFi watcher sees', 14, RED, 800, 'middle')
d.text(820, 92, 'Instagram', 14, NAVY, 800, 'middle')
# step 1: the public colour and the secrets
d.text(30, 128, '1', 15, BLUE, 800)
paint(d, 110, 124, [RED])
d.text(132, 129, 'secret: red', 12.5, INK, 600)
paint(d, 790, 124, [BLUE])
d.text(812, 129, 'secret: blue', 12.5, INK, 600)
paint(d, 432, 124, [YEL])
d.text(454, 129, 'yellow: public', 12.5, INK, 600)
# step 2: the mixes cross
d.text(30, 196, '2', 15, BLUE, 800)
paint(d, 110, 192, [YEL, RED])
d.text(146, 197, 'yellow + red', 12.5, INK, 600)
paint(d, 760, 192, [YEL, BLUE])
d.text(796, 197, 'yellow + blue', 12.5, INK, 600)
d.arrow(240, 182, 700, 182, BLUE)
d.arrow(700, 210, 240, 210, BLUE)
d.text(470, 176, 'yellow + red', 11.5, MIST, 600, 'middle')
d.text(470, 228, 'yellow + blue', 11.5, MIST, 600, 'middle')
# step 3: each adds its own secret
d.text(30, 280, '3', 15, BLUE, 800)
paint(d, 110, 276, [YEL, BLUE, RED])
d.text(160, 272, 'their mix + my red', 12, MIST, 600)
d.text(160, 290, '= yellow, red, blue', 12.5, NAVY, 800)
paint(d, 760, 276, [YEL, RED, BLUE])
d.text(810, 272, 'their mix + my blue', 12, MIST, 600)
d.text(810, 290, '= yellow, red, blue', 12.5, NAVY, 800)
d.card(345, 248, 270, 64, 'Has: yellow and the 2 mixes', [('cannot pull a secret back out', RED)], RED2, RED, mono=False,
       tsize=13, lsize=12)
d.line(30, 336, 930, 336, LINE, 1.4, True)
d.text(30, 364, 'In real life: secret = a random 32-byte number (the private key); mix = public key = the result of X25519,', 12.5, INK, 600)
d.text(30, 386, 'an elliptic-curve operation that is fast one way and has no known way back with today\'s computers.', 12.5, INK, 600)
d.text(30, 412, 'Both sides end with the same shared secret, then feed it through a key formula (HKDF) into separate keys,', 12.5, MIST, 500)
d.text(30, 434, 'one for each direction. New secrets on every connection. Named after Diffie and Hellman, who published it in 1976.',
       12.5, MIST, 500)
d.text(30, 456, 'Real paint can be analysed in a lab; the maths cannot. The colours are only a picture.', 12.5, MIST, 500)
d.save(OUT, '05-diffie-hellman-colours.svg')

# 6. forward secrecy
d = D(960, 360, 'Forward secrecy: a private key leaked later cannot open old recordings',
      'Someone records your traffic today; years later Instagram\'s private key leaks (EXAMPLE).')
for r, (head, a, b, c, bad) in enumerate([
        ('Older TLS: the key was sent, locked with the public key', ['the key K, locked with', 'Instagram\'s public key'],
         ['it opens the recorded K'], ['all the old traffic opens'], True),
        ('TLS 1.3: the key is never sent (Diffie-Hellman)', ['only the two mixes', '(public keys)'],
         ['it only ever signed;', 'the secrets are long gone'], ['the old traffic stays locked'], False)]):
    y = 94 + r * 120
    d.text(30, y, head, 13.5, RED if bad else BLUE, 800)
    d.card(30, y + 12, 260, 70, 'On the wire, recorded', a, WHITE, LINE, mono=False, tsize=13, lsize=12)
    d.arrow(294, y + 47, 336, y + 47, MIST)
    d.card(340, y + 12, 260, 70, 'Later: the private key leaks', b, WHITE, LINE, mono=False, tsize=13, lsize=12)
    d.arrow(604, y + 47, 646, y + 47, MIST)
    d.card(650, y + 12, 280, 70, 'Result', [(c[0], RED if bad else BLUE)], RED2 if bad else ICE2, RED if bad else BLUE,
           mono=False, tsize=13, lsize=12.5)
d.text(30, 342, 'TLS 1.3 removed the old way: every key exchange now has forward secrecy (RFC 8446 §1.2).', 12.5, NAVY, 700)
d.save(OUT, '06-forward-secrecy.svg')

# 7. the road to the first request
d = D(960, 230, 'After you press Enter on https://www.instagram.com/: four steps before the page')
steps = [('1  DNS', 'name -> IP address'), ('2  TCP', 'port 443, 3 messages'), ('3  TLS', 'the handshake: this episode'),
         ('4  HTTP', 'GET / HTTP/2')]
for i, (a, b) in enumerate(steps):
    x = 30 + i * 228
    lit = i == 2
    d.card(x, 76, 200, 64, a, [b], RED2 if lit else WHITE, RED if lit else LINE, mono=False, tsize=14, lsize=12)
    if i < 3:
        d.arrow(x + 202, 108, x + 226, 108, MIST)
d.text(30, 176, 'DNS = Domain Name System. TCP = Transmission Control Protocol; its 3 messages are SYN, SYN-ACK, ACK.', 12.5, INK, 600)
d.text(30, 200, 'Port 443 is the https door (plain http uses port 80). On HTTP/3 (QUIC), steps 2 and 3 happen together.', 12.5, MIST, 500)
d.save(OUT, '07-road-to-https.svg')

# 8. the TLS 1.3 handshake
d = D(960, 580, 'The real TLS 1.3 handshake with www.instagram.com (curl and openssl, 28 Nov 2026)')
BX, SX = 230, 820
d.card(BX - 100, 72, 200, 40, 'Your browser (curl)', [], ICE2, ICE, mono=False, tsize=13.5)
d.card(SX - 100, 72, 200, 40, 'Instagram\'s server', [], ICE2, ICE, mono=False, tsize=13.5)
d.line(BX, 114, BX, 478, LINE, 2)
d.line(SX, 114, SX, 478, LINE, 2)
MID = (BX + SX) / 2


def msg(y, right, title, sub, col=BLUE, subcol=MIST):
    if right:
        d.arrow(BX + 4, y, SX - 6, y, col)
    else:
        d.arrow(SX - 4, y, BX + 6, y, col)
    d.text(MID, y - 9, title, 13, col, 800, 'middle')
    if sub:
        d.runs(MID, y + 19, sub, 11.5, 'middle', weight=600)


msg(150, True, '1  ClientHello', [('TLS 1.3 + 1.2 · 30 cipher suites · key share (the mix) · ', MIST),
                                   ('site name in clear (SNI)', RED, 800)])
msg(214, False, '2  ServerHello', [('picks TLS_CHACHA20_POLY1305_SHA256 · its own key share', MIST)])
d.line(BX, 244, SX, 244, RED, 1.6, True)
d.text(MID, 260, 'from here on, everything is encrypted', 11.5, RED, 700, 'middle')
msg(292, False, '{EncryptedExtensions}', [('small settings, e.g. "we\'ll speak HTTP/2"', MIST)], MIST)
msg(350, False, '3  {Certificate} + {CertificateVerify}', [('the ID card + a signature only the private key can make', MIST)])
msg(408, False, '4  {Finished}', [('a check number made from every message so far', MIST)])
msg(462, True, '4  {Finished} + GET / HTTP/2', [('the first request goes along with it', MIST)], RED)
d.path(f'M{BX - 22} 150 h-10 v258 h10', BLUE, head=False)
d.text(BX - 40, 266, '1 round', 12.5, NAVY, 800, 'end')
d.text(BX - 40, 284, 'trip', 12.5, NAVY, 800, 'end')
d.text(BX - 40, 304, '45 ms', 12.5, RED, 800, 'end')
d.text(30, 516, '{ } = encrypted. curl lists these steps as Client hello (1), Server hello (2), Encrypted Extensions (8),', 12.5, INK, 600)
d.text(30, 538, 'Certificate (11), CERT verify (15), Finished (20). TLS 1.2 needed 2 round trips before the first request; TLS 1.3 needs 1.',
       12.5, INK, 600)
d.text(30, 562, 'The client here is curl; Chrome sends the same kind of ClientHello. 45 ms = one round trip measured from the same Mac.',
       12, MIST, 500)
d.save(OUT, '08-handshake.svg')

# 9. the cipher suite, read part by part
d = D(960, 250, 'The cipher suite Instagram picked, part by part: TLS_CHACHA20_POLY1305_SHA256')
parts = [(30, 90, 'TLS_', ICE2, ICE, NAVY, ['the protocol']),
         (134, 250, 'CHACHA20', RED2, RED, RED, ['the lock: encrypts the', 'data (symmetric)']),
         (404, 250, '_POLY1305', ICE2, BLUE, NAVY, ['the tamper seal: catches', 'any changed byte']),
         (674, 250, '_SHA256', ICE2, BLUE, NAVY, ['the hash used to make', 'the keys']), ]
for x, w, t, f, s, c, ls in parts:
    d.chip(x, 78, w, 42, t, f, s, c, 16, True, 800)
    for i, l in enumerate(ls):
        d.text(x + w / 2, 146 + i * 18, l, 12, INK, 600, 'middle')
d.text(30, 206, 'SHA = Secure Hash Algorithm. Picked by Instagram for curl on this Mac; another client may get AES-128-GCM instead.',
       12.5, MIST, 500)
d.text(30, 228, 'In TLS 1.3 a suite names only the data lock and the hash; the key exchange is chosen separately (X25519MLKEM768).',
       12.5, MIST, 500)
d.save(OUT, '09-cipher-suite.svg')

# 10. man in the middle
d = D(960, 300, 'Man-in-the-middle: encrypted, but with the wrong one')
d.card(30, 90, 200, 70, 'Your laptop', ['thinks it talks', 'to Instagram'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.card(380, 90, 200, 70, 'Cafe router', ['"I am Instagram"', 'its own colours'], RED2, RED, mono=False, tsize=14, lsize=12, tcol=RED)
d.card(730, 90, 200, 70, 'Instagram\'s server', ['www.instagram.com'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.arrow(234, 125, 374, 125, BLUE)
d.arrow(584, 125, 724, 125, BLUE)
lock(d, 294, 92)
lock(d, 644, 92)
d.text(304, 152, 'lock 1', 11.5, MIST, 600, 'middle')
d.text(654, 152, 'lock 2', 11.5, MIST, 600, 'middle')
d.text(480, 196, 'The router opens lock 1, reads and can change everything, then sends it on under lock 2.', 12.5, RED, 700, 'middle')
d.text(480, 236, 'What stops it: the certificate. The router cannot show a certificate for www.instagram.com', 12.5, NAVY, 700, 'middle')
d.text(480, 258, 'that a trusted Certificate Authority signed, and without Instagram\'s private key it cannot sign CertificateVerify.',
       12.5, NAVY, 700, 'middle')
d.save(OUT, '10-man-in-the-middle.svg')

# 11. Instagram's real certificate
d = D(960, 420, 'Instagram\'s real certificate, opened (seen on 28 Nov 2026)')
d.box(30, 74, 590, 300, WHITE, BLUE, 12, 1.8)
rows = [('Name', '*.www.instagram.com', INK), ('also', 'www.instagram.com', INK),
        ('Owner', 'Meta Platforms, Inc. · Menlo Park, California', INK),
        ('Public key', 'RSA 2048-bit', INK),
        ('Valid', '6 Sep 2026 -> 5 Dec 2026 (91 days)', INK),
        ('Issuer', 'DigiCert Global G2 TLS RSA SHA256 2020 CA1', INK),
        ('Signature', 'made with DigiCert\'s private key', RED)]
for i, (k, v, c) in enumerate(rows):
    y = 108 + i * 38
    d.text(52, y, k, 12.5, MIST, 700)
    d.text(160, y, v, 12.5, c, 700, mono=True)
    if i < len(rows) - 1:
        d.line(52, y + 15, 600, y + 15, BAND, 1.2)
d.text(650, 100, 'Like an ID card', 14, NAVY, 800)
pairs = [('name on the card', 'the site\'s name'), ('photo', 'the public key'), ('issued by the government', 'issued by a CA'),
         ('the government\'s stamp', 'the CA\'s signature')]
for i, (a, b) in enumerate(pairs):
    y = 122 + i * 58
    d.text(650, y + 4, a, 12, MIST, 600)
    d.text(650, y + 24, '= ' + b, 12.5, NAVY, 800)
d.text(30, 404, 'CA = Certificate Authority. One changed letter in the card and the signature check fails.', 12.5, INK, 600)
d.save(OUT, '11-certificate.svg')

# 12. the chain of trust
d = D(960, 470, 'The chain of trust: each card is signed by the one above, up to a root your device already has')
chain = [('DigiCert Global Root G2', 'ROOT · already in your phone and browser', RED2, RED),
         ('DigiCert Global G2 TLS RSA SHA256 2020 CA1', 'INTERMEDIATE · valid to 29 Mar 2031', ICE2, BLUE),
         ('*.www.instagram.com', 'WEBSITE · valid to 5 Dec 2026', ICE2, BLUE)]
for i, (t, s, f, st) in enumerate(chain):
    y = 80 + i * 108
    d.card(70, y, 440, 64, t, [(s, MIST)], f, st, mono=True, tsize=13, lsize=11.5)
    if i:
        d.arrow(290, y - 2, 290, y - 40, BLUE)
        d.text(302, y - 17, 'signed by', 11.5, MIST, 600)
d.path('M58 192 h-10 v172 h10', BLUE, head=False)
d.text(30, 400, 'The server sends the lower 2 cards; the root came from the device\'s own trust store.', 12, MIST, 600)
d.text(570, 98, 'The browser climbs the chain and checks', 13.5, NAVY, 800)
checks = ['the name matches www.instagram.com', 'today is inside the dates', 'every signature checks out',
          'the top is a root in its own list']
for i, c in enumerate(checks):
    y = 114 + i * 46
    d.box(570, y, 360, 36, WHITE, LINE, 8)
    tick(d, 584, y + 18)
    d.text(612, y + 23, c, 12.5, INK, 600)
d.chip(570, 304, 360, 40, 'all four pass -> trust', ICE2, BLUE, NAVY, 14, False, 800)
d.text(30, 432, 'Chrome Root Store: 95 roots (Chromium source, 28 Nov 2026). Apple, Google, Microsoft and Mozilla each run a list.', 12, INK, 600)
d.text(30, 454, 'Root keys stay offline and sign only intermediates; the intermediate signs websites (CA/B Forum rules, §6.1.7).',
       12, MIST, 500)
d.save(OUT, '12-chain-of-trust.svg')

# 13. a fake certificate
d = D(960, 330, 'If the cafe router shows its own certificate')
d.card(30, 80, 260, 96, 'Router\'s certificate', ['name: www.instagram.com', 'signed by: the router itself'], RED2, RED, mono=False,
       tsize=14, lsize=12, tcol=RED)
d.arrow(294, 128, 336, 128, MIST)
d.card(340, 80, 260, 96, 'Browser climbs the chain', ['no trusted CA signed it', 'no root in its list: ends nowhere'], WHITE, LINE,
       mono=False, tsize=14, lsize=12)
d.arrow(604, 128, 646, 128, MIST)
d.card(650, 80, 280, 96, 'Privacy error', [('Your connection is', WHITE), ('not private', WHITE)], NAVY, NAVY, mono=False, tsize=13,
       lsize=14, tcol=ICE)
d.text(30, 214, 'Why no trusted CA signs it: a CA first checks that whoever asks really controls instagram.com. The router cannot.',
       12.5, INK, 600)
d.text(30, 238, 'Chrome\'s page (its real strings): "Attackers might be trying to steal your information from www.instagram.com".',
       12.5, INK, 600)
d.text(30, 274, 'Or a cafe WiFi sign-in page got in the way. Either way: do not click Proceed.', 12.5, RED, 700)
d.text(30, 298, 'Finish the WiFi sign-in, or switch to mobile data. For instagram.com (HSTS) Chrome offers no Proceed at all.', 12.5,
       MIST, 500)
d.save(OUT, '13-fake-certificate.svg')

print('diagrams written to', OUT)
