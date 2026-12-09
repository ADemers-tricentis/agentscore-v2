---
name: feedback-session-notes
description: Turns a user-interview or internal-session transcript into an AgentScore discovery debrief. Use when the user shares a call transcript, notes, or recap from an external customer interview or an internal discovery session and wants it written up, logged, or summarized. Covers what agents they use, how they test them, what the workflow looks like, their biggest problems, and an analysis of how AgentScore could help. Skips small talk, scheduling, and admin.
---

# Feedback Session Notes

Turn a user-interview transcript into a discovery debrief for AgentScore. Borrow the decisions, action items, and parking lot structure from meeting notes, but not agenda, standup, or emoji templates. Discovery debriefs need the research questions, quotes, a status for each question, and an analysis of how AgentScore could help.

## Inputs

- A transcript (txt, vtt, or pasted text), the call date, the call type (external customer or internal team), and the company or team name.
- If only audio or video is provided, ask for a transcript. Do not guess content from file names.

## Before writing

1. **Map speakers.** Transcripts use labels like `SPEAKER_03`. Map each to a name and role using introductions and context. If you can't map one, write "unconfirmed". Never guess a name.
2. **Correct mishearings.** Fix obvious errors using this glossary, and list each correction under Transcript notes: AgentScore, Tosca, Tosca Cloud, Agentforce, Workday, Xray, qTest, Labs, EvalClaw, ATA, TAIS, Tricentis, Salesforce, Data Cloud, RAG, LangChain, LangGraph, OTel.
3. **Choose the mode.**
   - If the call is an interview about how the customer works, use the five questions and the full external structure below.
   - If it is a working session or internal meeting, skip the five questions and use only Summary, Decisions, Action items, and Parking lot.
4. **Read the context for the analysis.** Before writing "How AgentScore could help", read `strategy/2026-12-04-what-we-learned-first-attempt.md` and `strategy/how-to-win.md`, and check `roadmap/` and `product/`. Ground every capability claim in those files or in something we said on the call. Do not assume a feature exists.

## What to keep and what to skip

**Keep:** anything that answers the five questions, the team's tools and workflows, problems and workarounds, agents in use, reactions to AgentScore, buying signals and objections, and commitments from either side.

**Skip:** greetings, small talk, scheduling, recording and consent, license, tenant, and login issues (unless they block evaluation), pricing unless the customer raised it, and our own feature explanations unless the customer reacted to them.

## The five questions

Give each a status: `answered`, `partly answered`, `not asked`, or `not answered`.

1. How are you testing agents today?
2. What does your workflow look like?
3. What kinds of agents are you using?
4. What are your biggest problems?
5. How could AgentScore help?

Rules:

- Do not infer an answer. If a question was not asked or not answered, say so, and list what to ask on the next call.
- For question 5, record the customer's own ideas first. Record their reactions to our pitch in a separate list. Do not merge the two.
- Quote directly for problems and workflow. Attribute each quote to speaker and role. Keep quotes under 30 words.
- Mark claims about tools, team size, volumes, and timelines as "stated" so they can be verified later.
- Keep what the customer said apart from what we conclude. Everything in "How AgentScore could help" is analysis, and says so.

## The minimum for an external interview

Every external debrief must answer these five things in detail. A status line is not enough. If the call did not cover one, say so in the section and list the questions to ask next time.

1. **Agents.** Which agents, on what platform, for what purpose, in what stage. Also who built each one, who uses it, whether the customer can see or change its code, config, and traces, and whether they can run it on demand.
2. **How they test today.** Methods, tools, who does it, how often, how many cases, what they measure, where the test cases and the ground truth come from, how they decide pass or fail, and what they tried before.
3. **Workflow.** The steps from change to ship decision, in order, as the customer described them. For each step: who does it, with what tool, and what it costs in time or money. Mark where it is manual and where it breaks.
4. **Biggest problems.** Ranked. For each: what happens, what it costs, the workaround, and a quote.
5. **How AgentScore could help (analysis).** See below.

## Output

Write one file under `discovery/sessions/`:

- **External:** `YYYY-MM-DD-company.md` (ASCII slug, for example `loves` or `eaton`), dated by the call.
- **Internal:** `YYYY-MM-DD-internal-topic.md`.

Header fields: date, call type, company or team, participants with role and speaker label, source file name (not the full path), analyst.

External interview sections, in this order. Omit a section only if the call truly had nothing for it, except the five required ones above:

- Summary (3 sentences max)
- Five questions at a glance (table: question, status, one-line answer)
- Agents in use (table: agent, platform, purpose, stage such as prototype or production; then a short list of builder, users, access, and data)
- How they test today
- Workflow (numbered steps with owner, tool, and cost, and where it breaks)
- Biggest problems (ranked by how often and how strongly they came up, each with a quote)
- Customer ideas and reactions (customer ideas first, then reactions to our pitch)
- How AgentScore could help (analysis, see below)
- Objections and open questions
- Buying signals and next steps (owner, due, status)
- Parking lot
- Transcript notes (corrections, unconfirmed speakers, gaps)

Length: as long as the detail needs, usually two to four pages. Use short bullets and tables. No filler.

## How AgentScore could help (analysis)

This is the analyst's view, not the customer's. Label it as such. Cover:

1. **Fit in one line.** Strong, partial, or weak, now and later, with the reason.
2. **Need-by-need table.** Columns: need (in the customer's words), what AgentScore offers today, gap or risk, evidence (call, strategy doc, or roadmap item). One row per real need from the call.
3. **What we cannot do today.** Name each gap and say whether it is on the roadmap or only discussed.
4. **Why this account matters.** Which recurring asks it matches (see the customer rollup in `discovery/customer-feedback-log.md`), and anything that makes it a good or poor early partner.
5. **Risks.** Data limits, access to traces, who decides, whether the person on the call can connect an agent.
6. **Suggested next steps.** The smallest trial that would prove or disprove the fit, with a success measure.
7. **Ask next time.** Questions the call left open.

## After writing

- **External calls:** add a summary entry at the top of `discovery/customer-feedback-log.md`. **Internal calls:** add it to `discovery/internal-feedback-log.md`. Keep two separate recurring-asks rollups. External sessions roll up in `discovery/customer-feedback-log.md`, internal sessions in `discovery/internal-feedback-log.md`. Never mix them. If a theme appears in two or more sessions of the same kind, add it to that log's rollup.
- Do not copy the raw transcript into the repo. It belongs in `private/`, which is gitignored.
- Do not edit `apps/interest-funnel/snapshot.generated.md`. If the company is new, suggest a `bin/funnel` entry in your summary.
