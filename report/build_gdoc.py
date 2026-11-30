#!/usr/bin/env python3
"""Turn report.md into (1) HTML to paste into a new Google Doc and (2) blocks.json, the ordered list of
paragraph types that style_gdoc.py uses to apply the final typography through the Docs API.

Design (modelled on McKinsey's 2025 reports): Libre Caslon Text Bold headlines, Inter Light body,
Inter Medium lead-ins, em-dash bullets, "Exhibit n" label + action title + grey source line,
hairline tables, one electric-blue accent, navy and greys in the charts.

Usage: ~/.local/py/bin/python build_gdoc.py report.md OUTDIR
"""
import base64, html, io, json, re, sys
from pathlib import Path

from PIL import Image

NAVY, ELEC, INK, MUTE = "#051C2C", "#2251FF", "#000000", "#656565"
SERIF, SANS, MONO = "Libre Caslon Text", "Inter", "Roboto Mono"

COVER_STATS = [("70%", "of Loop Local departures\nleave on time"), ("13%", "leave more than\n1 minute early"),
               ("17%", "leave more than\n5 minutes late"), ("82%", "on time with both changes\n(replay of November)")]
BREAK_BEFORE = {"summary", "1", "Exhibit 1", "Exhibit 8", "4", "4.2", "5", "6", "Appendix A", "Appendix C", "References"}


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)\*(?!\w)", r"<i>\1</i>", s)
    s = re.sub(r"`(.+?)`", rf"<span style=\"font-family:'{MONO}';font-size:8pt\">\1</span>", s)
    return s


def plain(s):
    s = re.sub(r"\*\*(.+?)\*\*", r"\1", s); s = re.sub(r"(?<![\w*])\*(?!\s)(.+?)\*(?!\w)", r"\1", s)
    return re.sub(r"`(.+?)`", r"\1", s)


def p(text, *, font=SANS, size=10, color=INK, bold=False, extra=""):
    w = "font-weight:700;" if bold else ""
    return f"<p style=\"font-family:'{font}';font-size:{size}pt;color:{color};{w}{extra}\">{text}</p>"


def img_data(path, width_in=6.5, max_w=1500):
    """Docs pastes every image at the full 6.5 in text width, so a narrower exhibit is padded with white on the right."""
    im = Image.open(path).convert("RGB")
    if width_in < 6.4:
        canvas = Image.new("RGB", (round(im.width * 6.5 / width_in), im.height), "white"); canvas.paste(im, (0, 0)); im = canvas
    im.thumbnail((max_w * 1.6, 9000)); b = io.BytesIO(); im.save(b, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(b.getvalue()).decode()


def build(md_path, outdir):
    md = Path(md_path).read_text(); base = Path(md_path).parent
    fm, body = re.match(r"---\n(.*?)\n---\n(.*)", md, re.S).groups()
    meta = dict(re.findall(r"^(\w+): (.*)$", fm, re.M))
    H, B = [], []                       # html chunks, blocks
    add = lambda kind, text, h, **k: (H.append(h), B.append(dict(kind=kind, text=text, **k)))

    # ---- cover
    add("cover_eyebrow", "REPORT TO THE MUNICIPALITY OF PRINCETON", p("REPORT TO THE MUNICIPALITY OF PRINCETON", size=8.5, color=ELEC, bold=True))
    add("cover_title", meta["title"], p(meta["title"], font=SERIF, size=46, bold=True))
    add("cover_sub", meta["subtitle"], p(inline(meta["subtitle"]), size=15))
    add("cover_meta", meta["author"], p(meta["author"], size=9, bold=True))
    add("cover_meta2", "CEE 420 Urban AI · " + meta["date"], p("CEE 420 Urban AI · " + meta["date"], size=9))
    cells = "".join(f"<td style=\"vertical-align:top\">{p(n, font=SERIF, size=30, bold=True, color=ELEC if i == 3 else NAVY)}"
                    f"{p(html.escape(l).replace(chr(10), '<br>'), size=8.5)}</td>" for i, (n, l) in enumerate(COVER_STATS))
    H.append(f"<table><tr>{cells}</tr></table>")
    B.append(dict(kind="table", role="stats", rows=[[n + "\n" + l for n, l in COVER_STATS]]))

    exhibit = 0
    lines = body.split("\n"); i = 0
    pending_break = None

    def heading_key(t):
        m = re.match(r"(\d)\. ", t)
        if m: return m.group(1)
        m = re.match(r"(Appendix [A-D])\.", t)
        if m: return m.group(1)
        return t

    while i < len(lines):
        ln = lines[i]
        if not ln.strip() or ln.strip() == r"\pagebreak":
            i += 1; continue
        if ln.startswith("> [!summary]"):
            B.append(dict(kind="break")); H.append("")
            add("eyebrow", "AT A GLANCE", p("AT A GLANCE", size=8.5, color=ELEC, bold=True))
            add("h1", "Summary for the Council", f"<h1 style=\"font-family:'{SERIF}';font-size:28pt;font-weight:700\">Summary for the Council</h1>")
            i += 1
            while i < len(lines) and lines[i].startswith(">"):
                t = lines[i][1:].strip()
                if t.startswith("- "):
                    t = t[2:]; add("sum_bullet", "—\t" + plain(t), p("—\t" + inline(t), size=10.5))
                i += 1
            continue
        if ln.startswith("# "):
            t = ln[2:].strip(); key = heading_key(t)
            if key in BREAK_BEFORE: B.append(dict(kind="break")); H.append("")
            m = re.match(r"(\d)\. (.*)", t); m2 = re.match(r"(Appendix [A-D])\. (.*)", t)
            if m: eb, title = f"SECTION {m.group(1)}", m.group(2)
            elif m2: eb, title = m2.group(1).upper(), m2.group(2)
            else: eb, title = None, t
            if eb: add("eyebrow", eb, p(eb, size=8.5, color=ELEC, bold=True))
            add("h1", title, f"<h1 style=\"font-family:'{SERIF}';font-size:24pt;font-weight:700\">{inline(title)}</h1>")
            i += 1; continue
        if ln.startswith("## "):
            t = ln[3:].strip()
            if t.split(" ")[0] in BREAK_BEFORE: B.append(dict(kind="break")); H.append("")
            add("h2", t, f"<h2 style=\"font-family:'{SERIF}';font-size:13pt;font-weight:700\">{inline(t)}</h2>")
            i += 1; continue
        if ln.startswith("Exhibit:"):
            exhibit += 1; t = ln.split(":", 1)[1].strip()
            if f"Exhibit {exhibit}" in BREAK_BEFORE: B.append(dict(kind="break")); H.append("")
            add("ex_label", f"Exhibit {exhibit}", p(f"Exhibit {exhibit}", size=9))
            add("ex_title", t, p(inline(t), size=11.5, bold=True))
            i += 1; continue
        m = re.match(r"!\[.*?\]\((.+?)\)(\{width=([\d.]+)\})?", ln)
        if m:
            path = (base / m.group(1)).resolve(); w = 6.5
            if "retime_grid" in m.group(1): w = 5.4
            if "fig2_map" in m.group(1): w = 5.3
            if "weekly_page" in m.group(1): w = 3.7
            add("image", "", f"<p><img src=\"{img_data(path, w)}\" style=\"width:6.5in\"></p>", width=w)
            i += 1; continue
        if ln.startswith("Source:") or ln.startswith("From results/"):
            add("source", plain(ln), p(inline(ln), size=7.5, color=MUTE))
            i += 1; continue
        if ln.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-+:?", c) for c in cells): rows.append(cells)
                i += 1
            th = "".join(f"<th style=\"text-align:left\">{p(inline(c), size=8, bold=True)}</th>" for c in rows[0])
            tb = "".join("<tr>" + "".join(f"<td>{p(inline(c), size=8.5)}</td>" for c in r) + "</tr>" for r in rows[1:])
            H.append(f"<table style=\"border-collapse:collapse\"><tr>{th}</tr>{tb}</table>")
            B.append(dict(kind="table", role="data", rows=[[plain(c) for c in r] for r in rows]))
            continue
        if re.match(r"- ", ln):
            t = ln[2:]; add("bullet", "—\t" + plain(t), p("—\t" + inline(t)))
            i += 1; continue
        m = re.match(r"(\d)\. (.*)", ln)
        if m:
            add("numbered", f"{m.group(1)}\t" + plain(m.group(2)), p(f"<b>{m.group(1)}</b>\t" + inline(m.group(2))))
            i += 1; continue
        if any(x["kind"] == "h1" and x["text"] == "References" for x in B):
            add("ref", plain(ln), p(inline(ln), size=8.5))
            i += 1; continue
        add("body", plain(ln), p(inline(ln)))
        i += 1

    out = Path(outdir); out.mkdir(parents=True, exist_ok=True)
    (out / "paste.html").write_text("\n".join(h for h in H if h))
    (out / "blocks.json").write_text(json.dumps(B, indent=1))
    print(f"{len(B)} blocks, {exhibit} exhibits, html {sum(map(len, H)) // 1024} KB -> {out}")


if __name__ == "__main__":
    build(sys.argv[1], sys.argv[2])
