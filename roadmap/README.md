# Roadmap

Immutable Now / Next / Later snapshots. The newest file is current.

- `YYYY-MM-DD-slug.md` is the roadmap. The date is the day you cut the snapshot.
- `YYYY-MM-DD-slug.jira.md` is the Jira alignment for that snapshot. Same date, same slug.

Write a new file. Do not edit an earlier snapshot. A second snapshot on the same day gets `-2`.

Alignment tables stay in the `.jira.md` file. A Jira draft for a single feature stays in that feature folder as `jira.md`.

`agentscore-roadmap-sync` writes both files here. It reads `strategy/graduation.md`, `discovery/customer-feedback-log.md`, and `apps/interest-funnel/snapshot.generated.md` when those exist.
