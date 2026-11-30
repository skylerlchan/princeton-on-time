"""Tiny wrapper over composio's Google Docs tools: get_doc(id) -> document dict; batch(id, requests)."""
import json, subprocess, tempfile, os

def _run(slug, payload):
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, dir=None) as f:
        json.dump(payload, f); p = f.name
    out = subprocess.run(["composio", "execute", slug, "-d", "@" + p], capture_output=True, text=True)
    os.unlink(p)
    try:
        r = json.loads(out.stdout)
    except Exception:
        raise RuntimeError(out.stdout[-2000:] + out.stderr[-2000:])
    if r.get("storedInFile"):
        r = json.load(open(r["outputFilePath"]))
    if not r.get("successful", True):
        raise RuntimeError(str(r.get("error"))[:2000])
    return r

def get_doc(doc_id):
    r = _run("GOOGLEDOCS_GET_DOCUMENT_BY_ID", {"id": doc_id})
    d = r.get("data", r); d = d.get("response_data", d)
    return d if "body" in d else d.get("document", d)

def batch(doc_id, reqs, chunk=120):
    for i in range(0, len(reqs), chunk):
        _run("GOOGLEDOCS_UPDATE_EXISTING_DOCUMENT", {"document_id": doc_id, "edit_docs": reqs[i:i + chunk]})

def paragraphs(doc):
    """Yield (element, text) for body paragraphs, including those inside table cells (with a 'cell' flag)."""
    def walk(content, in_table=False):
        for el in content:
            if "paragraph" in el:
                t = "".join(e.get("textRun", {}).get("content", "") for e in el["paragraph"]["elements"])
                yield el, t, in_table
            elif "table" in el:
                for row in el["table"]["tableRows"]:
                    for cell in row["tableCells"]:
                        yield from walk(cell["content"], True)
    yield from walk(doc["body"]["content"])
