"""Draws the Ep 5 (How HTTP Works) diagrams as SVG, in the Code Man light style.
usage: python3 tools/diagrams_ep05.py   (writes ep05-http/diagrams/*.svg)
Real lines: curl 8.16.0 on 28 Nov 2026 against www.instagram.com/virat.kohli/.
EXAMPLES: the Instagram app's REST paths and bodies (its app API is not public; the film tags them EXAMPLE), the GraphQL
query, the payment (Rs 499, the lift) and the idempotency key."""
import os
from svgkit import D, NAVY, INK, BLUE, ICE, ICE2, RED, RED2, MIST, LINE, WHITE, BAND

OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ep05-http', 'diagrams')
os.makedirs(OUT, exist_ok=True)
for f in os.listdir(OUT):
    if f.endswith('.svg'):
        os.remove(os.path.join(OUT, f))

# 1. request and response, and the road before the first line
d = D(960, 400, 'The browser always starts: a request goes out, a response comes back')
d.card(30, 84, 200, 70, 'Your laptop', ['Chrome, home WiFi'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.card(730, 84, 200, 70, 'Instagram\'s server', ['www.instagram.com'], ICE2, ICE, mono=False, tsize=14, lsize=12)
d.arrow(240, 106, 720, 106, BLUE)
d.text(480, 96, 'REQUEST: "I want this"   GET /virat.kohli/', 12.5, BLUE, 700, 'middle')
d.arrow(720, 136, 240, 136, RED)
d.text(480, 156, 'RESPONSE: "here it is"   200 OK + the page', 12.5, RED, 700, 'middle')
d.text(30, 212, 'What happens after you press Enter on instagram.com/virat.kohli:', 13, NAVY, 800)
steps = [('1  DNS', 'name to address'), ('2  TCP', 'connection on port 443'), ('3  TLS', 'encryption handshake'),
         ('4  HTTP', 'request and response')]
for i, (a, b) in enumerate(steps):
    x = 30 + i * 228
    lit = i == 3
    d.card(x, 228, 200, 64, a, [b], RED2 if lit else WHITE, RED if lit else LINE, mono=False, tsize=14, lsize=12)
    if i < 3:
        d.arrow(x + 202, 260, x + 226, 260, MIST)
d.text(30, 328, 'TCP delivers the bytes whole and in order. HTTP (HyperText Transfer Protocol) decides what those bytes say:', 12.5, MIST, 500)
d.text(30, 350, 'a few lines of text, written to the same rules by every browser, app and server.', 12.5, MIST, 500)
d.text(30, 378, 'TLS = Transport Layer Security. https uses port 443; plain http uses port 80.', 12.5, MIST, 500)
d.save(OUT, '01-request-response.svg')


# helper: one message block with labelled rows
def message(d, x, y, w, rows, gap=30):
    """rows = [(text, label, colour)]; text in mono on the left, the label on the right."""
    d.box(x, y, w, gap * len(rows) + 20, '#1a2640', NAVY, 10)
    for i, (t, lab, col) in enumerate(rows):
        yy = y + 30 + i * gap
        if t:
            d.text(x + 18, yy, t, 13, WHITE, 600, mono=True)
        if lab:
            d.text(x + w + 18, yy, lab, 12.5, col, 700)


# 2. the request, line by line
d = D(960, 430, 'The real request: curl -v --http1.1 https://www.instagram.com/virat.kohli/ (28 Nov 2026)')
message(d, 30, 80, 560, [('GET /virat.kohli/ HTTP/1.1', 'request line: METHOD  PATH  VERSION', RED),
                         ('Host: www.instagram.com', 'header: which website', BLUE),
                         ('User-Agent: curl/8.16.0', 'header: who is asking', BLUE),
                         ('Accept: */*', 'header: what reply is OK (*/* = any)', BLUE),
                         ('', 'empty line: end of the headers', NAVY),
                         ('(no body)', 'body: empty in a GET', MIST)])
d.chip(30, 300, 70, 32, 'GET', RED2, RED, RED, 13, True, 800)
d.chip(108, 300, 150, 32, '/virat.kohli/', ICE2, ICE, NAVY, 13, True, 700)
d.chip(266, 300, 100, 32, 'HTTP/1.1', ICE2, ICE, NAVY, 13, True, 700)
d.text(65, 352, 'method', 12, RED, 700, 'middle')
d.text(183, 352, 'path', 12, BLUE, 700, 'middle')
d.text(316, 352, 'version', 12, BLUE, 700, 'middle')
d.text(400, 312, 'Header line = name, colon, value. Chrome sends more than 10 of them', 12.5, MIST, 500)
d.text(400, 332, '(its Accept is text/html,... and its User-Agent says Chrome).', 12.5, MIST, 500)
d.text(30, 390, 'The path is the part of the address after the domain: instagram.com/virat.kohli/  ->  /virat.kohli/', 12.5, INK, 600)
d.text(30, 412, 'On the way these lines are encrypted (https); curl shows them as plain text before encrypting.', 12.5, MIST, 500)
d.save(OUT, '02-request-anatomy.svg')

# 3. the response
d = D(960, 400, 'The real response: the same shape, a status line on top')
message(d, 30, 80, 560, [('HTTP/1.1 200 OK', 'status line: VERSION  CODE  MEANING', RED),
                         ('Content-Type: text/html; charset="utf-8"', 'header: what is in the body', BLUE),
                         ('Date: Sat, 28 Nov 2026 04:14:24 GMT', 'header: when it was sent', BLUE),
                         ('Set-Cookie: csrftoken=...', 'header: one of 29 in all', BLUE),
                         ('', 'empty line: end of the headers', NAVY),
                         ('<!DOCTYPE html><html ...', 'body: 726,480 bytes of HTML', MIST)])
d.chip(30, 300, 100, 32, 'HTTP/1.1', ICE2, ICE, NAVY, 13, True, 700)
d.chip(138, 300, 64, 32, '200', RED2, RED, RED, 13, True, 800)
d.chip(210, 300, 56, 32, 'OK', ICE2, ICE, NAVY, 13, True, 700)
d.text(80, 352, 'version', 12, BLUE, 700, 'middle')
d.text(170, 352, 'status code', 12, RED, 700, 'middle')
d.text(238, 352, 'meaning', 12, BLUE, 700, 'middle')
d.text(300, 316, '200 OK = all good, here is your thing. 04:14 GMT = 9:44 AM IST.', 12.5, MIST, 500)
d.text(30, 386, 'HTML = HyperText Markup Language: the code the browser builds the page from.', 12.5, INK, 600)
d.save(OUT, '03-response-anatomy.svg')

# 4. one page, many requests
d = D(960, 330, 'One profile page = more than 60 requests (73 counted, logged out, 28 Nov 2026)')
d.card(30, 90, 210, 80, '1 request', ['GET /virat.kohli/', '-> the HTML'], RED2, RED, mono=True, tsize=15, lsize=12)
d.arrow(244, 130, 300, 130, BLUE)
kinds = [('photos', 'scontent.cdninstagram.com'), ('scripts', 'JavaScript files'), ('styles and fonts', 'CSS, fonts'),
         ('data', 'POST /api/graphql')]
for i, (a, b) in enumerate(kinds):
    x = 306 + (i % 2) * 318
    y = 84 + (i // 2) * 60
    d.card(x, y, 300, 50, a, [b], WHITE, BLUE if i < 3 else RED, mono=False, tsize=13, lsize=11.5)
d.text(30, 236, 'The HTML has no photos inside, only their addresses. For every photo, script and font, the browser sends', 12.5, INK, 600)
d.text(30, 258, 'one more request. Each one has the same shape: a request line, headers, an empty line, a body.', 12.5, INK, 600)
d.text(30, 296, 'See it yourself: DevTools (F12, or Command-Option-I on a Mac) -> Network tab -> reload the page.', 12.5, MIST, 500)
d.save(OUT, '04-one-page-many-requests.svg')

# 5. the methods arrive
d = D(960, 250, 'The methods, as the rules grew')
d.line(60, 150, 900, 150, LINE, 3)
ev = [('1991', 'GET', 'the first HTTP (0.9)'), ('1996', 'POST, HEAD', 'HTTP/1.0, RFC 1945'),
      ('1997', 'PUT, DELETE, OPTIONS', 'HTTP/1.1, RFC 2068'), ('2010', 'PATCH', 'RFC 5789')]
for i, (yr, m, note) in enumerate(ev):
    x = 120 + i * 240
    d.dot(x, 150, 8, RED if i == 0 else BLUE)
    d.text(x, 116, yr, 16, NAVY, 800, 'middle')
    d.chip(x - 100, 170, 200, 32, m, ICE2, ICE, NAVY, 13, True, 800)
    d.text(x, 226, note, 12, MIST, 600, 'middle')
d.save(OUT, '05-methods-timeline.svg')

# 6. GraphQL: one address, the question in the body
d = D(960, 400, 'Why Instagram\'s page sends POST while you only read: GraphQL')
d.text(30, 84, 'A normal (REST) API: a separate address for each thing', 13.5, NAVY, 800)
d.card(30, 100, 130, 60, 'Instagram app', ['on a phone'], WHITE, LINE, mono=False, tsize=13, lsize=11.5)
for i, (lab, pth) in enumerate([('profile', 'GET /users/virat.kohli'), ('posts', 'GET /users/virat.kohli/posts'),
                                ('followers', 'GET /users/virat.kohli/followers')]):
    y = 92 + i * 30
    d.arrow(164, 130, 300, y + 12, BLUE)
    d.chip(306, y, 300, 24, pth, ICE2, ICE, NAVY, 11.5, True, 700)
    d.text(620, y + 17, lab, 12, MIST, 600)
d.text(700, 112, '3 requests,', 12.5, INK, 600)
d.text(700, 132, '3 addresses', 12.5, INK, 600)
d.line(30, 198, 930, 198, LINE, 1.4, True)
d.text(30, 228, 'GraphQL: one address; the body says exactly which fields the app wants', 13.5, RED, 800)
d.card(30, 244, 130, 60, 'Instagram app', ['on a phone'], WHITE, LINE, mono=False, tsize=13, lsize=11.5)
d.arrow(164, 274, 236, 274, RED)
d.box(242, 240, 430, 92, '#1a2640', NAVY, 10)
d.text(258, 264, 'POST /graphql HTTP/1.1', 12.5, WHITE, 700, mono=True)
d.text(258, 284, 'Host: www.instagram.com', 12.5, WHITE, 500, mono=True)
d.text(258, 312, '{ user(username: "virat.kohli")', 12, ICE, 600, mono=True)
d.text(258, 326, '    { full_name profile_pic followers } }', 12, ICE, 600, mono=True)
d.text(690, 262, 'One address for everything.', 12.5, INK, 600)
d.text(690, 284, 'The question goes in the body,', 12.5, INK, 600)
d.text(690, 304, 'so the request is a POST,', 12.5, RED, 700)
d.text(690, 324, 'even when it only reads.', 12.5, RED, 700)
d.text(30, 372, 'GraphQL: a query language for APIs, made at Facebook and opened to everyone in 2015.', 12.5, MIST, 600)
d.text(30, 392, 'The paths and the query are EXAMPLES; Instagram\'s real page sends POST /api/graphql (seen in DevTools, 28 Nov 2026).', 12, MIST, 500)
d.save(OUT, '06-graphql.svg')

# 7. the methods on Instagram's app (EXAMPLE paths)
d = D(960, 430, 'The methods on Instagram\'s app (the paths are EXAMPLES: the app\'s API is not public)')
rows = [('GET', 'read, change nothing', 'GET /users/virat.kohli', 'open a profile; JSON comes back'),
        ('POST', 'create something new', 'POST /posts/{post_id}/comments', 'body {"text": "Great shot!"}; a new post too'),
        ('PUT', 'put exactly this here', 'PUT /users/me/following/virat.kohli', 'follow someone'),
        ('PATCH', 'change one part', 'PATCH /users/me', 'body {"bio": "..."}, the rest stays'),
        ('DELETE', 'remove it', 'DELETE /comments/{comment_id}', 'delete your comment; unfollow too')]
for i, (m, what, p, note) in enumerate(rows):
    y = 80 + i * 60
    d.chip(30, y, 96, 40, m, RED2 if m == 'POST' else ICE2, RED if m == 'POST' else ICE, NAVY, 14, True, 800)
    d.text(140, y + 17, what, 12.5, NAVY, 800)
    d.text(140, y + 35, note, 11.5, MIST, 600)
    d.chip(470, y, 460, 40, p, WHITE, LINE, INK, 12, True, 600)
d.text(30, 392, 'Two small ones: HEAD = a GET without the body; OPTIONS = "which methods work here?"', 12.5, INK, 600)
d.text(30, 414, 'Unfollow = DELETE /users/me/following/virat.kohli: the same address as the follow, the opposite method.', 12, MIST, 600)
d.save(OUT, '07-methods-instagram.svg')

# 8. the four confusing pairs
d = D(960, 470, 'POST, PUT, PATCH, DELETE: four small examples (EXAMPLE requests)')
for c, x, w in [('The job', 30, 190), ('Not this', 230, 340), ('But this', 580, 350)]:
    d.chip(x, 76, w, 30, c, NAVY, NAVY, WHITE, 12.5, False, 700)
pairs = [('1  Change your bio', 'PUT /users/me', 'replaces the whole profile: name,', 'photo and link can be wiped',
          'PATCH /users/me', 'only the bio changes'),
         ('2  Follow someone', 'POST /users/me/following', 'a new follow every time:', 'sent twice, two follows',
          'PUT /users/me/following/virat.kohli', 'once or ten times, one follow'),
         ('3  Upload a new post', 'PUT /posts/???', 'PUT needs the address first;', 'the post\'s ID does not exist yet',
          'POST /posts', 'the server makes the ID'),
         ('4  Archive a post', 'DELETE /posts/{post_id}', 'the post is not gone,', 'it is only hidden',
          'PATCH /posts/{post_id}', 'one field: {"archived": true}')]
for i, (job, bad, b1, b2, good, g1) in enumerate(pairs):
    y = 116 + i * 82
    d.box(30, y, 190, 72, WHITE, LINE)
    d.text(44, y + 42, job, 13, NAVY, 800)
    d.box(230, y, 340, 72, WHITE, LINE)
    d.text(246, y + 24, 'x  ' + bad, 12.5, MIST, 700, mono=True)
    d.text(246, y + 46, b1, 11.5, RED, 600)
    d.text(246, y + 62, b2, 11.5, RED, 600)
    d.box(580, y, 350, 72, ICE2, BLUE)
    d.text(596, y + 30, 'ok ' + good, 12.5, NAVY, 800, mono=True)
    d.text(596, y + 54, g1, 11.5, BLUE, 700)
d.text(30, 458, 'Your profile photo has a fixed place, so changing it can be a PUT: PUT /users/me/profile_pic.', 12, MIST, 600)
d.save(OUT, '08-four-pairs.svg')

# 9. safe and idempotent
d = D(960, 420, 'Safe: nothing changes on the server. Idempotent: once or ten times, the same result')
cols = ['Method', 'Safe', 'Idempotent', 'Sent twice, what happens?']
xs = [30, 170, 290, 430]
ws = [130, 110, 130, 500]
for c, x, w in zip(cols, xs, ws):
    d.chip(x, 80, w, 32, c, NAVY, NAVY, WHITE, 12.5, False, 700)
tab = [('GET', 'yes', 'yes', 'open a profile 100 times: nothing changed'),
       ('HEAD', 'yes', 'yes', 'same as GET, without the body'),
       ('OPTIONS', 'yes', 'yes', 'you asked twice which methods work'),
       ('PUT', 'no', 'yes', 'follow twice: you still follow once'),
       ('DELETE', 'no', 'yes', 'second answer "not found", the comment is gone'),
       ('POST', 'no', 'no', 'two comments, or two payments'),
       ('PATCH', 'no', 'not sure', '"add one item to the cart" twice: two items')]
for r, row in enumerate(tab):
    y = 120 + r * 40
    for k, (t, x, w) in enumerate(zip(row, xs, ws)):
        if k == 0:
            d.chip(x, y, w, 32, t, RED2 if t == 'POST' else ICE2, RED if t == 'POST' else ICE, NAVY, 13, True, 800)
        elif k < 3:
            yes = t == 'yes'
            d.chip(x, y, w, 32, t, WHITE, BLUE if yes else (RED if t == 'no' else LINE),
                   BLUE if yes else (RED if t == 'no' else MIST), 12.5, False, 700)
        else:
            d.chip(x, y, w, 32, t, WHITE, LINE, INK, 12, False, 500)
d.text(30, 408, 'Every safe method is idempotent. PATCH is neither by definition (RFC 5789); POST is never idempotent.', 12.5, MIST, 600)
d.save(OUT, '09-safe-idempotent.svg')

# 10. PUT vs PATCH
d = D(960, 330, 'PUT replaces the whole thing; PATCH changes only the part you send (EXAMPLE profile)')
d.card(30, 84, 250, 120, 'Before', ['name: Amit', 'bio: Hello', 'location: Delhi'], WHITE, LINE, mono=True, tsize=14, lsize=12.5)
d.card(350, 84, 260, 120, 'PUT  {"bio": "Code Man"}', [('name: (gone)', RED), 'bio: Code Man', ('location: (gone)', RED)],
       RED2, RED, mono=True, tsize=13, lsize=12.5)
d.card(680, 84, 250, 120, 'PATCH  {"bio": "Code Man"}', ['name: Amit', ('bio: Code Man', BLUE), 'location: Delhi'],
       ICE2, BLUE, mono=True, tsize=13, lsize=12.5)
d.arrow(284, 144, 344, 144, RED)
d.path('M155 206 C 155 270, 805 270, 805 210', BLUE)
d.text(480, 236, 'PUT says "the profile is now exactly this": what you leave out is gone.', 12.5, RED, 700, 'middle')
d.text(480, 290, 'PATCH says "change only this": send the new bio, the rest stays as it was.', 12.5, BLUE, 700, 'middle')
d.text(480, 314, 'That is why editing only your bio is a PATCH: PATCH /users/me {"bio": ...} (EXAMPLE).', 12.5, MIST, 600, 'middle')
d.save(OUT, '10-put-vs-patch.svg')

# 11. the double payment, and the idempotency key
d = D(960, 470, 'Why a retried POST can charge you twice, and how an idempotency key stops it (EXAMPLE)')
d.text(30, 86, 'Without a key', 14, RED, 800)
d.card(30, 100, 150, 56, 'App', ['in a lift'], WHITE, LINE, mono=False, tsize=13, lsize=11.5)
d.card(780, 100, 150, 56, 'Payment server', ['POST = new payment'], WHITE, LINE, mono=False, tsize=13, lsize=11.5)
d.arrow(184, 112, 776, 112, BLUE)
d.text(480, 104, '1  POST /payments  Rs 499', 12, BLUE, 700, 'middle')
d.arrow(776, 140, 520, 140, RED, dash=True)
d.text(470, 144, 'x', 16, RED, 800, 'middle')
d.text(650, 134, '2  paid; the response is lost', 12, RED, 700, 'middle')
d.arrow(184, 182, 776, 182, RED)
d.text(480, 174, '3  no answer, so it sends the POST again', 12, RED, 700, 'middle')
d.chip(780, 166, 150, 32, 'Rs 499 x 2', RED2, RED, RED, 13, True, 800)
d.line(30, 222, 930, 222, LINE, 1.4, True)
d.text(30, 254, 'With an idempotency key', 14, BLUE, 800)
d.card(30, 268, 150, 56, 'App', ['one key per payment'], WHITE, LINE, mono=False, tsize=13, lsize=11.5)
d.card(780, 268, 150, 56, 'Payment server', ['remembers keys'], WHITE, LINE, mono=False, tsize=13, lsize=11.5)
d.arrow(184, 280, 776, 280, BLUE)
d.text(480, 272, '1  POST /payments   Idempotency-Key: 8f3a...', 12, BLUE, 700, 'middle', True)
d.arrow(184, 350, 776, 350, BLUE)
d.text(480, 342, '2  the retry carries the SAME key', 12, BLUE, 700, 'middle')
d.arrow(776, 380, 184, 380, BLUE)
d.text(480, 398, '3  "seen this key": the first result again, no second payment', 12, BLUE, 700, 'middle')
d.chip(780, 334, 150, 32, 'Rs 499 x 1', ICE2, BLUE, NAVY, 13, True, 800)
d.text(30, 446, 'Stripe takes this header on every POST and keeps keys for at least 24 hours. The amount and the key are examples.', 12, MIST, 600)
d.save(OUT, '11-double-payment.svg')

print('diagrams written to', OUT)
