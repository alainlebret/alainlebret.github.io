# alainlebret.github.io

Source of https://alainlebret.github.io: plain HTML pages and one style
sheet (`css/style.css`), served by GitHub Pages from the `master` branch.

- `courses/`: the handouts and practical works linked from `teaching.html`.
- `figures/`: images of the pages, and two scripts that write parts of
  `projects.html` between HTML comments:
  - `project_examples.py` runs the pink26 and digitopo examples and writes
    their code beside their results;
  - `project_timings.py` turns the JSON files of `figures/timings/` (written
    by `benches/timings.py` of digitopo, one per machine) into the timing
    tables.
- `404.html`: the page GitHub Pages serves for a missing address. Its links
  are absolute (`/css/style.css`), because it is served at any path.
- `favicon.svg`, `favicon-32.png`, `apple-touch-icon.png`: the orange dot of
  the header.
- `.github/workflows/links.yml`: checks every link of the pages once a month
  (and on demand: `gh workflow run Links`).
- `robots.txt`, `sitemap.xml`: the pages for search engines; the home page also
  describes its author in JSON-LD (schema.org `Person`).
