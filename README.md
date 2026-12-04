# AgentScore

Workshop for the AgentScore product. Strategy, customer discovery, the product model, feature work, evals, and the small tools that track or publish them live here.

The shipping product is the engineering repo `agent-score`. The copy teammates read is `ai-pm-team-workspace`. This repo is the working set. It holds customer-identifying notes and, once moved, the interest-funnel database. Share outward through the share-to-pm-workspace flow. Adding a teammate to this repo gives them the session notes and the database.

## Layout

```text
product/          whole-product model you edit in place (PRD, jobs, journeys)
strategy/         why AgentScore wins: landscape, graduation, business case, decks, intel
discovery/        what people told us: feedback logs, session debriefs, memos
roadmap/          dated Now / Next / Later snapshots, newest file is current
features/         one bet, as a brief, a prototype, research, or any mix
evals/            whether a score is right: methodology and benchmark notes
research/         investigations that are not a feature, a teardown, or an eval yet
status/           what happened: changelog, meeting notes, weekly deck
ops/              runbooks for running the beta
prototypes/       the long-lived Aura app only
apps/             interest funnel and the customer docs site
private/          gitignored inputs: transcripts, contact lists, database backups
.claude/skills/   writers; paths below are the contract
```

Each directory has its own README with the local rules.

## Names

Folders are ASCII kebab-case.

A series file is `YYYY-MM-DD-kebab-slug.md`, flat, dated by the event. A second file the same day gets `-2`. No month folders.

A living document has a stable name and no date. Newest section on top. The stable names skills should keep using:

| File | Role |
|---|---|
| `product/prd.md` | Product PRD, as short as it really is |
| `product/jobs.md` | Jobs to be done across the product |
| `strategy/landscape.md` | Competitive frame the intel skill reads |
| `strategy/graduation.md` | Labs exit criteria the roadmap skill cites |
| `discovery/customer-feedback-log.md` | Discovery log: what each session taught us, plus recurring asks |
| `discovery/internal-feedback-log.md` | Same job for internal users |
| `status/shipped.md` | Customer-facing changelog; the docs site renders it |

A feature with one markdown file is `features/<slug>.md`. A prototype, or a second file, makes it `features/<slug>/`. Call an abbreviated PRD `brief.md` inside that directory. A missing brief is fine.

A file a program rewrites, and you do not, ends in `.generated.md`. The interest funnel owns `apps/interest-funnel/snapshot.generated.md`.

Session notes are `discovery/sessions/YYYY-MM-DD-company.md` (`loves`, `eaton`). An internal call is `discovery/sessions/YYYY-MM-DD-internal-topic.md`.

A roadmap snapshot is `roadmap/YYYY-MM-DD-slug.md`. Its Jira check is `roadmap/YYYY-MM-DD-slug.jira.md`. Write a new snapshot. Leave the previous one unchanged. Alignment tables stay in the `.jira.md` file.

Weekly decks are `status/weekly-decks/YYYY-MM-DD.pptx`. The skill overwrites `status/weekly-decks/outline.md`. When the outline and the deck disagree, the deck wins.

When `features/` passes about 25 entries, group by the theme slugs already used in the roadmap.

## Skills

Retarget the old skills to these paths. Use paths relative to the repo root. The funnel CLI is `apps/interest-funnel/bin/funnel`.

| Skill | Writes |
|---|---|
| `feedback-session-notes` | `discovery/sessions/`, `discovery/customer-feedback-log.md`, the funnel CLI |
| `weekly-update` | `status/weekly-decks/`; reads the feedback log, the funnel snapshot, `status/meetings/`, `status/shipped.md`, the newest roadmap |
| `competitor-intel-sync` | `strategy/intel/YYYY-MM-DD.md`; reads `strategy/landscape.md` |
| `agentscore-roadmap-sync` | `roadmap/YYYY-MM-DD-slug.md` and `.jira.md`; reads `strategy/graduation.md` |
| `agent-score-updates` | `status/shipped.md`; builds `apps/docs-site` |
| `share-to-pm-workspace` | the feedback log, the funnel snapshot, `status/shipped.md` |

Move a file out of the old repo when a skill reads it or you will edit it again. Leave the rest there. That repo is the archive.
