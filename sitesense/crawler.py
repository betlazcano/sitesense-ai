from collections import deque
from urllib.parse import urljoin,urlparse,urldefrag
import ipaddress,socket,requests
from bs4 import BeautifulSoup

HEADERS={"User-Agent":"SiteSenseAI/1.0 (website quality audit)"}
def validate(url):
    p=urlparse(url)
    if p.scheme not in {"http","https"} or not p.hostname: raise ValueError("Enter a valid public http:// or https:// URL.")
    if p.hostname=="localhost" or p.hostname.endswith(".local"): raise ValueError("Local addresses are not supported.")
    try:
        for item in socket.getaddrinfo(p.hostname,None):
            ip=ipaddress.ip_address(item[4][0])
            if ip.is_private or ip.is_loopback or ip.is_link_local or ip.is_reserved: raise ValueError("Private network addresses are not supported.")
    except socket.gaierror as e: raise ValueError("Could not resolve website hostname.") from e
def clean(u): return urldefrag(u)[0].rstrip("/")
def fetch(url):
    validate(url)
    res=requests.get(url,headers=HEADERS,timeout=15,allow_redirects=True)
    res.raise_for_status()
    if "text/html" not in res.headers.get("content-type",""): raise ValueError("URL did not return HTML.")
    if len(res.content)>4_000_000: raise ValueError("Page exceeds 4 MB audit limit.")
    return res,BeautifulSoup(res.text,"html.parser")
def crawl_site(url,max_pages=6):
    url=clean(url if "://" in url else "https://"+url); validate(url)
    host=urlparse(url).netloc.lower(); q=deque([url]); seen=set(); pages=[]
    while q and len(pages)<max_pages:
        cur=clean(q.popleft())
        if cur in seen: continue
        seen.add(cur)
        try: res,s=fetch(cur)
        except Exception:
            if not pages: raise
            continue
        final=clean(res.url)
        imgs=s.find_all("img")
        controls=s.find_all(["input","select","textarea"])
        unlabeled=sum(1 for x in controls if x.get("type") not in {"hidden","submit","button"} and not x.get("aria-label") and not x.find_parent("label") and not (x.get("id") and s.find("label",attrs={"for":x.get("id")})))
        links=s.find_all("a",href=True)
        pages.append({"url":final,"status":res.status_code,"title":s.title.get_text(" ",strip=True) if s.title else "",
        "meta_description":(s.find("meta",attrs={"name":"description"}) or {}).get("content","").strip(),
        "h1_count":len(s.find_all("h1")),"images_total":len(imgs),"images_missing_alt":sum(not x.has_attr("alt") for x in imgs),
        "empty_links":sum(not x.get_text(" ",strip=True) and not x.find("img",alt=True) for x in links),
        "unlabeled_inputs":unlabeled,"viewport":bool(s.find("meta",attrs={"name":"viewport"})),
        "canonical":bool(s.find("link",rel="canonical")),"word_count":len(s.get_text(" ",strip=True).split())})
        for a in links:
            dest=clean(urljoin(final,a["href"])); p=urlparse(dest)
            if p.scheme in {"http","https"} and p.netloc.lower()==host and dest not in seen and not any(p.path.lower().endswith(x) for x in [".pdf",".jpg",".png",".zip",".docx",".xlsx"]): q.append(dest)
    if not pages: raise ValueError("No HTML pages could be analyzed.")
    return pages
