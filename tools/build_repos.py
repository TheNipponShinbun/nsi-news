#!/usr/bin/env python3
"""Build monthly ePub volumes and repository pages from garake cache.json.

Volumes are declared in tools/volumes.json (vol, book_id, repo_id,
period_start, period_end, published, doi). To add a volume, append an
entry there (doi: null until Zenodo registration) and run this script;
after Zenodo registration, fill in the doi and run again to refresh the
pages and citation blocks.

A volume that already has a DOI is never rebuilt: its ePub bytes are the
ones deposited on Zenodo, so the existing file (and its size) is reused.
Use --force-epub only for a volume without a DOI.

Usage:
  python3 tools/build_repos.py [--out-dir DIR] [--force-epub]
  --out-dir writes pages/epubs elsewhere (for testing); default repos/.
"""
import argparse, base64, html, json, os, zipfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.expanduser("~/workspace/nippon-garake/cache.json")
MANIFEST = os.path.join(ROOT, "tools", "volumes.json")
BASE = "https://nsi-news.htvgr.com/repos"

CSS = """
body{font-family:Helvetica,Arial,'Hiragino Kaku Gothic ProN',sans-serif;color:#222;background:#fff;margin:0;font-size:14px;line-height:1.55}
a{color:#1a5fb4;text-decoration:none}a:hover{text-decoration:underline}
.top{background:#b31b1b;color:#fff;padding:8px 16px;display:flex;justify-content:space-between;align-items:baseline}
.top .name{font-size:20px;font-weight:bold;letter-spacing:.02em}
.top .name span{font-weight:normal;font-size:13px;opacity:.9}
.top nav a{color:#fff;margin-left:14px;font-size:13px}
.wrap{max-width:920px;margin:0 auto;padding:18px 16px 40px}
.crumb{font-size:12.5px;color:#666;margin-bottom:14px}
h1{font-size:22px;margin:6px 0 4px;line-height:1.35}
h2{font-size:16px;border-bottom:1px solid #ccc;padding-bottom:4px;margin:26px 0 10px}
h3{font-size:13.5px;margin:16px 0 6px;color:#444}
.id{font-family:ui-monospace,Menlo,Consolas,monospace;font-size:13px;color:#666}
.meta{font-size:13px;color:#555}
dl{display:grid;grid-template-columns:110px 1fr;gap:4px 14px;font-size:13.5px;margin:14px 0}
dt{font-weight:bold;color:#444}dd{margin:0}
table{border-collapse:collapse;font-size:13.5px}td{padding:3px 14px 3px 0;vertical-align:top}
pre{background:#f6f6f6;border:1px solid #ddd;padding:10px 12px;font-size:12.5px;white-space:pre-wrap;overflow-x:auto}
ol{font-size:13.5px;padding-left:22px}ol li{margin:3px 0}
.list{list-style:none;padding:0}
.list li{border-bottom:1px solid #e3e3e3;padding:12px 0}
.list .title{font-size:16px;font-weight:bold}
.dl{display:inline-block;background:#b31b1b;color:#fff;padding:7px 16px;border-radius:3px;font-weight:bold;font-size:13.5px}
.dl:hover{text-decoration:none;background:#8f1515}
footer{border-top:1px solid #ccc;margin-top:36px;padding-top:10px;font-size:12px;color:#777}
.kicker{display:none}
"""

def esc(s):
    return html.escape(s or "", quote=True)

def page(title, body):
    return f'''<!doctype html>
<html lang="ja"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)} — NSI Repository</title>
<link rel="icon" type="image/svg+xml" href="/logo.svg">
<style>{CSS}</style></head><body>
<div class="top"><div class="name">NSI Repository <span>Nippon Shimbun International</span></div>
<nav><a href="/repos/">一覧</a><a href="/">English</a><a href="/nl.html">Nederlands</a><a href="https://nippon-np.haruharutv.jp/">日本新聞</a></nav></div>
<div class="wrap">
{body}
<footer>NSI Repository — DOI Powered by Zenodo</footer>
</div>
<script src="https://accaii.com/nipponshimbun/analyze.js" async="async"></script>
</body></html>
'''

def xhtml(title, body):
    return f'''<?xml version="1.0" encoding="utf-8"?>
<html xmlns="http://www.w3.org/1999/xhtml" lang="ja"><head><title>{esc(title)}</title>
<style>body{{font-family:serif;line-height:1.8}}h1{{font-size:1.4em;line-height:1.5}}.date{{color:#444;font-size:.9em}}</style></head>
<body>{body}</body></html>'''

def build_epub(v, arts, out_dir):
    vol, book_id = v["vol"], v["book_id"]
    period = f'{v["period_start"]} – {v["period_end"]}'
    title_ja = f"日本新聞 月次まとめ 第{vol}巻"
    chapters = []
    for i, (slug, a) in enumerate(arts, 1):
        paras = ""
        for kind, text in (a.get("body") or [("p", a.get("desc", ""))]):
            paras += f"<h2>{esc(text)}</h2>" if kind == "h" else f"<p>{esc(text)}</p>"
        body = f'<h1>{esc(a["title"])}</h1><p class="date">{esc(a["date"])} / 日本新聞</p>{paras}<p><a href="{esc(a.get("link",""))}">原文</a></p>'
        chapters.append((f"chap{i:03d}.xhtml", a["title"], xhtml(a["title"], body)))
    toc_items = "".join(f'<li><a href="{fn}">{esc(t)}</a></li>' for fn, t, _ in chapters)
    title_page = xhtml(title_ja, f"<h1>{title_ja}</h1><p>{period}</p><p>日本新聞（Nippon Shimbun）全{len(arts)}記事の月次まとめ。</p><p>発行：日本新聞 / Haruharu Television Group</p>")
    nav = xhtml("目次", f'<h1>目次</h1><ol>{toc_items}</ol>')
    manifest_items = "".join(f'<item id="c{i}" href="{fn}" media-type="application/xhtml+xml"/>' for i, (fn, _, _) in enumerate(chapters, 1))
    spine_items = "".join(f'<itemref idref="c{i}"/>' for i in range(1, len(chapters) + 1))
    modified = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    opf = f'''<?xml version="1.0" encoding="utf-8"?>
<package xmlns="http://www.idpf.org/2007/opf" version="3.0" unique-identifier="bookid">
<metadata xmlns:dc="http://purl.org/dc/elements/1.1/">
<dc:identifier id="bookid">urn:nippon-shimbun:{book_id}</dc:identifier>
<dc:title>{title_ja}（{period}）</dc:title><dc:language>ja</dc:language>
<dc:creator>日本新聞</dc:creator><dc:publisher>Haruharu Television Group</dc:publisher>
<dc:date>{v["published"]}</dc:date><meta property="dcterms:modified">{modified}</meta>
</metadata>
<manifest><item id="nav" href="nav.xhtml" media-type="application/xhtml+xml" properties="nav"/>
<item id="title" href="title.xhtml" media-type="application/xhtml+xml"/>{manifest_items}</manifest>
<spine><itemref idref="title"/><itemref idref="nav"/>{spine_items}</spine></package>'''
    container = '''<?xml version="1.0" encoding="utf-8"?>
<container version="1.0" xmlns="urn:oasis:names:tc:opendocument:xmlns:container">
<rootfiles><rootfile full-path="OEBPS/content.opf" media-type="application/oebps-package+xml"/></rootfiles></container>'''
    epub_path = os.path.join(out_dir, book_id + ".epub")
    with zipfile.ZipFile(epub_path, "w") as z:
        z.writestr(zipfile.ZipInfo("mimetype"), "application/epub+zip", compress_type=zipfile.ZIP_STORED)
        z.writestr("META-INF/container.xml", container, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/content.opf", opf, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/title.xhtml", title_page, compress_type=zipfile.ZIP_DEFLATED)
        z.writestr("OEBPS/nav.xhtml", nav, compress_type=zipfile.ZIP_DEFLATED)
        for fn, _, content in chapters:
            z.writestr("OEBPS/" + fn, content, compress_type=zipfile.ZIP_DEFLATED)
    # base64 copy so the binary can travel through UTF-8-only push and be decoded by Netlify build
    with open(epub_path, "rb") as f, open(epub_path + ".b64", "wb") as g:
        g.write(base64.encodebytes(f.read()))
    return os.path.getsize(epub_path)

def citations(v, period):
    vol, book_id, doi = v["vol"], v["book_id"], v.get("doi")
    year = v["published"][:4]
    title_ja = f"日本新聞 月次まとめ 第{vol}巻"
    url = f"{BASE}/{book_id}.html"
    doi_url = f"https://doi.org/{doi}" if doi else url
    bibtex = f"""@book{{nipponshimbun{year}monthly{vol},
  title     = {{{title_ja}（{period}）}},
  author    = {{{{日本新聞}}}},
  publisher = {{Haruharu Television Group}},
  year      = {{{year}}},
  url       = {{{url}}},""" + (f"""
  doi       = {{{doi}}}
}}""" if doi else """
  note      = {DOI to be issued upon Zenodo registration}
}""")
    ris = f"""TY  - BOOK
TI  - {title_ja}（{period}）
AU  - 日本新聞
PB  - Haruharu Television Group
PY  - {year}
""" + (f"DO  - {doi}\n" if doi else "") + f"""UR  - {doi_url}
ER  -"""
    return [
        ("BibTeX", bibtex),
        ("RIS", ris),
        ("APA", f"日本新聞. ({year}). {title_ja}（{period}）[ePub]. Haruharu Television Group. {doi_url}"),
        ("MLA", f"日本新聞. {title_ja}（{period}）. Haruharu Television Group, {year}, {url}."),
        ("Chicago", f"日本新聞. {title_ja}（{period}）. Haruharu Television Group, {year}. {url}."),
        ("日本語の標準形式", f"日本新聞『{title_ja}（{period}）』Haruharu Television Group、{year}年。{doi_url}"),
    ]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default=os.path.join(ROOT, "repos"))
    ap.add_argument("--force-epub", action="store_true",
                    help="rebuild ePubs even if they exist (never for DOI volumes)")
    args = ap.parse_args()
    out_dir = os.path.abspath(args.out_dir)
    os.makedirs(out_dir, exist_ok=True)
    cache = json.load(open(CACHE, encoding="utf-8"))
    volumes = json.load(open(MANIFEST, encoding="utf-8"))["volumes"]

    rows = []
    for v in volumes:
        vol, book_id, doi = v["vol"], v["book_id"], v.get("doi")
        period = f'{v["period_start"]} – {v["period_end"]}'
        title_ja = f"日本新聞 月次まとめ 第{vol}巻"
        title_en = f"Nippon Shimbun Monthly Compilation, Vol. {vol}"
        arts = [(k, a) for k, a in cache.items()
                if v["period_start"] <= a.get("date", "") <= v["period_end"]]
        arts.sort(key=lambda x: (x[1]["date"], x[0]))
        epub_path = os.path.join(out_dir, book_id + ".epub")
        src_epub = os.path.join(ROOT, "repos", book_id + ".epub")
        if doi and os.path.exists(src_epub):
            size = os.path.getsize(src_epub)  # deposited bytes; do not rebuild
            print(f'vol {vol}: {len(arts)} articles, epub kept as deposited ({size} bytes, DOI {doi})')
        elif os.path.exists(epub_path) and not args.force_epub and out_dir == os.path.join(ROOT, "repos"):
            size = os.path.getsize(epub_path)
            print(f"vol {vol}: {len(arts)} articles, epub exists ({size} bytes), kept")
        else:
            size = build_epub(v, arts, out_dir)
            print(f"vol {vol}: {len(arts)} articles, epub built ({size} bytes)")

        doi_cell = (f'<a href="https://doi.org/{doi}">{doi}</a>' if doi
                    else "Zenodo登録後に発行")
        cite_blocks = "".join(f"<h3>{label}</h3><pre>{esc(text)}</pre>"
                               for label, text in citations(v, period))
        toc_html = "".join(
            f'<li>{esc(a["date"])} — <a href="{esc(a.get("link",""))}">{esc(a["title"])}</a></li>'
            for _, a in arts)
        detail = f'''
<div class="crumb"><a href="/repos/">NSI Repository</a> &gt; <a href="/repos/monthly.html">月次まとめ</a> &gt; 第{vol}巻</div>
<p class="id">{esc(v["repo_id"])}</p>
<h1>{esc(title_ja)}</h1>
<p class="meta">{esc(title_en)} &middot; {period} &middot; 全{len(arts)}記事</p>
<table>
<tr><td><b>書名</b></td><td>{esc(title_ja)}（{period}）</td></tr>
<tr><td><b>著者</b></td><td>日本新聞 (Nippon Shimbun)</td></tr>
<tr><td><b>発行</b></td><td>Haruharu Television Group</td></tr>
<tr><td><b>発行日</b></td><td>{v["published"]}</td></tr>
<tr><td><b>形式</b></td><td>ePub 3 ({size:,} bytes)</td></tr>
<tr><td><b>DOI</b></td><td>{doi_cell}</td></tr>
<tr><td><b>識別子</b></td><td>urn:nippon-shimbun:{book_id}</td></tr>
</table>
<p><a class="dl" href="/repos/{book_id}.epub">Download ePub</a></p>
<h2>目次</h2><ol>{toc_html}</ol>
<h2>引用方法</h2>{cite_blocks}
'''
        with open(os.path.join(out_dir, book_id + ".html"), "w", encoding="utf-8") as f:
            f.write(page(title_ja, detail))
        doi_meta = (f'DOI: <a href="https://doi.org/{doi}">{doi}</a>' if doi
                    else "DOI: Zenodo登録後に発行")
        rows.append(
            f'<li><span class="id">{esc(v["repo_id"])}</span> '
            f'[<a href="/repos/{book_id}.html">abs</a>] [<a href="/repos/{book_id}.epub">epub</a>]<br>'
            f'<span class="title"><a href="/repos/{book_id}.html">{esc(title_ja)}</a></span><br>'
            f'<span class="meta">日本新聞 (Nippon Shimbun) &middot; {period} &middot; 全{len(arts)}記事 '
            f'&middot; ePub 3 &middot; {doi_meta}</span></li>')

    monthly = f'''
<div class="crumb"><a href="/repos/">NSI Repository</a> &gt; 月次まとめ</div>
<h1>月次まとめ 一覧</h1>
<p>日本新聞の月次まとめを、引用可能なePubとして保存するリポジトリです。DOIはZenodoで発行されています。論文などで公的に引用可能な文献です。DOIを通じて恒久的に可用です。</p>
<ul class="list">{''.join(rows)}</ul>
'''
    with open(os.path.join(out_dir, "monthly.html"), "w", encoding="utf-8") as f:
        f.write(page("月次まとめ一覧", monthly))
    portal = f'''
<div class="crumb">NSI Repository</div>
<h1>NSI Repository</h1>
<p>日本新聞インターナショナル（NSI）の出版物を、引用可能な形で保存するリポジトリです。論文などで公的に引用可能な文献です。DOIを通じて恒久的に可用です。</p>
<h2>コレクション</h2>
<ul class="list"><li><span class="title"><a href="/repos/monthly.html">月次まとめ</a></span><br><span class="meta">日本新聞の月次まとめ ePub &middot; 全{len(rows)}巻</span></li></ul>
'''
    with open(os.path.join(out_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page("トップポータル", portal))
    print("pages written to", out_dir)

if __name__ == "__main__":
    main()
