# Nippon Shimbun International (NSI)

English edition of Nippon Shimbun. Static site, no build step.

- Domain: nsi-news.htvgr.com
- Hosting: Netlify (publish directory is repository root)
- Articles are selected translations from https://nippon-np.haruharutv.jp/
  with links to the Japanese originals.

## Repository (monthly ePub volumes)

- `/repos/` lists monthly compilations of Nippon Shimbun as citable ePub 3 volumes,
  each with a detail page (bibliographic data, contents, BibTeX/RIS/APA/MLA/Chicago/Japanese citations).
- Volumes are declared in `tools/volumes.json` (period, published date, DOI).
  Build: `python3 tools/build_repos.py` (reads `~/workspace/nippon-garake/cache.json`).
  The ePub binary travels as `repos/*.epub.b64` (UTF-8 push constraint) and is decoded
  by the Netlify build command in `netlify.toml`.
  A volume with a DOI is never rebuilt — its ePub bytes are the ones deposited
  on Zenodo; only its pages/citations are regenerated.
- DOI: register a new volume on Zenodo with `tools/zenodo_upload.py`
  (token in `private/zenodo-token.txt`, 0600, or `ZENODO_TOKEN`).
  After publishing, put the DOI in `tools/volumes.json` and rerun the build.
