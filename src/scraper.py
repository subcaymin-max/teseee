import re, time, random
import requests
import html5lib
import elementpath
from xml.etree import ElementTree as ET
from urllib.parse import urlparse, urlunparse
from typing import Dict, Any, List, Optional, Tuple

UA_LIST = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.3 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/127.0.0.0 Safari/537.36",
]

BASE_HEADERS = {
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Cache-Control": "no-cache",
    "Pragma": "no-cache",
    "DNT": "1",
    "Connection": "keep-alive",
    "Upgrade-Insecure-Requests": "1",
}

def fetch(url: str) -> Tuple[Optional[str], int, str]:
    for ua in UA_LIST:
        headers = dict(BASE_HEADERS)
        headers["User-Agent"] = ua
        try:
            resp = requests.get(url, headers=headers, timeout=25, allow_redirects=True)
            status = resp.status_code
            try:
                text = resp.text or resp.content.decode(resp.encoding or "utf-8", errors="ignore")
            except Exception:
                text = None
            if text:
                return text, status, text[:1000]
        except Exception:
            time.sleep(0.4)
            continue
    return None, 0, ""

def strip_namespaces(elem: ET.Element):
    for el in elem.iter():
        if '}' in el.tag:
            el.tag = el.tag.split('}', 1)[1]
        for k in list(el.attrib.keys()):
            if '}' in k:
                v = el.attrib.pop(k)
                el.attrib[k.split('}', 1)[1]] = v

def to_doc(html_text: str) -> Optional[ET.Element]:
    try:
        root = html5lib.parse(html_text, treebuilder="etree")
        strip_namespaces(root)
        return root
    except Exception:
        return None

def norm_ws(s: str) -> str:
    import re as _re
    return _re.sub(r"\\s+", " ", (s or "").strip())

def canonical_href(h: str) -> str:
    if not h:
        return ""
    try:
        u = urlparse(h.strip())
        return urlunparse((u.scheme, u.netloc, u.path, "", "", ""))
    except Exception:
        return h.strip()

def element_string_value(node: ET.Element) -> str:
    parts = []
    def _walk(n):
        if n.text:
            parts.append(n.text)
        for c in list(n):
            _walk(c)
            if c.tail:
                parts.append(c.tail)
    _walk(node)
    return norm_ws("".join(parts))

def xpath_select(doc: ET.Element, xpath: str):
    try:
        return list(elementpath.select(doc, xpath))
    except Exception:
        return []

def extract_all_text(doc: ET.Element, xpath: str, limit: int = 50) -> List[str]:
    out = []
    nodes = xpath_select(doc, xpath)
    for n in nodes[:limit]:
        if isinstance(n, ET.Element):
            out.append(element_string_value(n))
        else:
            out.append(norm_ws(str(n)))
    return [x for x in out if x]

def extract_anchor_all(doc: ET.Element, xpath: str, limit: int = 20):
    out = []
    nodes = xpath_select(doc, xpath)
    for n in nodes[:limit]:
        if isinstance(n, ET.Element):
            out.append({"anchor": element_string_value(n), "href": canonical_href(n.get("href",""))})
        else:
            s = norm_ws(str(n))
            if s.startswith("http"):
                out.append({"anchor": "", "href": canonical_href(s)})
            else:
                out.append({"anchor": s, "href": ""})
    return [x for x in out if (x.get("anchor") or x.get("href"))]

def test_xpath_from_html(html_text: str, xpath: str, field: str):
    doc = to_doc(html_text)
    if doc is None:
        return {"ok": False, "error": "Failed to parse provided HTML"}
    if field == "website":
        results = extract_anchor_all(doc, xpath, limit=20)
        return {"ok": True, "results": results}
    else:
        vals = extract_all_text(doc, xpath, limit=50)
        return {"ok": True, "results": vals}

def test_xpath_from_url(url: str, xpath: str, field: str):
    html, status, preview = fetch(url)
    if not html:
        return {"ok": False, "status": status, "error": "Failed to fetch HTML", "preview": preview}
    doc = to_doc(html)
    if doc is None:
        return {"ok": False, "status": status, "error": "Failed to parse HTML", "preview": preview}
    if field == "website":
        results = extract_anchor_all(doc, xpath, limit=20)
        return {"ok": True, "status": status, "results": results, "preview": preview}
    else:
        vals = extract_all_text(doc, xpath, limit=50)
        return {"ok": True, "status": status, "results": vals, "preview": preview}
