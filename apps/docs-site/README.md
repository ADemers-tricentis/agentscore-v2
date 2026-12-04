# Docs site

Customer documentation and the public updates page. One app, two routes. The old checkouts are `product-documentation/docs-src` and `product-documentation/updates-src`.

Customer-facing markdown lives in `content/`. The updates page renders `status/shipped.md`. That changelog stays the source. The site copies it at build time.

`dist/` is gitignored. Commit the source. The workflow that notifies `demers-demos` lives in `.github/workflows/` once this app moves, with its path pointed here.
