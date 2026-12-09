# Apps

Tools with their own package manager. Each app keeps its own lockfile. The repo root stays markdown plus these directories.

- `interest-funnel/` is the SQLite database and CLI for companies, contacts, stages, and cohorts.
- `docs-site/` is the customer docs site and the updates page.
- `langsmith-traces/` sends synthetic agent traces with known pass or fail labels to LangSmith and Braintrust, for comparing their evaluators and review flows.

Skills live in `.claude/skills/`. There is no third tools directory.
