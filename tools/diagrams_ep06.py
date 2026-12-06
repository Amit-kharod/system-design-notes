"""Draws the Ep 6 (HTTP Status Codes, Headers & Cookies) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep06.py   (writes ep06-status-headers-cookies/diagrams/*.svg)
Real lines: curl on Sat 28 Nov 2026, 9:40-9:55 AM IST, logged out (Instagram, Google's logo, Wikipedia, GitHub).
The Instagram-style 2xx actions, the "abc" date, token 47, the cookie value 8f3a...c21 and the session timeline are EXAMPLES."""
import os
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ep06-status-headers-cookies', 'diagrams')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.svg'):
        os.remove(os.path.join(OUT, f))


def message(d, x, y, w, rows, gap=28, size=12.5):
    """A dark block of real lines; rows = [(text, colour)]."""
    d.box(x, y, w, gap * len(rows) + 18, NAVY, NAVY, 10)
    for i, (t, col) in enumerate(rows):
        if t:
            d.text(x + 16, y + 28 + i * gap, t, size, col, 600, mono=True)


# 1. the status line and the five families
d = D(960, 430, 'The status code: three digits in the first line, and the first digit is the family')
message(d, 30, 78, 330, [('HTTP/1.1 200 OK', WHITE)])
d.text(380, 102, 'instagram.com/virat.kohli, curl --http1.1, 28 Nov 2026', 12, MIST, 600)
d.chip(30, 140, 54, 40, '2', RED2, RED, RED, 20, True, 800)
d.chip(90, 140, 54, 40, '0', WHITE, LINE, NAVY, 20, True, 700)
d.chip(150, 140, 54, 40, '0', WHITE, LINE, NAVY, 20, True, 700)
d.text(57, 200, 'family', 12, RED, 700, 'middle')
d.text(240, 166, 'Always 100 to 599. The first digit says what kind of answer it is.', 12.5, INK, 600)
fams = [('1xx', 'Informational', '"wait, the work is going on"', 'rarely seen (101 Switching Protocols)', False),
        ('2xx', 'Success', '"done"', '200 OK, 201 Created, 204 No Content', False),
        ('3xx', 'Redirection', '"what you asked for is elsewhere"', '301, 302, 304 Not Modified', False),
        ('4xx', 'Client error', '"the mistake is in the request"', '400, 401, 403, 404, 429', True),
        ('5xx', 'Server error', '"the mistake is in the server"', '500, 502, 503, 504', True)]
for i, (c, name, says, ex, lit) in enumerate(fams):
    y = 222 + i * 40
    d.chip(30, y, 70, 32, c, RED2 if c == '4xx' or c == '5xx' else ICE2, RED if lit else ICE, RED if lit else NAVY, 14, True, 800)
    d.text(114, y + 21, name, 13, NAVY, 800)
    d.text(240, y + 21, says, 12.5, INK, 600)
    d.text(560, y + 21, ex, 12, MIST, 600, mono=True)
d.save(OUT, '01-status-families.svg')

# 2. the 2xx codes on three app actions
d = D(960, 330, 'Three 2xx codes on three actions of an Instagram-like app (EXAMPLE of how a REST API answers)')
acts = [('Open a profile', 'GET', '200 OK', 'the profile comes back in the body'),
        ('Comment on a post', 'POST', '201 Created', 'something new was made: the comment'),
        ('Follow someone', 'PUT', '204 No Content', 'done, nothing to send back: 0 bytes')]
for i, (a, m, code, note) in enumerate(acts):
    x = 30 + i * 306
    d.box(x, 84, 288, 170, WHITE, LINE)
    d.text(x + 144, 114, a, 14, NAVY, 800, 'middle')
    d.chip(x + 94, 130, 100, 32, m, ICE2, ICE, NAVY, 14, True, 800)
    d.arrow(x + 144, 166, x + 144, 190, BLUE)
    lit = i == 2
    d.chip(x + 44, 196, 200, 34, code, RED2 if lit else ICE2, RED if lit else BLUE, RED if lit else NAVY, 14, True, 800)
    d.text(x + 144, 246, note, 11.5, RED if lit else MIST, 600, 'middle')
d.text(30, 290, 'GitHub\'s real API answers exactly these: GET /users/torvalds -> 200, "Create an issue comment" (POST) -> 201,', 12.5, INK, 600)
d.text(30, 312, '"Follow a user" (PUT /user/following/{username}) -> 204. Instagram\'s own app API is not public.', 12.5, INK, 600)
d.save(OUT, '02-success-codes.svg')

# 3. redirects: 301 and 302 on Instagram
d = D(960, 470, '3xx: "what you asked for is elsewhere". The new address comes in the Location header')
d.text(30, 90, '301 Moved Permanently (real, 28 Nov 2026)', 14, NAVY, 800)
message(d, 30, 104, 430, [('$ curl -sI https://instagram.com/', ICE), ('HTTP/2 301', RED),
                          ('location: https://www.instagram.com/', WHITE), ('content-length: 0', WHITE)], 26, 12)
d.text(500, 130, 'You type instagram.com; the page comes from', 12.5, INK, 600)
d.text(500, 150, 'www.instagram.com. The browser remembers a 301', 12.5, INK, 600)
d.text(500, 170, 'and next time goes straight to www.', 12.5, INK, 600)
d.chip(500, 186, 190, 30, 'permanent: cached', ICE2, BLUE, NAVY, 12.5, False, 700)
d.text(30, 262, '302 Found: "go there for now" (real, logged out, 28 Nov 2026)', 14, NAVY, 800)
message(d, 30, 276, 900, [('$ curl -sI https://www.instagram.com/direct/inbox/', ICE), ('HTTP/2 302', RED),
                          ('location: https://www.instagram.com/accounts/login/?next=https%3A%2F%2Fwww.instagram.com%2Fdirect%2Finbox%2F...', WHITE)],
        26, 11.5)
steps = [('open your DMs', BLUE), ('302 -> login page', RED), ('log in', BLUE), ('next= brings you back', BLUE)]
for i, (t, c) in enumerate(steps):
    x = 30 + i * 228
    d.chip(x, 382, 200, 32, t, WHITE, c, c, 12.5, False, 700)
    if i < 3:
        d.arrow(x + 202, 398, x + 226, 398, MIST)
d.text(30, 446, 'DM = Direct Message. A 302 is temporary, so the browser does not remember it: tomorrow it asks again.', 12.5, MIST, 600)
d.save(OUT, '03-redirects.svg')

# 4. your side, their side
d = D(960, 380, '4xx = the mistake is in the request (your side). 5xx = the request was fine, the server failed')
d.box(30, 80, 440, 270, WHITE, BLUE)
d.box(490, 80, 440, 270, RED2, RED)
d.text(250, 110, 'YOUR SIDE · 4xx', 15, BLUE, 800, 'middle')
d.text(710, 110, 'THEIR SIDE · 5xx', 15, RED, 800, 'middle')
four = [('400', 'Bad Request', 'the request is badly made ("abc" as a date)'),
        ('401', 'Unauthorized', 'who are you? no valid login'),
        ('403', 'Forbidden', 'I know you; you may not do this'),
        ('404', 'Not Found', 'it does not exist (Wikipedia, real)'),
        ('429', 'Too Many Requests', 'over the limit (Claude\'s API)')]
five = [('500', 'Internal Server Error', 'the server\'s own code hit the unexpected'),
        ('502', 'Bad Gateway', 'the gateway got a bad answer from behind'),
        ('503', 'Service Unavailable', 'overloaded or in maintenance'),
        ('504', 'Gateway Timeout', 'the gateway got no answer in time')]
for i, (c, n, m) in enumerate(four):
    y = 128 + i * 42
    d.chip(46, y, 56, 30, c, ICE2, ICE, NAVY, 13.5, True, 800)
    d.text(114, y + 13, n, 12.5, NAVY, 800)
    d.text(114, y + 28, m, 11, MIST, 600)
for i, (c, n, m) in enumerate(five):
    y = 128 + i * 42
    d.chip(506, y, 56, 30, c, WHITE, RED, RED, 13.5, True, 800)
    d.text(574, y + 13, n, 12.5, NAVY, 800)
    d.text(574, y + 28, m, 11, MIST, 600)
d.text(710, 326, 'Short version: 404 is your fault, 500 is theirs.', 12, RED, 700, 'middle')
d.save(OUT, '04-your-side-their-side.svg')

# 5. 401 vs 403 at the office gate
d = D(960, 330, '401 vs 403: the office gate')
d.card(30, 84, 200, 70, 'No ID card', ['at the front gate'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.arrow(234, 119, 320, 119, BLUE)
d.card(326, 84, 260, 70, 'Guard: "who are you?"', ['identity not proven'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.arrow(590, 119, 660, 119, BLUE)
d.card(666, 84, 264, 70, '401 Unauthorized', ['log in, then try again: it works'], ICE2, BLUE, mono=False, tsize=15, lsize=12)
d.card(30, 184, 200, 70, 'ID card, known', ['at the server room door'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.arrow(234, 219, 320, 219, RED)
d.card(326, 184, 260, 70, '"I know you. Not allowed."', ['your card has no entry here'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.arrow(590, 219, 660, 219, RED)
d.card(666, 184, 264, 70, '403 Forbidden', ['logging in again changes nothing'], RED2, RED, mono=False, tsize=15, lsize=12)
d.text(30, 290, 'Real 401: curl -si https://api.github.com/user (no login) -> HTTP/2 401, "message": "Requires authentication".', 12, MIST, 600)
d.text(30, 312, 'The name "Unauthorized" is old; it really means "unauthenticated". 403 is the real "not authorized".', 12, MIST, 600)
d.save(OUT, '05-401-vs-403.svg')

# 6. the restaurant: gateway and app server, where each 5xx comes from
d = D(960, 400, 'The 5xx codes: the gateway is the waiter, the app server is the kitchen')
d.card(30, 90, 170, 76, 'Browser', ['you, ordering'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.card(330, 90, 260, 76, 'Gateway (the waiter)', ['Cloudflare, AWS load balancer'], ICE2, BLUE, mono=False, tsize=14, lsize=12)
d.card(720, 90, 210, 76, 'App server (kitchen)', ['your code, the database'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.arrow(204, 116, 326, 116, BLUE)
d.arrow(594, 116, 716, 116, BLUE)
d.arrow(326, 146, 204, 146, RED)
d.text(265, 166, 'the error page', 11.5, RED, 700, 'middle')
d.text(655, 106, 'forwards', 11.5, MIST, 600, 'middle')
rows = [('500', 'the app server\'s own code hit something it did not expect (the gateway may pass it on)', False),
        ('502', 'the gateway got a bad answer, or the app server closed the connection mid-way', True),
        ('503', 'the kitchen says "no orders now": too much load, or maintenance', False),
        ('504', 'the waiter waited and no answer came (AWS load balancer: 60 s by default)', True)]
for i, (c, t, lit) in enumerate(rows):
    y = 204 + i * 42
    d.chip(30, y, 64, 32, c, RED2 if lit else WHITE, RED if lit else LINE, RED if lit else NAVY, 14, True, 800)
    d.text(110, y + 21, t, 12.5, INK, 600)
d.text(30, 384, '502 and 504 are made by the gateway itself, but the problem is behind it, in the app server.', 12.5, RED, 700)
d.save(OUT, '06-gateway-5xx.svg')

# 7. the Cloudflare outage of 18 Nov 2025
d = D(960, 380, 'Cloudflare, 18 Nov 2025: one file grew past its limit, and the proxy\'s code crashed')
d.text(30, 92, 'The Bot Management "feature file" (bots = automatic fake visitors)', 13, NAVY, 800)
d.line(60, 260, 560, 260, LINE, 2)
d.line(60, 110, 60, 260, LINE, 2)
d.box(110, 215, 120, 45, ICE2, ICE, 4)
d.text(170, 280, 'usual: about 60', 12, MIST, 600, 'middle')
d.box(330, 115, 120, 145, RED2, RED, 4)
d.text(390, 280, 'that day: over 200', 12, RED, 700, 'middle')
d.line(60, 140, 560, 140, RED, 2, True)
d.text(470, 132, 'LIMIT 200', 12, RED, 800)
d.card(610, 100, 320, 84, 'The proxy panicked', ['called Result::unwrap()', 'on an Err value'], WHITE, RED, mono=True, tsize=14, lsize=12)
d.arrow(770, 188, 770, 214, RED)
d.card(610, 218, 320, 60, '500 errors for many websites', ['X, ChatGPT and more'], RED2, RED, mono=False, tsize=14, lsize=12)
d.text(30, 320, 'Main impact 11:20 to 14:30 UTC = about 4:50 PM to 8:00 PM IST; everything normal by 17:06 UTC (10:36 PM IST).', 12.5, INK, 600)
d.text(30, 344, 'Source: Cloudflare\'s own post-mortem, blog.cloudflare.com/18-november-2025-outage. The bars are not to scale.', 12, MIST, 600)
d.save(OUT, '07-cloudflare-outage.svg')

# 8. headers: the parcel and Google's logo
d = D(960, 420, 'Headers are the notes on the parcel: what is inside, how much, how to keep it')
d.text(30, 90, 'curl -sI https://www.google.com/images/branding/googlelogo/2x/googlelogo_color_272x92dp.png (28 Nov 2026)', 12, MIST, 600, mono=True)
message(d, 30, 104, 470, [('HTTP/2 200', WHITE), ('content-type: image/png', ICE), ('content-length: 13504', ICE),
                          ('cache-control: private, max-age=31536000', '#ff8a8e'),
                          ('last-modified: Tue, 22 Oct 2019 18:30:00 GMT', WHITE)], 28, 12.5)
notes = [('WHAT', 'an image (PNG), not a web page', 162),
         ('HOW MUCH', '13,504 bytes, about 13 KB: where the body ends', 190),
         ('HOW TO KEEP', 'your browser may keep a copy for a year', 218)]
for lab, t, y in notes:
    d.text(530, y, lab, 12, BLUE if lab != 'HOW TO KEEP' else RED, 800)
    d.text(640, y, t, 12, INK, 600)
d.text(30, 300, 'max-age is in seconds: 31,536,000 s = 365 x 24 x 60 x 60 = 365 days. private = only your browser keeps it,', 12.5, INK, 600)
d.text(30, 322, 'not a shared cache on the way. For a whole year the logo is not asked for again.', 12.5, INK, 600)
d.text(30, 356, 'Instagram\'s page says the opposite:  cache-control: private, no-cache, no-store, must-revalidate', 12.5, NAVY, 700)
d.text(30, 380, 'no-store = keep no copy at all, because your feed changes every time.', 12.5, RED, 700)
d.text(30, 404, 'PNG = Portable Network Graphics. KB = kilobytes. Cache = the browser\'s own copy of what came before.', 12, MIST, 600)
d.save(OUT, '08-headers-parcel.svg')

# 9. ETag and 304
d = D(960, 420, 'ETag and 304 Not Modified: "has this version changed?" "No." No body, nothing downloaded again')
d.card(30, 84, 160, 64, 'Browser', ['Chrome'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.card(770, 84, 160, 64, 'Wikipedia', ['www.wikipedia.org'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.arrow(194, 100, 766, 100, BLUE)
d.text(480, 92, '1  GET /', 12, BLUE, 700, 'middle', True)
d.arrow(766, 132, 194, 132, BLUE)
d.text(480, 152, '2  200 OK · max-age=3600 · etag: W/"1dd93-..." · the page', 11.5, NAVY, 600, 'middle', True)
d.line(30, 178, 930, 178, LINE, 1.4, True)
d.text(480, 200, 'for 1 hour (3,600 s) the browser uses its copy and asks nothing', 12.5, MIST, 600, 'middle')
d.line(30, 214, 930, 214, LINE, 1.4, True)
d.card(30, 232, 160, 64, 'Browser', ['an hour later'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.card(770, 232, 160, 64, 'Wikipedia', ['same page?'], WHITE, LINE, mono=False, tsize=14, lsize=12)
d.arrow(194, 248, 766, 248, BLUE)
d.text(480, 240, '3  GET /   If-None-Match: W/"1dd93-660f44c3396c0"', 12, BLUE, 700, 'middle', True)
d.arrow(766, 280, 194, 280, RED)
d.text(480, 300, '4  HTTP/2 304 Not Modified · no body', 12.5, RED, 800, 'middle', True)
d.text(30, 344, 'ETag = entity tag: a short ID for this version of the page. W/ means "weak": the same meaning, maybe not the same bytes.', 12, INK, 600)
d.text(30, 366, 'Real, 28 Nov 2026: the 200 carried 29,095 bytes gzip-compressed (122,259 unpacked); the 304 carried none.', 12, INK, 600)
d.text(30, 388, 'cache-control: s-maxage=86400, must-revalidate, max-age=3600 (s-maxage = 1 day, for shared caches only).', 12, MIST, 600, mono=False)
d.save(OUT, '09-etag-304.svg')

# 10. the login walk: Set-Cookie and Cookie
d = D(960, 470, 'How Instagram keeps you logged in: Set-Cookie once, then Cookie on every request (value is an EXAMPLE)')
d.card(30, 80, 190, 76, 'Your laptop', ['Chrome'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.card(740, 80, 190, 76, 'Instagram\'s server', ['www.instagram.com'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.arrow(224, 100, 736, 100, BLUE)
d.text(480, 92, '1  POST login: username + password', 12, BLUE, 700, 'middle')
d.arrow(736, 136, 224, 136, RED)
d.text(480, 156, '2  set-cookie: sessionid=8f3a...c21; Secure; HttpOnly', 12, RED, 700, 'middle', True)
d.text(30, 192, '3  both sides write it down', 13, NAVY, 800)
d.box(30, 204, 300, 86, WHITE, LINE)
d.text(46, 228, 'Chrome\'s cookie jar', 12.5, NAVY, 800)
d.text(46, 250, 'for instagram.com:', 12, MIST, 600)
d.text(46, 272, 'sessionid = 8f3a...c21', 12, INK, 600, mono=True)
d.box(630, 204, 300, 86, WHITE, LINE)
d.text(646, 228, 'The server\'s list', 12.5, NAVY, 800)
d.text(646, 250, 'SESSION ID  ->  USER', 12, MIST, 700, mono=True)
d.text(646, 272, '8f3a...c21  ->  you', 12, RED, 700, mono=True)
d.text(30, 326, '4  every later request carries it, added by the browser by itself', 13, NAVY, 800)
reqs = ['GET / (feed)', 'POST like a reel', 'POST send a DM']
for i, t in enumerate(reqs):
    y = 344 + i * 30
    d.chip(30, y, 190, 24, t, WHITE, LINE, INK, 11.5, True, 600)
    d.arrow(224, y + 12, 736, y + 12, BLUE, w=1.6)
    d.text(480, y + 8, 'cookie: sessionid=8f3a...c21', 11, BLUE, 700, 'middle', True)
d.chip(740, 358, 190, 40, '5  found: it\'s you', RED2, RED, RED, 13, False, 800)
d.text(30, 456, 'Like the shoe counter at a temple: you get token 47, and the man at the counter remembers the token, not your face.', 12, MIST, 600)
d.save(OUT, '10-cookie-login.svg')

# 11. Max-Age and the three flags
d = D(960, 400, 'How long a cookie lives, and the three flags that protect a session cookie')
d.text(30, 88, 'Instagram, before login (real, 28 Nov 2026, values cut):', 12.5, NAVY, 800)
message(d, 30, 98, 900, [('set-cookie: csrftoken=...; expires=Sun, 02-Jan-2028 04:10:42 GMT; Max-Age=34560000; path=/; domain=.instagram.com; secure', WHITE),
                         ('set-cookie: mid=...; expires=Sun, 02-Jan-2028 04:10:42 GMT; Max-Age=34560000; path=/; domain=.instagram.com; secure; httponly', WHITE)],
        26, 10.5)
d.text(30, 190, 'Max-Age=34560000 seconds = 34,560,000 / 86,400 = 400 days. You stay logged in until the cookie expires or you log out.', 12.5, INK, 600)
flags = [('HttpOnly', 'the page\'s JavaScript cannot read it,', 'so a bad script cannot steal it'),
         ('Secure', 'sent only over HTTPS,', 'the encrypted connection'),
         ('SameSite', 'not sent when another website', 'sends a request behind your back')]
for i, (f, a, b) in enumerate(flags):
    x = 30 + i * 306
    d.card(x, 214, 288, 92, f, [a, b], ICE2, BLUE, mono=False, tsize=15, lsize=12)
d.box(30, 326, 900, 56, RED2, RED)
d.text(48, 350, 'Why the flags matter: whoever holds your session cookie IS you to the server, no password needed.', 12.5, RED, 800)
d.text(48, 370, 'Logging out (the server deletes the row) or expiry are the only things that end it.', 12, INK, 600)
d.save(OUT, '11-cookie-flags.svg')

# 12. interview: 502 vs 504 behind a load balancer
d = D(960, 330, 'Interview: 502 sometimes, 504 other times. Both come from the load balancer; the problem is behind it')
nodes = [('Users', 30, 130), ('Load balancer', 230, 180), ('App servers', 470, 180), ('Database', 710, 160)]
for n, x, w in nodes:
    lit = n == 'App servers'
    d.chip(x, 84, w, 44, n, RED2 if lit else ICE2, RED if lit else ICE, RED if lit else NAVY, 14, False, 800)
d.arrow(164, 106, 226, 106, BLUE)
d.arrow(414, 106, 466, 106, BLUE)
d.arrow(654, 106, 706, 106, BLUE)
d.card(30, 160, 440, 120, '502 Bad Gateway = a BAD answer', ['the app server crashed, restarted, or closed', 'the connection mid-request, or sent garbage', ('look at: crashes, restarts, error logs', RED)],
       WHITE, RED, mono=False, tsize=14, lsize=12)
d.card(490, 160, 440, 120, '504 Gateway Timeout = NO answer in time', ['the app server is alive but too slow', '(AWS load balancer waits 60 s by default)', ('look at: slow database queries and calls', RED)],
       WHITE, RED, mono=False, tsize=14, lsize=12)
d.text(30, 312, 'A database query = asking the database for data. One slow query can hold every request that needs it.', 12, MIST, 600)
d.save(OUT, '12-502-vs-504.svg')

# 13. interview: the session timeline
d = D(960, 330, 'Interview: sessions live 300 s. A made at 0, B at 100, A renewed at 250. How many are active at 420?')
x0, sc = 60, 1.4          # time t -> x0 + t * sc ; 600 s -> 900
d.line(x0, 250, x0 + 600 * sc, 250, MIST, 2)
for t in range(0, 601, 100):
    d.line(x0 + t * sc, 245, x0 + t * sc, 255, MIST, 2)
    d.text(x0 + t * sc, 274, str(t), 12, MIST, 600, 'middle', True)
d.box(x0, 100, 250 * sc, 34, ICE2, ICE, 6)
d.box(x0 + 250 * sc, 100, 300 * sc, 34, ICE2, BLUE, 6)
d.text(x0 + 10, 122, 'A  made at 0', 12, NAVY, 800)
d.text(x0 + 250 * sc + 10, 122, 'renewed at 250 -> lives to 550: ACTIVE', 12, BLUE, 800)
d.box(x0 + 100 * sc, 160, 300 * sc, 34, RED2, RED, 6)
d.text(x0 + 100 * sc + 10, 182, 'B  made at 100 -> expires at 400', 12, RED, 800)
d.line(x0 + 420 * sc, 140, x0 + 420 * sc, 240, RED, 2, True)
d.text(x0 + 420 * sc + 8, 226, 't = 420', 12.5, RED, 800, 'start', True)
d.text(30, 306, 'Answer: 1 (only A). The code needs one map: session ID -> expiry time, e.g. { "A": 550, "B": 400 }.', 12.5, NAVY, 700)
d.save(OUT, '13-session-timeline.svg')

print('diagrams written to', OUT)
