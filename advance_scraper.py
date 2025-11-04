# advanced_scraper.py
# v6 — Advanced sitemap-first scraper with Brotli-safe networking, XML/GZ sitemaps,
#      relevance ranking, rich HTML extraction, and hiring/event signals.
#
# Requires: aiohttp
# Optional: brotli, beautifulsoup4, selectolax
#
# Usage (async):
#   from advanced_scraper import scrape_company
#   result = asyncio.run(scrape_company("https://www.joinswsh.com/"))
#
# CLI:
#   python advanced_scraper.py https://www.joinswsh.com/

import asyncio
import aiohttp
import re
import io
import gzip
import zlib
import sys
import json
from dataclasses import dataclass
from typing import List, Dict, Any, Optional, Tuple, Iterable
from urllib.parse import urljoin, urlparse
from xml.etree import ElementTree as ET

# ---------- Config ----------
CONCURRENCY = 8
TIMEOUT = aiohttp.ClientTimeout(total=35)
RETRY_STATUS = {408, 409, 425, 429, 500, 502, 503, 504}
HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                   "AppleWebKit/537.36 (KHTML, like Gecko) "
                   "Chrome/120.0.0.0 Safari/537.36 ProspectBot/6"),
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Encoding": "br, gzip, deflate",
    "Cache-Control": "no-cache",
}

# page buckets and URL heuristics
BUCKET_HINTS = {
    "careers": ["career", "jobs", "join-us", "join", "work-with-us", "open-roles", "vacancies"],
    "blog": ["blog", "updates", "news", "press", "stories", "articles"],
    "case_studies": ["case-stud", "customer-stor", "customers/", "/customers"],
    "customers": ["customers"],
    "about": ["our-story", "about", "company", "who-we-are"],
    "team": ["team", "people", "leadership", "founders"],
    "partners": ["partners", "partnership"],
    "faq": ["faq"],
    "pricing": ["pricing", "plans"],
    "product": ["product", "platform", "features", "solutions"],
    "contact": ["contact"],
}
BUCKET_PRIORITY = [
    "careers", "blog", "news", "case_studies", "customers",
    "pricing", "product", "about", "team", "partners", "faq", "contact", "homepage"
]
MAX_PAGES_PER_BUCKET = 1  # keep it lean and targeted
MAX_SNIPPETS = 6
MAX_LINKS = 25

# ---------- Utilities ----------

def netloc(url: str) -> str:
    try:
        return urlparse(url).netloc.lower()
    except Exception:
        return ""

def same_org(a: str, b: str) -> bool:
    na, nb = netloc(a), netloc(b)
    if not na or not nb:
        return True
    pa, pb = na.split("."), nb.split(".")
    return pa[-2:] == pb[-2:]

def normalize_url(base: str, href: str) -> Optional[str]:
    if not href:
        return None
    href = href.strip()
    if href.startswith(("mailto:", "tel:", "javascript:")):
        return None
    try:
        return urljoin(base, href)
    except Exception:
        return None

def guess_bucket_from_url(u: str) -> str:
    path = urlparse(u).path.lower().strip("/")
    if not path:
        return "homepage"
    for bucket, hints in BUCKET_HINTS.items():
        for h in hints:
            if h in path:
                return "blog" if bucket == "blog" else bucket
    return "product" if any(k in path for k in ["feature", "solution"]) else "homepage"

def safe_json_load(s: str) -> Any:
    try:
        return json.loads(s)
    except Exception:
        return None

# ---------- Compression helpers ----------

def decompress_by_header(raw: bytes, encoding: Optional[str]) -> bytes:
    enc = (encoding or "").lower()
    if enc == "br":
        try:
            import brotli  # type: ignore
            return brotli.decompress(raw)
        except Exception:
            return raw  # fallback: let text decode ignore errors
    if enc == "gzip":
        try:
            return gzip.decompress(raw)
        except Exception:
            return raw
    if enc == "deflate":
        try:
            return zlib.decompress(raw, -zlib.MAX_WBITS)
        except Exception:
            try:
                return zlib.decompress(raw)
            except Exception:
                return raw
    return raw

def gunzip_if_needed(raw: bytes, url: str) -> bytes:
    if url.lower().endswith(".gz"):
        try:
            return gzip.decompress(raw)
        except Exception:
            return raw
    return raw

# ---------- HTML parsing (BeautifulSoup / selectolax / fallback) ----------

def parse_html(url: str, html: str) -> Dict[str, Any]:
    title, meta_desc = "", ""
    h1h3, paras, links = [], [], []
    og = {}
    tw = {}
    jsonld = []

    # Try selectolax first (fast)
    try:
        from selectolax.parser import HTMLParser  # type: ignore
        tree = HTMLParser(html)

        t = tree.css_first("title")
        if t and t.text():
            title = t.text().strip()

        md = tree.css_first('meta[name="description"]')
        if md and md.attributes.get("content"):
            meta_desc = md.attributes["content"].strip()

        for tag in tree.css("h1,h2,h3"):
            txt = (tag.text() or "").strip()
            if txt:
                h1h3.append(txt)

        for p in tree.css("p"):
            txt = (p.text() or "").strip()
            if txt:
                paras.append(txt)
            if len(paras) >= MAX_SNIPPETS:
                break

        for a in tree.css("a"):
            href = a.attributes.get("href")
            absu = normalize_url(url, href) if href else None
            if not absu:
                continue
            txt = (a.text() or "").strip()
            links.append({"url": absu, "text": txt, "category": ""})
            if len(links) >= MAX_LINKS:
                break

        # OpenGraph/Twitter
        for m in tree.css("meta"):
            name = (m.attributes.get("name") or m.attributes.get("property") or "").lower()
            content = m.attributes.get("content")
            if not name or not content:
                continue
            if name.startswith("og:"):
                og[name] = content
            if name.startswith("twitter:"):
                tw[name] = content

        for s in tree.css('script[type="application/ld+json"]'):
            raw = s.text() or ""
            parsed = safe_json_load(raw.strip())
            if parsed is not None:
                jsonld.append(parsed)

        return {
            "title": title, "meta_description": meta_desc,
            "headings": h1h3, "paragraphs": paras, "links": links,
            "og": og, "twitter": tw, "structured_data": {"json_ld": jsonld},
        }
    except Exception:
        pass

    # Try BeautifulSoup
    try:
        from bs4 import BeautifulSoup  # type: ignore
        soup = BeautifulSoup(html, "html.parser")

        if soup.title and soup.title.string:
            title = soup.title.string.strip()

        md = soup.find("meta", attrs={"name": "description"})
        if md and md.get("content"):
            meta_desc = md["content"].strip()

        for tag in soup.find_all(re.compile("^h[1-3]$")):
            t = (tag.get_text(" ", strip=True) or "").strip()
            if t:
                h1h3.append(t)

        for p in soup.find_all("p"):
            t = (p.get_text(" ", strip=True) or "").strip()
            if t:
                paras.append(t)
            if len(paras) >= MAX_SNIPPETS:
                break

        for a in soup.find_all("a", href=True):
            absu = normalize_url(url, a["href"])
            if not absu:
                continue
            txt = (a.get_text(" ", strip=True) or "").strip()
            links.append({"url": absu, "text": txt, "category": ""})
            if len(links) >= MAX_LINKS:
                break

        for m in soup.find_all("meta"):
            name = ((m.get("name") or m.get("property") or "")).lower()
            content = m.get("content")
            if not name or not content:
                continue
            if name.startswith("og:"):
                og[name] = content
            if name.startswith("twitter:"):
                tw[name] = content

        for s in soup.find_all("script", type="application/ld+json"):
            raw = s.string or s.text or ""
            parsed = safe_json_load((raw or "").strip())
            if parsed is not None:
                jsonld.append(parsed)

        return {
            "title": title, "meta_description": meta_desc,
            "headings": h1h3, "paragraphs": paras, "links": links,
            "og": og, "twitter": tw, "structured_data": {"json_ld": jsonld},
        }
    except Exception:
        pass

    # Super-light fallback
    tit_m = re.search(r"<title>(.*?)</title>", html, re.I | re.S)
    if tit_m:
        title = re.sub(r"\s+", " ", tit_m.group(1)).strip()
    return {
        "title": title, "meta_description": meta_desc,
        "headings": [], "paragraphs": [], "links": [],
        "og": {}, "twitter": {}, "structured_data": {"json_ld": []},
    }

# ---------- HTTP client with retries ----------

@dataclass
class FetchResult:
    url: str
    ok: bool
    status: int
    text: Optional[str] = None
    bytes_: Optional[bytes] = None
    encoding: Optional[str] = None
    error: Optional[str] = None
    content_type: Optional[str] = None

async def fetch(session: aiohttp.ClientSession, url: str, *, binary: bool = False, max_retries: int = 3) -> FetchResult:
    last_err = None
    for attempt in range(max_retries):
        try:
            async with session.get(url, headers=HEADERS, timeout=TIMEOUT, allow_redirects=True) as resp:
                status = resp.status
                ctype = resp.headers.get("Content-Type", "")
                ce = resp.headers.get("Content-Encoding")
                raw = await resp.read()
                data = decompress_by_header(raw, ce)
                if binary:
                    return FetchResult(url, 200 <= status < 400, status, bytes_=data, encoding=ce, content_type=ctype)
                # try text decode
                try:
                    txt = data.decode(resp.charset or "utf-8", errors="ignore")
                except Exception:
                    txt = data.decode("utf-8", errors="ignore")
                if status in RETRY_STATUS:
                    await asyncio.sleep(0.6 * (attempt + 1))
                    continue
                return FetchResult(url, 200 <= status < 400, status, text=txt, encoding=ce, content_type=ctype)
        except Exception as e:
            last_err = str(e)
            await asyncio.sleep(0.6 * (attempt + 1))
    return FetchResult(url, False, 0, error=last_err)

# ---------- Robots + Sitemaps ----------

SITEMAP_REGEX = re.compile(r"(?im)^\s*sitemap:\s*(\S+)\s*$")
JOB_WORDS = re.compile(r"\b(careers?|jobs?|open positions|vacanc(y|ies)|we are hiring|join our team)\b", re.I)

async def discover_sitemaps(session: aiohttp.ClientSession, root: str) -> List[str]:
    # robots.txt
    robots_url = urljoin(root, "/robots.txt")
    sitemaps = []
    rob = await fetch(session, robots_url)
    if rob.ok and rob.text:
        sitemaps += [m.group(1).strip() for m in SITEMAP_REGEX.finditer(rob.text)]
    # fallbacks
    defaults = ["/sitemap.xml", "/sitemap_index.xml", "/sitemap-index.xml"]
    for d in defaults:
        sitemaps.append(urljoin(root, d))
    # dedupe, keep same org only
    seen, out = set(), []
    for u in sitemaps:
        if u in seen: continue
        seen.add(u)
        if same_org(root, u):
            out.append(u)
    return out

def parse_xml_bytes(data: bytes) -> Optional[ET.Element]:
    try:
        return ET.fromstring(data)
    except Exception:
        # sometimes includes stray bytes; try to decode as utf-8
        try:
            return ET.fromstring(data.decode("utf-8", errors="ignore").encode("utf-8"))
        except Exception:
            return None

async def fetch_and_parse_sitemap(session: aiohttp.ClientSession, url: str) -> List[Tuple[str, Optional[str]]]:
    res = await fetch(session, url, binary=True)
    if not res.ok or not res.bytes_:
        return []
    raw = gunzip_if_needed(res.bytes_, url)
    root = parse_xml_bytes(raw)
    if root is None:
        return []
    ns = ""
    if root.tag.startswith("{"):
        ns = root.tag.split("}")[0] + "}"
    urls: List[Tuple[str, Optional[str]]] = []
    # sitemap index
    for sm in root.findall(f".//{ns}sitemap"):
        loc = sm.findtext(f"{ns}loc")
        if loc:
            # fetch nested
            urls += await fetch_and_parse_sitemap(session, loc.strip())
    # urlset
    for u in root.findall(f".//{ns}url"):
        loc = u.findtext(f"{ns}loc")
        lastmod = u.findtext(f"{ns}lastmod")
        if loc:
            urls.append((loc.strip(), (lastmod or "").strip() or None))
    return urls

# ---------- Relevance ranking ----------

def score_url(u: str) -> int:
    p = urlparse(u).path.lower()
    score = 0
    for bucket, hints in BUCKET_HINTS.items():
        for h in hints:
            if h in p:
                # reward strongly for key pages
                score += 10 if bucket in {"careers", "blog", "case_studies", "customers", "about", "team"} else 5
    if p in {"", "/"}:
        score += 4  # homepage
    # deprioritize media/assets
    if re.search(r"\.(png|jpe?g|gif|svg|webp|pdf|zip|mp4|mp3|ico)$", p):
        score -= 100
    return score

def select_top_targets(root: str, url_lastmods: List[Tuple[str, Optional[str]]], per_bucket: int = MAX_PAGES_PER_BUCKET) -> Dict[str, List[str]]:
    buckets: Dict[str, List[Tuple[str,int]]] = {k: [] for k in BUCKET_PRIORITY}
    for u, _ in url_lastmods:
        if not same_org(root, u):
            continue
        bucket = guess_bucket_from_url(u)
        s = score_url(u)
        buckets.setdefault(bucket, []).append((u, s))
    final: Dict[str, List[str]] = {}
    for b in BUCKET_PRIORITY:
        urls = sorted(buckets.get(b, []), key=lambda x: x[1], reverse=True)
        final[b] = [u for u,_ in urls[:per_bucket]]
    return final

# ---------- Content signals ----------

def extract_hiring_signals(page_text: str) -> bool:
    if not page_text:
        return False
    return bool(JOB_WORDS.search(page_text))

def extract_recent_events(root: str, parsed: Dict[str, Any], url: str, bucket: str) -> Optional[Dict[str, Any]]:
    title = parsed.get("title") or ""
    if bucket in {"blog"} and title:
        return {"type": "blog", "title": title, "date": "", "source": "site", "url": url}
    if "case_studies" in bucket and title:
        return {"type": "case_study", "title": title, "date": "", "source": "site", "url": url}
    if bucket in {"updates", "news"} and title:
        return {"type": "news", "title": title, "date": "", "source": "site", "url": url}
    if bucket == "homepage" and title:
        return {"type": "homepage", "title": title, "date": "", "source": "site", "url": root}
    return None

def light_tech_hints(html: str) -> List[str]:
    hints = []
    if "wp-content" in html or "wp-json" in html:
        hints.append("WordPress")
    if "cdn.shopify.com" in html:
        hints.append("Shopify")
    if "gtag(" in html or "googletagmanager.com" in html:
        hints.append("Google Analytics/Tag Manager")
    if "hubspot.net" in html or "hs-analytics" in html:
        hints.append("HubSpot")
    if "ghost-sdk" in html:
        hints.append("Ghost")
    if "next-data" in html and "__NEXT_DATA__" in html:
        hints.append("Next.js")
    return list(dict.fromkeys(hints))  # dedupe, preserve order

# ---------- Main scrape ----------

async def scrape_company(root: str) -> Dict[str, Any]:
    # sanitize root
    if not root.startswith("http"):
        root = "https://" + root.strip("/")
    parsed_root = urlparse(root)
    base = f"{parsed_root.scheme}://{parsed_root.netloc}/"

    sem = asyncio.Semaphore(CONCURRENCY)
    async with aiohttp.ClientSession(headers=HEADERS) as session:

        # discover sitemaps
        sitemaps = await discover_sitemaps(session, base)
        # fetch sitemap URLs in parallel
        url_lastmods: List[Tuple[str, Optional[str]]] = []
        async def _collect(sm_url: str):
            async with sem:
                url_lastmods.extend(await fetch_and_parse_sitemap(session, sm_url))

        await asyncio.gather(*[_collect(u) for u in sitemaps])

        # if no URLs found, fall back to just homepage
        if not url_lastmods:
            url_lastmods = [(base, None)]
        targets = select_top_targets(base, url_lastmods)

        # Always include homepage
        if base not in targets.get("homepage", []):
            targets.setdefault("homepage", []).insert(0, base)

        # Flatten selected URLs
        target_list: List[Tuple[str,str]] = []
        for b in BUCKET_PRIORITY:
            for u in targets.get(b, []):
                target_list.append((b, u))

        # fetch all targets
        raw_pages: Dict[str, Dict[str, Any]] = {}
        recent_events: List[Dict[str, Any]] = []
        hiring_sources: List[str] = []
        open_roles_count = 0
        async def _fetch_and_parse(bucket: str, url: str):
            nonlocal open_roles_count
            async with sem:
                res = await fetch(session, url)
            if not res.ok:
                raw_pages[bucket] = {
                    "success": False, "url": url, "page_type": bucket,
                    "status": res.status, "error": res.error or f"HTTP {res.status}"
                }
                return
            html = res.text or ""
            parsed = parse_html(url, html)
            tech = light_tech_hints(html)

            page_obj = {
                "success": True,
                "url": url,
                "page_type": bucket,
                "title": parsed.get("title",""),
                "meta_description": parsed.get("meta_description",""),
                "headings": parsed.get("headings",[]),
                "paragraphs": parsed.get("paragraphs",[]),
                "links": parsed.get("links",[]),
                "structured_data": parsed.get("structured_data",{}),
                "og": parsed.get("og", {}),
                "twitter": parsed.get("twitter", {}),
                "tech_hints": tech,
                "dates": [],
            }
            raw_pages[bucket] = page_obj

            evt = extract_recent_events(base, parsed, url, bucket)
            if evt: recent_events.append(evt)

            if bucket == "careers":
                if extract_hiring_signals(html):
                    open_roles_count = max(open_roles_count, 1)
                    hiring_sources.append(url)

        await asyncio.gather(*[_fetch_and_parse(b, u) for b,u in target_list])

    # If careers page wasn’t present in sitemap, try a smart guess
    if "careers" not in raw_pages:
        guess = urljoin(base, "/careers")
        async with aiohttp.ClientSession(headers=HEADERS) as session:
            res = await fetch(session, guess)
            if res.ok and res.text:
                html = res.text
                if extract_hiring_signals(html):
                    open_roles_count = max(open_roles_count, 1)
                    hiring_sources.append(guess)
                parsed = parse_html(guess, html)
                raw_pages["careers"] = {
                    "success": True, "url": guess, "page_type": "careers",
                    "title": parsed.get("title",""), "meta_description": parsed.get("meta_description",""),
                    "headings": parsed.get("headings",[]), "paragraphs": parsed.get("paragraphs",[]),
                    "links": parsed.get("links",[]), "structured_data": parsed.get("structured_data",{}),
                    "og": parsed.get("og", {}), "twitter": parsed.get("twitter", {}), "dates": []
                }

    # research confidence heuristic
    covered = sum(1 for k,v in raw_pages.items() if v.get("success"))
    research_confidence = min(100, 20 + covered * 15)

    return {
        "research_confidence": research_confidence,
        "recent_events": recent_events,
        "hiring_signals": {
            "open_roles_count": open_roles_count,
            "sources": hiring_sources
        },
        "raw_pages": raw_pages
    }

# ---------- Convenience wrapper to match your pipeline shape ----------

async def scrape_company_pipeline(url: str) -> Dict[str, Any]:
    data = await scrape_company(url)
    # flatten into your agent’s expected text (optional)
    return data

# ---------- CLI ----------

if __name__ == "__main__":
    import asyncio
    if len(sys.argv) < 2:
        sys.exit(1)
    url = sys.argv[1]
    out = asyncio.run(scrape_company(url))
    print(json.dumps(out, indent=2))
