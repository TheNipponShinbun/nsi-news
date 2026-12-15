#!/usr/bin/env python3
"""Build monthly ePub volumes and repository pages from garake cache.json."""
import base64, html, json, os, zipfile
from datetime import datetime, timezone

ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE=os.path.expanduser("~/workspace/nippon-garake/cache.json")
BOOK_ID="nippon-shimbun-monthly-vol-1"
TITLE_JA="日本新聞 月次まとめ 第1巻"
PERIOD="2026-11-28 – 2026-12-14"
TITLE_EN="Nippon Shimbun Monthly Compilation, Vol. 1"
EPUB_NAME=BOOK_ID+".epub"

cache=json.load(open(CACHE,encoding="utf-8"))
arts=[(k,v) for k,v in cache.items() if "2026-11-28"<=v.get("date","")<="2026-12-14"]
arts.sort(key=lambda x:(x[1]["date"],x[0]))
print("articles",len(arts))

def esc(s): return html.escape(s or "",quote=True)
def xhtml(title,body):
    return f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" lang="ja"><head><title>{esc(title)}</title>
<style>body{{font-family:serif;line-height:1.8}}h1{{font-size:1.4em;line-height:1.5}}.date{{color:#444;font-size:.9em}}</style></head>
<body>{body}</body></html>'''

chapters=[]
for i,(slug,a) in enumerate(arts,1):
    paras=""
    for kind,text in (a.get("body") or [("p",a.get("desc",""))]):
        paras+=f"<h2>{esc(text)}</h2>" if kind=="h" else f"<p>{esc(text)}</p>"
    body=f'<h1>{esc(a["title"])}</h1><p class="date">{esc(a["date"])} / 日本新聞</p>{paras}<p><a href="{esc(a.get("link",""))}">原文</a></p>'
    chapters.append((f"chap{i:03d}.xhtml",a["title"],xhtml(a["title"],body)))

toc_items="".join(f'<li><a href="{fn}">{esc(t)}</a></li>' for fn,t,_ in chapters)
title_page=xhtml(TITLE_JA,f"<h1>{TITLE_JA}</h1><p>{PERIOD}</p><p>日本新聞（Nippon Shimbun）全{len(arts)}記事の月次まとめ。</p><p>発行：日本新聞 / Haruharu Television Group</p>")
nav=xhtml("目次",f'<h1>目次</h1><ol>{toc_items}</ol>')
manifest_items="".join(f'<item id="c{i}" href="{fn}" media-type="application/xhtml+xml"/>' for i,(fn,_,_) in enumerate(chapters,1))
spine_items="".join(f'<itemref idref="c{i}"/>' for i in range(1,len(chapters)+1))
modified=datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
opf=f'''<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">urn:nippon-shimbun:{BOOK_ID}</dc:identifier>
<dc:title>{TITLE_JA}（{PERIOD}）</dc:title><dc:language>ja</dc:language>
<dc:creator>日本新聞</dc:creator><dc:publisher>Haruharu Television Group</dc:publisher>
<dc:date>2026-12-15</dc:date><meta property="dcterms:modified">{modified}</meta>
</metadata>
<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="title" href="title.xhtml" media-type="application/xhtml+xml"/>{manifest_items}</manifest>
<spine><itemref idref="title"/><itemref idref="nav"/>{spine_items}</spine></package>'''
container='''<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'''

epub_path=os.path.join(ROOT,"repos",EPUB_NAME)
with zipfile.ZipFile(epub_path,"w") as z:
    z.writestr(zipfile.ZipInfo("mimetype"),"application/epub+zip",compress_type=zipfile.ZIP_STORED)
    z.writestr("META-INF/container.xml",container,compress_type=zipfile.ZIP_DEFLATED)
    z.writestr("OEBPS/content.opf",opf,compress_type=zipfile.ZIP_DEFLATED)
    z.writestr("OEBPS/title.xhtml",title_page,compress_type=zipfile.ZIP_DEFLATED)
    z.writestr("OEBPS/nav.xhtml",nav,compress_type=zipfile.ZIP_DEFLATED)
    for fn,_,content in chapters:
        z.writestr("OEBPS/"+fn,content,compress_type=zipfile.ZIP_DEFLATED)
size=os.path.getsize(epub_path)
# base64 copy so the binary can travel through UTF-8-only push and be decoded by Netlify build
with open(epub_path,"rb") as f, open(epub_path+".b64","wb") as g:
    g.write(base64.encodebytes(f.read()))
print("epub",size,"bytes")

URL=f"https://nsi-news.htvgr.com/repos/{BOOK_ID}.html"
bibtex=f"""@book{{nipponshimbun2026monthly1,
  title     = {{{TITLE_JA}（{PERIOD}）}},
  author    = {{{{日本新聞}}}},
  publisher = {{Haruharu Television Group}},
  year      = {{2026}},
  url       = {{{URL}}},
  note      = {{DOI to be issued upon Zenodo registration}}
}}"""
ris=f"""TY  - BOOK
TI  - {TITLE_JA}（{PERIOD}）
AU  - 日本新聞
PB  - Haruharu Television Group
PY  - 2026
UR  - {URL}
ER  -"""
apa=f"日本新聞. (2026). {TITLE_JA}（{PERIOD}）[ePub]. Haruharu Television Group. {URL}"
mla=f"日本新聞. {TITLE_JA}（{PERIOD}）. Haruharu Television Group, 2026, {URL}."
chicago=f"日本新聞. {TITLE_JA}（{PERIOD}）. Haruharu Television Group, 2026. {URL}."
ja_cite=f"日本新聞『{TITLE_JA}（{PERIOD}）』Haruharu Television Group、2026年。{URL}"

def page(title,body):
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} — NSI Repository</title>
<link rel="icon" type="image/svg+xml" href="/logo.svg">
<link rel="stylesheet" href="/style.css"></head><body><div class="wrap">
<div class="topbar"><span id="today"></span><span>Repository</span><span id="issue"></span></div>
<header><p class="logo"><a href="/"><img src="/logo-wide.svg" alt="Nippon Shimbun International"></a></p>
<p class="subtitle">Repository</p><p class="ornament">&#9670;</p></header>
<nav><a href="/">Top</a><a href="/repos/">Repository</a><a href="/nl.html">Nederlands</a><a href="https://nippon-np.haruharutv.jp/">Japanese Edition</a></nav>
{body}
<footer><p>NIPPON SHIMBUN INTERNATIONAL (NSI) &middot; REPOSITORY</p></footer></div>
<script src="/side-data.js"></script><script src="/side.js"></script>
<script src="https://accaii.com/nipponshimbun/analyze.js" async="async"></script>
</body></html>'''

cite_blocks=""
for label,text in [("BibTeX",bibtex),("RIS",ris),("APA",apa),("MLA",mla),("Chicago",chicago),("Japanese standard",ja_cite)]:
    cite_blocks+=f'<h3>{label}</h3><pre style="white-space:pre-wrap;border:1px solid #000;padding:8px 10px;font-size:12.5px">{esc(text)}</pre>'

toc_html="".join(f'<li>{esc(a["date"])} — <a href="{esc(a.get("link",""))}">{esc(a["title"])}</a></li>' for _,a in arts)
detail=f'''
<article>
<p class="kicker">Monthly Compilation &middot; Vol. 1</p>
<h1>{esc(TITLE_JA)}</h1>
<p class="meta">{esc(TITLE_EN)} &middot; {PERIOD} &middot; {len(arts)} articles</p>
<table>
<tr><td><b>Title</b></td><td>{esc(TITLE_JA)}（{PERIOD}）</td></tr>
<tr><td><b>Author</b></td><td>日本新聞 (Nippon Shimbun)</td></tr>
<tr><td><b>Publisher</b></td><td>Haruharu Television Group</td></tr>
<tr><td><b>Published</b></td><td>2026-12-15</td></tr>
<tr><td><b>Format</b></td><td>ePub 3 ({size:,} bytes)</td></tr>
<tr><td><b>DOI</b></td><td>To be issued upon Zenodo registration （Zenodo登録後に発行）</td></tr>
<tr><td><b>Identifier</b></td><td>urn:nippon-shimbun:{BOOK_ID}</td></tr>
</table>
<p><a href="/repos/{EPUB_NAME}"><b>Download ePub</b></a></p>
<h2>Contents</h2><ol>{toc_html}</ol>
<h2>How to cite</h2>{cite_blocks}
</article>'''
open(os.path.join(ROOT,"repos",BOOK_ID+".html"),"w",encoding="utf-8").write(page(TITLE_EN,detail))

index=f'''
<article>
<p class="kicker">NSI Repository</p>
<h1>Repository</h1>
<p>Monthly compilations of Nippon Shimbun, archived as citable ePub volumes. DOIs are issued through Zenodo upon registration.</p>
<hr>
<p class="kicker">Monthly Compilation</p>
<h2><a href="/repos/{BOOK_ID}.html">{esc(TITLE_JA)}</a></h2>
<p>{PERIOD} &middot; {len(arts)} articles &middot; ePub 3 &middot; DOI: to be issued upon Zenodo registration</p>
<p><a href="/repos/{BOOK_ID}.html">Abstract &amp; citation</a> &middot; <a href="/repos/{EPUB_NAME}">Download ePub</a></p>
</article>'''
open(os.path.join(ROOT,"repos","index.html"),"w",encoding="utf-8").write(page("Repository",index))
print("pages written")
