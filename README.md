# kylesmith.au

Static personal site built with Python. Only `dist/` is served.

## Edit

- `content/about.md`: homepage biography. Social links are in `src/home.html`.
- `content/resume.yaml`: one public source for the web, PDF and Word résumé. Keep original documents and private information outside the repository.
- `content/projects.yaml`: curated descriptions take precedence. Each build also checks the public GitHub API for new repositories. If unavailable the curated list still builds. Remove old entries manually if projects move or become private.
- `content/blog/slug.md`: use lowercase letters, digits and hyphens. Start with `# Title`. The Writing link appears with the first post. Use root-relative internal links. Only commit trusted Markdown intended for publication.

## Build and verify

Use Python 3.12 in a virtual environment:

```sh
python -m pip install -r requirements.txt
python build.py && python check.py
python -m pip install playwright==1.55.0
python -m playwright install chromium
python browser_test.py
```

The build recreates `dist/`. GitHub Actions runs these checks on pushes and pull requests. Review a branch preview and the checks before merging to `main`. Cloudflare Pages settings: production `main`, root repository, output `dist`, build command `python -m pip install -r requirements.txt && python build.py && python check.py`. Preview branches: all. Do not put credentials in source or previews.
