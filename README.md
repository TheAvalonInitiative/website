# Avalon Initiative site

Static site for GitHub Pages.

## Rebuilding the pages
`build.py` generates every HTML page. Edit it, then run:

    python3 build.py https://your-site-url

Pass the final site address. For this site: https://www.avaloninitiative.org. That adds canonical tags, absolute

social-preview image links, breadcrumbs, `sitemap.xml` and `robots.txt`.
Run it from this folder with the `assets/` images in place.

Without the URL the pages still build, but those parts are skipped.
