# Discovery

What people told us.

- `customer-feedback-log.md` is the discovery log for external sessions: one summary per session (who was there, what we learned, major asks) plus a recurring-asks rollup for customers. Newest session on top. Full debriefs stay in `sessions/`.
- `internal-feedback-log.md` is the same job for internal sessions, with its own recurring-asks rollup. The two rollups stay separate.
- `sessions/` is one debrief per call.
- `memos/` is a dated analysis that is not a call debrief (lost leads, intro requests, a usability review you still cite).

Companies, contacts, stages, and cohorts live in `apps/interest-funnel`. Read and write them through `bin/funnel`. The tracked view of that database is `apps/interest-funnel/snapshot.generated.md`. Leave that file to the CLI.

Transcripts, contact CSVs, and the retired external-interest markdown stay in `private/` or in the old repo.
