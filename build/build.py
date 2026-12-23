"""Draws every SVG in ../assets. Run: pip install fonttools brotli uharfbuzz && python build.py
To redraw one picture: python build.py ukraine

Text is converted to outlines because GitHub shows SVGs as images, where web fonts do not load.
Animations play once and then stay still.
"""
import datetime, io, math, pathlib, re, sys, zoneinfo
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

HERE = pathlib.Path(__file__).parent
OUT = HERE.parent / "assets"
THEMES = {
    "dark": dict(ink="#f0f6fc", mute="#9da7b3", line="#30363d", card="#151a24", acc="#a3a8f0", soft="#262b45", warn="#e8a34c"),
    "light": dict(ink="#1f2328", mute="#59636e", line="#d5d9e6", card="#f6f7fc", acc="#4f55a8", soft="#e3e5f6", warn="#b86a10"),
}


class Font:
    def __init__(self, name):
        f = TTFont(HERE / "fonts" / name)
        f.flavor = None
        b = io.BytesIO()
        f.save(b)
        self.tt, self.gs, self.order = f, f.getGlyphSet(), f.getGlyphOrder()
        self.hb = hb.Font(hb.Face(b.getvalue()))
        self.upm = f["head"].unitsPerEm

    def shape(self, s):
        buf = hb.Buffer()
        buf.add_str(s)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf)
        assert all(i.codepoint for i in buf.glyph_infos), f"missing glyph in {s!r}"
        return list(zip(buf.glyph_infos, buf.glyph_positions))

    def width(self, s, size):
        return sum(p.x_advance for _, p in self.shape(s)) * size / self.upm

    def path(self, s, x, y, size):
        k, pen = size / self.upm, SVGPathPen(self.gs, lambda v: f"{v:.1f}".rstrip("0").rstrip("."))
        for i, p in self.shape(s):
            self.gs[self.order[i.codepoint]].draw(
                TransformPen(pen, (k, 0, 0, -k, x + p.x_offset * k, y)))
            x += p.x_advance * k
        return pen.getCommands()


B, S, D = (Font(f"schibsted-grotesk-latin-{w}-normal.woff2") for w in (400, 600, 700))


def text(s, x, y, size, fill, font=B, anchor=0, extra=""):
    x -= font.width(s, size) * anchor
    return f'<path fill="{fill}" {extra} d="{font.path(s, x, y, size)}"/>'


def para(s, x, y, size, fill, width, font=B, lead=1.45):
    lines, cur = [], ""
    for w in s.split():
        t = f"{cur} {w}".strip()
        if font.width(t, size) > width:
            lines.append(cur)
            cur = w
        else:
            cur = t
    lines.append(cur)
    return "".join(text(l, x, y + i * size * lead, size, fill, font) for i, l in enumerate(lines))


def save(name, theme, w, h, body, css=""):
    css += "@media(prefers-reduced-motion:reduce){*{animation:none!important}}"
    (OUT / f"{name}-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
        f"<style>{css}</style>{body}</svg>")


def panel(x, y, w, h, c):
    return f'<rect x="{x+.5}" y="{y+.5}" width="{w-1}" height="{h-1}" rx="12" fill="{c["card"]}" stroke="{c["line"]}"/>'


def header(t, c, m):
    """Name, role, and an illustrative signal: normal, incident, cause found, stable."""
    w, h = (360, 300) if m else (840, 316)
    p = 22 if m else 40
    b = panel(0, 0, w, h, c)
    if m:
        b += text("Serhii Bilofastov", p, 54, 34, c["ink"], D) + text("Engineering lead, hands-on backend", p, 86, 18, c["acc"], S)
        b += text("Kyiv, Ukraine", p, 111, 15, c["mute"])
    else:
        b += text("Serhii Bilofastov", p, 86, 56, c["ink"], D) + text("Engineering lead, hands-on backend", p, 124, 24, c["acc"], S)
        b += text("Kyiv, Ukraine", w - p, 84, 17, c["mute"], anchor=1)
    base, amp = h - 48, (84 if m else 90)
    x1, x2, x3 = w * .30, w * .50, w * .62

    def f(x):
        n = 4 * math.sin(x * .11) + 3 * math.sin(x * .29 + 1)
        if x < x1:
            return base - n
        if x < x2:
            u = (x - x1) / (x2 - x1)
            return base - n - amp * u ** 1.3 - 11 * math.sin(u * 23) * u * (1 - u) * 2.4
        if x < x3:
            u = (x - x2) / (x3 - x2)
            e = u * u * (3 - 2 * u)
            return base - n * (1 - e) - amp * (1 - e) + 6 * e
        return base + 6

    def seg(a, z):
        n = max(2, int((z - a) / 3))
        return "M" + "L".join(f"{a+(z-a)*i/n:.1f} {f(a+(z-a)*i/n):.1f}" for i in range(n + 1))
    end = w - p - 5
    b += f'<path d="M{p} {h-28}H{w-p}" stroke="{c["line"]}"/>'
    css = ("@keyframes d{from{stroke-dashoffset:1}to{stroke-dashoffset:0}}@keyframes o{from{opacity:0}}"
           ".l{fill:none;stroke-width:2.5;stroke-linecap:round;stroke-linejoin:round;stroke-dasharray:1 1;animation:d both}.o{animation:o .5s ease-out both}")
    for a, z, col, dl, du in ((p, x1, c["mute"], 0, .7), (x1, x2, c["warn"], .7, .8), (x2, end, c["acc"], 1.8, 1.1)):
        b += f'<path class="l" pathLength="1" style="animation-duration:{du}s;animation-delay:{dl}s;animation-timing-function:linear" stroke="{col}" d="{seg(a, z)}"/>'
    fs = 13 if m else 15
    b += f'<g class="o" style="animation-delay:1.4s"><circle cx="{x2:.1f}" cy="{f(x2-.01):.1f}" r="5.5" fill="{c["card"]}" stroke="{c["warn"]}" stroke-width="2.5"/>'
    b += text("Cause found", x2 + 14, f(x2 - .01) + 5, fs, c["ink"], S) + "</g>"
    b += f'<g class="o" style="animation-delay:2.8s"><circle cx="{end}" cy="{base+6}" r="5" fill="{c["acc"]}"/>'
    b += text("Stable", w - p, base - 9, fs, c["ink"], S, 1) + "</g>"
    save("header" + m, t, w, h, b, css)


FOCUS = [("PHP backend", ["Core platforms, APIs and admin panels", "Laravel, MySQL, Redis, Elasticsearch", "New services built from scratch", "Integration and acceptance tests"],
          "M7 7L0 14L7 21M23 7L30 14L23 21M18 4L12 24"),
         ("Troubleshooting", ["Production errors, via Sentry and Kibana", "Slow spots in systems under high load", "Failures between services and integrations", "Gaps in process and communication, too"],
          "M12 21a9 9 0 1 0 0-18a9 9 0 0 0 0 18M18.5 18.5L26 26M7.5 12H10L11.5 8.5L13 15L14.2 12H16.5"),
         ("Leadership", ["Mentoring engineers and growing the team", "Setting up processes that people follow", "Sprint planning and backlog with the PO", "Code quality and shared practices"],
          "M12 11a4 4 0 1 0 0-8a4 4 0 0 0 0 8M3 25v-3a7 7 0 0 1 7-7h4a7 7 0 0 1 7 7v3M20 4a4 4 0 0 1 0 7M24 16a6 6 0 0 1 4 6v3"),
         ("Legacy and migrations", ["Refactoring large, old codebases", "Moving from a monolith to microservices", "Migrating data out of legacy systems", "REST and GraphQL contracts"],
          "M3 5H13V15H3ZM18 14H28V24H18ZM18 7H23V10M13 22H8V19"),
         ("Working with AI agents", ["Daily work with Claude Code and Codex", "Project rules and decisions agents follow", "Hooks that stop a commit if checks fail", "Tests proven to catch real breakage"],
          "M4 9H26V24H4ZM15 9V4M11 15V18M19 15V18M1 14V19M29 14V19")]


def focus(t, c, m):
    cw, ch, g = (360, 194, 12) if m else (412, 204, 16)
    b = ""
    for i, (n, items, ic) in enumerate(FOCUS):
        x, y = (0, i * (ch + g)) if m else (i % 2 * (cw + g), i // 2 * (ch + g))
        p = 20 if m else 24
        wide = not m and i == 4  # the fifth card spans both columns
        b += panel(x, y, 840 if wide else cw, 144 if wide else ch, c)
        b += f'<path transform="translate({x+p} {y+20})" fill="none" stroke="{c["acc"]}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" d="{ic}"/>'
        b += text(n, x + p + 42, y + 41, 20 if m else 21, c["ink"], D)
        for k, it in enumerate(items):
            fs, yy = (14.5 if m else 16), y + 78 + k * (28 if m else 30)
            assert B.width(it, fs) < cw - 2 * p - 15, it
            xx = x + p
            if wide:
                xx, yy = xx + k % 2 * (cw + g), y + 78 + k // 2 * 30
            b += f'<circle cx="{xx+3}" cy="{yy-5}" r="2.5" fill="{c["acc"]}"/>' + text(it, xx + 16, yy, fs, c["mute"])
    save("focus" + m, t, *((cw, 5 * ch + 4 * g) if m else (840, 2 * ch + 2 * g + 144)), b)


TODAY = datetime.datetime.now(zoneinfo.ZoneInfo("Europe/Kyiv")).date()
NOW = TODAY.year + TODAY.month / 12  # the current bar grows by itself
WORK = [("High-load e-commerce and marketplace", 2022, NOW), ("Logistics system built from scratch", 2021, 2022),
        ("Multi-language support, monolith split", 2019, 2021), ("Leading a team, REST APIs", 2018, 2019),
        ("Full-stack web products", 2016, 2018)]


def career(t, c, m):
    w, x0, x1, rh, top = (360, 4, 356, 62, 28) if m else (840, 330, 836, 46, 34)
    u, h = (x1 - x0) / (TODAY.year - 2015), top + len(WORK) * rh + 4
    css = "@keyframes g{from{transform:scaleX(0)}}.b{transform-box:fill-box;transform-origin:left;animation:g .7s cubic-bezier(.2,.8,.2,1) both}"
    b = ""
    for yr in range(2016, TODAY.year + 1, 2):
        x = x0 + (yr - 2016) * u
        b += f'<path d="M{x:.1f} {top-6}V{h}" stroke="{c["line"]}"/>' + text(str(yr), x + (0 if m else 5), 15, 13, c["mute"])
    for i, (n, a, z) in enumerate(WORK):
        y, x = top + i * rh, x0 + (a - 2016) * u
        if m:  # labels sit on a strip so the year lines do not cross them
            b += f'<rect x="0" y="{y+6}" width="{w}" height="26" rx="5" fill="{c["card"]}"/>' + text(n, 8, y + 24, 15, c["ink"], S)
        else:
            assert S.width(n, 16) < x0 - 14, n
            b += text(n, 2, y + 28, 16, c["ink"], S)
        b += f'<rect class="b" style="animation-delay:{(len(WORK)-1-i)*.12:.2f}s" x="{x+1:.1f}" y="{y+(37 if m else 12)}" width="{(z-a)*u-2:.1f}" height="{14 if m else 22}" rx="5" fill="{c["acc"]}"/>'
    save("career" + m, t, w, h, b, css)


STACK = [("Main", [("php", "PHP"), ("laravel", "Laravel"), ("mysql", "MySQL")]),
         ("PHP tools", [("", "Codeception"), ("", "PHPStan"), ("", "Twig")]),
         ("Data, queues", [("redis", "Redis"), ("elasticsearch", "Elasticsearch"), ("clickhouse", "ClickHouse"), ("postgresql", "PostgreSQL"), ("rabbitmq", "RabbitMQ")]),
         ("APIs", [("", "REST"), ("graphql", "GraphQL"), ("google", "Google APIs")]),
         ("Diagnostics", [("sentry", "Sentry"), ("kibana", "Kibana")]),
         ("Delivery", [("docker", "Docker"), ("jenkins", "Jenkins"), ("githubactions", "GitHub Actions"), ("git", "Git")]),
         ("AI agents", [("claude", "Claude Code"), ("", "Codex"), ("", "OpenAI")]),
         ("Also", [("javascript", "JavaScript"), ("typescript", "TypeScript"), ("react", "React"), ("nodedotjs", "Node.js"), ("go", "Go")])]


def icon(name):
    return re.search(r' d="([^"]+)"', (HERE / "icons" / f"{name}.svg").read_text())[1]


def stack(t, c, m):
    w, b, y = (360 if m else 840), "", 0
    for k, (g, items) in enumerate(STACK):
        big = k == 0
        fs, ic, ph = ((18, 24, 48) if big else (15, 18, 38)) if m else ((21, 28, 58) if big else (16, 20, 42))
        x = 0 if m else 130
        if m:
            b += text(g, 2, y + 16, 14.5, c["mute"], S)
            y += 28
        else:
            b += text(g, 2, y + ph / 2 + 6, 16, c["mute"], S)
        for f, n in items:
            tw = S.width(n, fs)
            pw = tw + (ic + (31 if big else 28) if f else 26)
            if x + pw > w:
                x, y = (0 if m else 130), y + ph + 8
            fill, col = (c["soft"], c["acc"]) if big else (c["card"], c["mute"])
            b += f'<rect x="{x+.5:.1f}" y="{y+.5}" width="{pw-1:.1f}" height="{ph-1}" rx="9" fill="{fill}" stroke="{c["line"]}"/>'
            if f:
                b += f'<path transform="translate({x+11:.1f} {y+(ph-ic)/2}) scale({ic/24:.3f})" fill="{col}" d="{icon(f)}"/>'
            b += text(n, x + (ic + 19 if f else 13), y + ph / 2 + fs * .35, fs, c["ink"], S)
            x += pw + 8
        y += ph + 14
    save("stack" + m, t, w, y - 13, b)


def buttons(t, c, _):
    for n, l in (("email", "Email"), ("linkedin", "LinkedIn"), ("telegram", "Telegram"), ("x", "X / Twitter")):
        w = round(S.width(l, 16) + 62)
        b = panel(0, 0, w, 44, c) + text(l, 45, 27.5, 16, c["ink"], S)
        if n == "email":
            b += f'<path fill="none" stroke="{c["acc"]}" stroke-width="2" stroke-linejoin="round" d="M17 15.5H36V29.5H17ZM17 16.5L26.5 24L36 16.5"/>'
        elif n == "linkedin":
            b += f'<rect x="17" y="13" width="18" height="18" rx="4" fill="{c["acc"]}"/>' + text("in", 26, 26.6, 13, c["card"], D, .5)
        else:
            b += f'<path transform="translate(17 13) scale(.75)" fill="{c["acc"]}" d="{icon(n)}"/>'
        save("btn-" + n, t, w, 44, b)


def ukraine(t, c, m):
    """Day counter; .github/workflows/daily.yml redraws it every night, together with the career chart."""
    day = f"{(TODAY - datetime.date(2022, 2, 24)).days + 1:,}"
    w, h = (360, 176) if m else (840, 112)
    b = panel(0, 0, w, h, c)
    fw, x = (8, 26) if m else (12, 40)
    b += (f'<clipPath id="k"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="11"/></clipPath><g clip-path="url(#k)">'
          f'<rect width="{fw}" height="{h/2}" fill="#0057b7"/><rect y="{h/2}" width="{fw}" height="{h/2}" fill="#ffd700"/></g>')
    if m:
        b += text("Stand with Ukraine", x, 42, 22, c["ink"], D)
        b += para(f"Day {day} of Russia's full-scale war against my country. Your support helps us hold on.", x, 70, 15, c["mute"], w - x - 20)
        bx, by = x, 120
    else:
        b += text("Stand with Ukraine", x, 49, 24, c["ink"], D)
        b += text(f"Day {day} of Russia's full-scale war against my country. Your support helps us hold on.", x, 79, 16, c["mute"])
        bx, by = 0, 34
    bw = 126
    bx = bx or w - bw - 28
    b += f'<rect x="{bx}" y="{by}" width="{bw}" height="{40 if m else 44}" rx="9" fill="#0057b7"/>' + text("Help Ukraine", bx + bw / 2, by + (25.5 if m else 27.5), 16, "#ffffff", S, .5)
    save("ukraine" + m, t, w, h, b)


OUT.mkdir(exist_ok=True)
only = sys.argv[1:]
for t, c in THEMES.items():
    for f in (header, ukraine, focus, career, stack):
        if not only or f.__name__ in only:
            f(t, c, ""), f(t, c, "-m")
    if not only:
        buttons(t, c, "")
