# Nippon Shimbun International (NSI)

English edition of Nippon Shimbun. Static site, no build step.

- Domain: nsi-news.htvgr.com
- Hosting: Netlify (publish directory is repository root)
- Articles are selected translations from https://nippon-np.haruharutv.jp/
  with links to the Japanese originals.

## Repository (monthly ePub volumes)

- `/repos/` lists monthly compilations of Nippon Shimbun as citable ePub 3 volumes,
  each with a detail page (bibliographic data, contents, BibTeX/RIS/APA/MLA/Chicago/Japanese citations).
- Build: `python3 tools/build_repos.py` (reads `~/workspace/nippon-garake/cache.json`).
  The ePub binary travels as `repos/*.epub.b64` (UTF-8 push constraint) and is decoded
  by the Netlify build command in `netlify.toml`.
- DOI: register the volume on Zenodo with `tools/zenodo_upload.py`
  (needs a Zenodo account and a personal access token in `ZENODO_TOKEN`;
  see the script docstring). After publishing, add the DOI to the volume page.
