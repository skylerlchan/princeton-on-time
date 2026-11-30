#!/usr/bin/env python3
"""Apply the report's typography to the pasted Google Doc through the Docs API (via composio).

Usage: ~/.local/py/bin/python style_gdoc.py DOC_ID blocks.json [--breaks]
Reads the live document, matches its body paragraphs to blocks.json in order, then sends
paragraph, text, table and document style requests. --breaks also inserts the page breaks (run once).
"""
import json, re, sys
sys.path.insert(0, str(__import__("pathlib").Path(__file__).parent))
from gdoc_api import get_doc, batch, paragraphs

NAVY, ELEC, INK, MUTE, RULE = "#051C2C", "#2251FF", "#000000", "#656565", "#D0D0D0"
SERIF, SANS, MONO = "Libre Caslon Text", "Inter", "Roboto Mono"
TEXT_W = 468  # pt, 6.5 in


def rgb(h):
    h = h.lstrip("#"); return {"color": {"rgbColor": {"red": int(h[0:2], 16) / 255, "green": int(h[2:4], 16) / 255, "blue": int(h[4:6], 16) / 255}}}


def pt(x): return {"magnitude": x, "unit": "PT"}


def ts(font, weight, size, color=INK, **extra):
    bold = weight >= 700  # Docs only draws Libre Caslon's bold face through the bold flag
    s = {"weightedFontFamily": {"fontFamily": font, "weight": 400 if bold else weight}, "fontSize": pt(size), "foregroundColor": rgb(color), "bold": bold}
    s.update(extra); return s


# kind -> (text style, paragraph style)
BODY_P = dict(lineSpacing=135, spaceAbove=pt(0), spaceBelow=pt(8), indentStart=pt(0), indentFirstLine=pt(0), alignment="START")
HANG = dict(BODY_P, spaceBelow=pt(6), indentStart=pt(16), indentFirstLine=pt(0))
STY = {
    "cover_eyebrow": (ts(SANS, 600, 8.5, ELEC), dict(BODY_P, spaceAbove=pt(150), spaceBelow=pt(14))),
    "cover_title": (ts(SERIF, 700, 44), dict(BODY_P, lineSpacing=100, spaceBelow=pt(16))),
    "cover_sub": (ts(SANS, 300, 15.5), dict(BODY_P, lineSpacing=125, spaceBelow=pt(40))),
    "cover_meta": (ts(SANS, 500, 9.5), dict(BODY_P, spaceBelow=pt(2), borderTop={"color": rgb(INK), "width": pt(0.75), "padding": pt(10), "dashStyle": "SOLID"})),
    "cover_meta2": (ts(SANS, 300, 9.5, MUTE), dict(BODY_P, spaceBelow=pt(120))),
    "eyebrow": (ts(SANS, 600, 8.5, ELEC), dict(BODY_P, spaceAbove=pt(30), spaceBelow=pt(6), keepWithNext=True)),
    "h1": (ts(SERIF, 700, 26), dict(BODY_P, namedStyleType="HEADING_1", lineSpacing=105, spaceBelow=pt(16), keepWithNext=True)),
    "h2": (ts(SERIF, 700, 13.5), dict(BODY_P, namedStyleType="HEADING_2", lineSpacing=115, spaceAbove=pt(22), spaceBelow=pt(6), keepWithNext=True)),
    "body": (ts(SANS, 300, 10), BODY_P),
    "sum_bullet": (ts(SANS, 300, 10.5), dict(HANG, indentStart=pt(18), spaceBelow=pt(12))),
    "bullet": (ts(SANS, 300, 10), HANG),
    "numbered": (ts(SANS, 300, 10), HANG),
    "ex_label": (ts(SANS, 300, 9), dict(BODY_P, spaceAbove=pt(18), spaceBelow=pt(2), keepWithNext=True)),
    "ex_title": (ts(SANS, 500, 11.5), dict(BODY_P, lineSpacing=118, spaceBelow=pt(10), keepWithNext=True)),
    "image": (ts(SANS, 300, 10), dict(BODY_P, lineSpacing=100, spaceBelow=pt(4))),
    "source": (ts(SANS, 300, 7.5, MUTE), dict(BODY_P, lineSpacing=120, spaceAbove=pt(4), spaceBelow=pt(16))),
    "ref": (ts(SANS, 300, 8.5), dict(BODY_P, lineSpacing=125, spaceBelow=pt(6), indentStart=pt(18), indentFirstLine=pt(0))),
    "spacer": (ts(SANS, 300, 2), dict(BODY_P, lineSpacing=100, spaceBelow=pt(0))),
}


def norm(s): return re.sub(r"\s+", " ", s.replace("​", "").replace("\x0b", " ")).strip()


def fields(d): return ",".join(d.keys())


def par_req(s, e, style):
    return {"updateParagraphStyle": {"range": {"startIndex": s, "endIndex": e}, "paragraphStyle": style, "fields": fields(style)}}


def txt_req(s, e, style):
    return {"updateTextStyle": {"range": {"startIndex": s, "endIndex": e}, "textStyle": style, "fields": fields(style)}}


def match(doc, blocks):
    flow = [b for b in blocks if b["kind"] not in ("table", "break")]
    out, k = [], 0
    for el, t, in_table in paragraphs(doc):
        if in_table: continue
        has_img = any("inlineObjectElement" in e for e in el["paragraph"]["elements"])
        has_pb = any("pageBreak" in e for e in el["paragraph"]["elements"])
        n = norm(t)
        if k < len(flow):
            b = flow[k]
            if b["kind"] == "image" and has_img:
                out.append((el, b)); k += 1; continue
            if n and n == norm(b["text"]):
                out.append((el, b)); k += 1; continue
        if not n and not has_img:
            out.append((el, {"kind": "pagebreak" if has_pb else "spacer"})); continue
        raise SystemExit(f"no match at block {k}: doc={n[:70]!r} block={flow[k]['kind']}:{norm(flow[k].get('text', ''))[:70]!r}")
    if k != len(flow): raise SystemExit(f"matched {k} of {len(flow)} blocks")
    return out


def run_reqs(el, kind):
    """Run-level overrides: bold -> Inter Medium, code -> Roboto Mono, leading dash/number -> accent."""
    R = []
    for e in el["paragraph"]["elements"]:
        tr = e.get("textRun"); s, t = e.get("startIndex"), e.get("endIndex")
        if not tr: continue
        st = tr.get("textStyle", {}); fam = st.get("weightedFontFamily", {}).get("fontFamily", "")
        if fam == MONO:
            R.append(txt_req(s, t, {"weightedFontFamily": {"fontFamily": MONO, "weight": 400}, "fontSize": pt(8.3), "bold": False}))
        elif st.get("bold") and kind in ("body", "bullet", "sum_bullet", "numbered", "ref", "source"):
            R.append(txt_req(s, t, {"weightedFontFamily": {"fontFamily": SANS, "weight": 500}, "bold": False}))
        if st.get("italic"): R.append(txt_req(s, t, {"italic": True}))
    if kind in ("bullet", "sum_bullet", "numbered"):
        s0 = el["startIndex"]
        R.append(txt_req(s0, s0 + 1, {"foregroundColor": rgb(ELEC), "weightedFontFamily": {"fontFamily": SANS, "weight": 600 if kind == "numbered" else 300}}))
    return R


NUM = re.compile(r"^[+\-−]?[\d,.]+%?$|^[+\-]?\d[\d,.]*( to [+\-]?[\d,.]+)?%?$|^\d+(st|nd|rd|th)$")


def table_reqs(tbl_el, role):
    R = []; tbl = tbl_el["table"]; start = tbl_el["startIndex"]; nrows, ncols = tbl["rows"], tbl["columns"]
    none = {"color": rgb("#FFFFFF"), "width": pt(0), "dashStyle": "SOLID"}
    hair = {"color": rgb(RULE), "width": pt(0.5), "dashStyle": "SOLID"}
    dark = {"color": rgb(INK), "width": pt(1), "dashStyle": "SOLID"}
    rng = lambda r0, nr: {"tableCellLocation": {"tableStartLocation": {"index": start}, "rowIndex": r0, "columnIndex": 0}, "rowSpan": nr, "columnSpan": ncols}
    if role == "stats":
        cs = {"borderTop": none, "borderBottom": none, "borderLeft": none, "borderRight": none, "paddingLeft": pt(0), "paddingRight": pt(14), "paddingTop": pt(0), "paddingBottom": pt(0), "contentAlignment": "TOP"}
        R.append({"updateTableCellStyle": {"tableRange": rng(0, nrows), "tableCellStyle": cs, "fields": fields(cs)}})
        for c in range(ncols):
            R.append({"updateTableColumnProperties": {"tableStartLocation": {"index": start}, "columnIndices": [c], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": pt(TEXT_W / ncols)}, "fields": "widthType,width"}})
        for ci, cell in enumerate(tbl["tableRows"][0]["tableCells"]):
            for pi, el in enumerate(cell["content"]):
                if "paragraph" not in el: continue
                s, e = el["startIndex"], el["endIndex"]
                if pi == 0:
                    R += [par_req(s, e, dict(BODY_P, lineSpacing=100, spaceBelow=pt(6))), txt_req(s, e, ts(SERIF, 700, 32, ELEC if ci == ncols - 1 else NAVY))]
                else:
                    R += [par_req(s, e, dict(BODY_P, lineSpacing=125, spaceBelow=pt(0))), txt_req(s, e, ts(SANS, 300, 8.5, INK))]
        return R
    cs = {"borderTop": none, "borderLeft": none, "borderRight": none, "borderBottom": hair, "paddingLeft": pt(0), "paddingRight": pt(8), "paddingTop": pt(4.5), "paddingBottom": pt(4.5), "contentAlignment": "MIDDLE"}
    R.append({"updateTableCellStyle": {"tableRange": rng(0, nrows), "tableCellStyle": cs, "fields": fields(cs)}})
    R.append({"updateTableCellStyle": {"tableRange": rng(0, 1), "tableCellStyle": {"borderBottom": dark, "contentAlignment": "BOTTOM"}, "fields": "borderBottom,contentAlignment"}})
    # column widths from text length
    texts = [["".join(norm("".join(x.get("textRun", {}).get("content", "") for p in c["content"] if "paragraph" in p for x in p["paragraph"]["elements"]))) for c in r["tableCells"]] for r in tbl["tableRows"]]
    lens = [max(max(min(len(texts[r][c]), 60) for r in range(nrows)) + 4, 9) for c in range(ncols)]
    tot = sum(lens)
    for c in range(ncols):
        R.append({"updateTableColumnProperties": {"tableStartLocation": {"index": start}, "columnIndices": [c], "tableColumnProperties": {"widthType": "FIXED_WIDTH", "width": pt(round(TEXT_W * lens[c] / tot, 1))}, "fields": "widthType,width"}})
    numeric_col = [c > 0 and sum(bool(NUM.match(texts[r][c])) for r in range(1, nrows)) >= (nrows - 1) * 0.6 for c in range(ncols)]
    for ri, row in enumerate(tbl["tableRows"]):
        for ci, cell in enumerate(row["tableCells"]):
            for el in cell["content"]:
                if "paragraph" not in el: continue
                s, e = el["startIndex"], el["endIndex"]
                R.append(par_req(s, e, dict(BODY_P, lineSpacing=118, spaceBelow=pt(0), alignment="END" if numeric_col[ci] else "START")))
                R.append(txt_req(s, e, ts(SANS, 500, 8, INK) if ri == 0 else ts(SANS, 300, 8.5, INK)))
                for x in el["paragraph"]["elements"]:
                    st = x.get("textRun", {}).get("textStyle", {})
                    if st.get("weightedFontFamily", {}).get("fontFamily") == MONO:
                        R.append(txt_req(x["startIndex"], x["endIndex"], {"weightedFontFamily": {"fontFamily": MONO, "weight": 400}, "fontSize": pt(7.8)}))
    return R


def main(doc_id, blocks_path, do_breaks=False):
    blocks = json.load(open(blocks_path)); doc = get_doc(doc_id)
    pairs = match(doc, blocks)
    R = [{"updateDocumentStyle": {"documentStyle": {"marginTop": pt(66), "marginBottom": pt(60), "marginLeft": pt(72), "marginRight": pt(72), "marginFooter": pt(30),
                                                    "useFirstPageHeaderFooter": True}, "fields": "marginTop,marginBottom,marginLeft,marginRight,marginFooter,useFirstPageHeaderFooter"}}]
    # eyebrows that follow a page break start flush at the top
    after_break = set(); prev = None
    for b in blocks:
        if prev and prev["kind"] == "break": after_break.add(id(b))
        prev = b
    for el, b in pairs:
        kind = b["kind"]
        if kind == "pagebreak": continue
        t, p = STY[kind]; s, e = el["startIndex"], el["endIndex"]
        p = dict(p)
        if id(b) in after_break: p["spaceAbove"] = pt(0)
        R.append(par_req(s, e, p)); R.append(txt_req(s, e - 1 if e - 1 > s else e, t))
        R += run_reqs(el, kind)
    tables = [el for el in doc["body"]["content"] if "table" in el]
    tblocks = [b for b in blocks if b["kind"] == "table"]
    assert len(tables) == len(tblocks), (len(tables), len(tblocks))
    for el, b in zip(tables, tblocks): R += table_reqs(el, b["role"])
    print(f"{len(pairs)} paragraphs matched, {len(tables)} tables, {len(R)} requests")
    batch(doc_id, R)
    if do_breaks:
        # insert page breaks before the block that follows each 'break', bottom-up
        targets = []; flow_iter = iter(pairs); want = []
        nxt = False
        for b in blocks:
            if b["kind"] == "break": nxt = True; continue
            if nxt and b["kind"] != "table": want.append(id(b)); nxt = False
        for el, b in pairs:
            if id(b) in want: targets.append(el["startIndex"])
        reqs = [{"insertPageBreak": {"location": {"index": i}}} for i in sorted(targets, reverse=True)]
        batch(doc_id, reqs); print(f"{len(reqs)} page breaks")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], "--breaks" in sys.argv)
