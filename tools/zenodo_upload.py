#!/usr/bin/env python3
"""Upload a monthly ePub volume to Zenodo and obtain a DOI.

Usage:
  1. Create a Zenodo account: https://zenodo.org/signup/
  2. Create a personal access token (scopes: deposit:write, deposit:actions):
     https://zenodo.org/account/settings/applications/tokens/new/
  3. Run:
       ZENODO_TOKEN=<your token> python3 tools/zenodo_upload.py \
           repos/nippon-shimbun-monthly-vol-1.epub
     Add --sandbox to test against https://sandbox.zenodo.org first
     (sandbox needs its own token; DOIs there are not real).
  4. The script creates a draft deposition, uploads the file, sets metadata,
     and publishes it. It prints the DOI. Add the DOI to the volume page
     (repos/<id>.html) and to the citation blocks afterwards.

The token is read from the environment only; never commit it.
"""
import argparse, json, os, sys, urllib.request

def call(base, token, method, path, data=None, raw=False, content_type="application/json"):
    req = urllib.request.Request(base + path, method=method,
        data=data if raw else (json.dumps(data).encode() if data is not None else None),
        headers={"Authorization": "Bearer " + token, "Content-Type": content_type})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.load(r)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("epub")
    ap.add_argument("--sandbox", action="store_true")
    ap.add_argument("--title", default="日本新聞 月次まとめ 第1巻（2026-11-28 – 2026-12-14）")
    ap.add_argument("--description", default="Monthly compilation of Nippon Shimbun articles, Vol. 1 (2026-11-28 to 2026-12-14), as ePub 3.")
    args = ap.parse_args()
    token = os.environ.get("ZENODO_TOKEN")
    if not token:
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "private", "zenodo-token.txt")
        if os.path.exists(p):
            token = open(p).read().strip() or None
    if not token:
        sys.exit("Set ZENODO_TOKEN (see docstring).")
    base = "https://sandbox.zenodo.org" if args.sandbox else "https://zenodo.org"
    dep = call(base, token, "POST", "/api/deposit/depositions", {})
    dep_id = dep["id"]
    bucket = dep["links"]["bucket"]
    with open(args.epub, "rb") as f:
        call("", token, "PUT", bucket + "/" + os.path.basename(args.epub),
             data=f.read(), raw=True, content_type="application/octet-stream")
    metadata = {"metadata": {
        "title": args.title,
        "upload_type": "publication",
        "publication_type": "book",
        "description": args.description,
        "creators": [{"name": "Nippon Shimbun"}],
        "language": "jpn",
        "access_right": "open",
    }}
    call(base, token, "PUT", f"/api/deposit/depositions/{dep_id}", metadata)
    pub = call(base, token, "POST", f"/api/deposit/depositions/{dep_id}/actions/publish")
    print("DOI:", pub.get("doi"))
    print("Record:", pub.get("links", {}).get("html"))

if __name__ == "__main__":
    main()
