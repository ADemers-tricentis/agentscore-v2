# Interest funnel

SQLite database and CLI for external interest: companies, contacts, stages, cohorts. The old checkout is `agentscore-interest-funnel/` in the AgentScore repo.

`bin/funnel` is the only way to read or write the database. Skills call it with a path relative to the repo root: `apps/interest-funnel/bin/funnel`.

The CLI rewrites `snapshot.generated.md` after every change. Humans do not edit that file. Weekly update, roadmap, and share-to-pm-workspace read it from here.

Keep `data/funnel.db` in this app while this remote stays private to you. The database is the source of truth, and its history is customer data. Backups go in `private/`. If a teammate gets access, or the remote becomes visible to the org, move the database to `private/` and keep the snapshot as the tracked view.
