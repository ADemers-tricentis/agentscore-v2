# Features

One bet, in whatever form it is in today. A brief, an HTML prototype, a research note, a Jira draft, or any mix. A missing brief is a valid state.

- One markdown file and nothing else: `features/<slug>.md`.
- A prototype, or more than one file: `features/<slug>/`.
- Inside a directory, the abbreviated PRD is `brief.md`. A standalone HTML mock keeps a plain name (`mock.html`, `prototype.html`). A Jira draft is `jira.md`.

One feature per directory. The slug matches the words the roadmap uses for that bet.

An HTML mock lives here. A screen that lives inside the running Aura app stays in `prototypes/back-office/`. The feature folder names the route.

Research about this feature lives here, including when the research is the only file so far. Competitive sweeps stay in `strategy/intel/`. Score-quality notes stay in `evals/`. An investigation with no feature yet waits in `research/` until you name the bet, then moves here.

Product-level jobs, the product PRD, and journeys stay in `product/`. A jobs note for this feature stays in the feature.

When this directory passes about 25 entries, group by the theme slugs already used in the roadmap.
