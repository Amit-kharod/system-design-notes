# System Design (Hindi): Notes

Notes for the **System Design (Hindi)** video series by **Code Man**.

The videos explain each topic step by step in Hindi. These notes are the written version: a little deeper, in simple English, with diagrams, worked examples, code and interview questions. Use them to revise after a video or before an interview.

## Episodes

| Ep | Topic | Video | Notes | PDF |
|---|---|---|---|---|
| 1 | IP Address | [Watch](https://youtu.be/SKMoZyz1eAI) | [Read](ep01-ip-address/README.md) | [Download](ep01-ip-address/ep01-ip-address.pdf) |
| 2 | Subnet Mask, Private IP & NAT | [Watch](https://youtu.be/T-njBlfwpW8) | [Read](ep02-subnet-mask-nat/README.md) | [Download](ep02-subnet-mask-nat/ep02-subnet-mask-nat.pdf) |
| 3 | DNS (Domain Name System) | [Watch](https://youtu.be/VmdwQ-Zo7Uc) | [Read](ep03-dns/README.md) | [Download](ep03-dns/ep03-dns.pdf) |
| 4 | TCP vs UDP | [Watch](https://youtu.be/dI7rIUbGgcw) | [Read](ep04-tcp-udp/README.md) | [Download](ep04-tcp-udp/ep04-tcp-udp.pdf) |
| 5 | How HTTP Works | [Watch](https://youtu.be/eHdgR6WDYsI) | [Read](ep05-http/README.md) | [Download](ep05-http/ep05-http.pdf) |
| 6 | HTTP Status Codes, Headers & Cookies | [Watch](https://youtu.be/NPbAgb-joSk) | [Read](ep06-status-headers-cookies/README.md) | [Download](ep06-status-headers-cookies/ep06-status-headers-cookies.pdf) |
| 7 | HTTP/1.1 vs HTTP/2 vs HTTP/3 | [Watch](https://youtu.be/rj2QsQdeYt8) | [Read](ep07-http-versions/README.md) | [Download](ep07-http-versions/ep07-http-versions.pdf) |
| 8 | How HTTPS Works | [Watch](https://youtu.be/69YapK_UNQA) | [Read](ep08-https/README.md) | [Download](ep08-https/ep08-https.pdf) |
| 9 | OSI Model & TCP/IP Layers | [Watch](https://youtu.be/WgIz9qo7n8k) | [Read](ep09-osi-layers/README.md) | [Download](ep09-osi-layers/ep09-osi-layers.pdf) |
| 10 | What Happens When You Type a URL? | [Watch](https://youtu.be/uF2A3ME6sBM) | [Read](ep10-type-a-url/README.md) | [Download](ep10-type-a-url/ep10-type-a-url.pdf) |
| 11 | Latency & Throughput | [Watch](https://youtu.be/Uk0eiJr6R7w) | [Read](ep11-latency-throughput/README.md) | [Download](ep11-latency-throughput/ep11-latency-throughput.pdf) |
| 12 | Vertical vs Horizontal Scaling | [Watch](https://youtu.be/hN_jPzC8Dck) | [Read](ep12-scaling/README.md) | [Download](ep12-scaling/ep12-scaling.pdf) |
| 13 | Load Balancing: L4 vs L7 & Algorithms | [Watch](https://youtu.be/AO_6d4iWfXw) | [Read](ep13-lb-algorithms/README.md) | [Download](ep13-lb-algorithms/ep13-lb-algorithms.pdf) |
| 14 | Health Checks & Backup Load Balancer | [Watch](https://youtu.be/XUVPbIvt1ik) | [Read](ep14-lb-health-checks/README.md) | [Download](ep14-lb-health-checks/ep14-lb-health-checks.pdf) |

More episodes are added as the videos come out. The whole series is in one playlist: [System Design (Hindi) on YouTube](https://www.youtube.com/playlist?list=PLL6fhUZc55nw).

## What every set of notes has

- **In one minute**: the whole topic in a few lines.
- **The topic, built up from the basics**: every term explained the first time it appears, with its full form.
- **Beyond the video**: the parts the video had no time for.
- **Diagrams** you can redraw in an interview.
- **Worked examples** with real numbers, and code you can run.
- **Interview questions**, each with where it comes from. "Reported" means a candidate wrote about it publicly; "Our question" is one we wrote to test the idea.
- **Try it yourself**: small checks you can run on your own phone or laptop.
- **One-page revision** and the **sources** behind every fact.

## How to use them

1. Watch the video first, and answer every question before its 5-second timer runs out.
2. Read the notes the same day.
3. Before an interview, read only "In one minute", the interview questions and the one-page revision.

## Found a mistake?

Open an issue with the episode number and the line. Corrections are welcome.

## Building the PDF

The diagrams are drawn by code, and the PDF is printed from the same Markdown file, so the notes and the PDF never differ. You need Python 3 with the `markdown` package, and Node.js with `playwright-core` and a Chromium (`npm i playwright-core && npx playwright install chromium`). For Ep 2:

```bash
python3 tools/diagrams_ep02.py
```

```bash
node tools/check_diagrams.mjs ep02-subnet-mask-nat/diagrams
```

```bash
python3 tools/build_pdf.py ep02-subnet-mask-nat "Subnet Mask, Private IP & NAT" 2
```

```bash
node tools/print_pdf.mjs ep02-subnet-mask-nat/notes.html ep02-subnet-mask-nat/ep02-subnet-mask-nat.pdf "Code Man · System Design · Ep 2: Subnet Mask, Private IP & NAT"
```

The first command draws the diagrams, the second checks that no text runs off a diagram, out of its box or over other text, the third writes `notes.html`, and the fourth prints the PDF.
