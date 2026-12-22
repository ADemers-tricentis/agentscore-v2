# Internal Session: Docs AI Agent (Copilot Studio) Testing & Maintenance

**Date:** 2026-12-22
**Call type:** Internal discovery session
**Team:** Documentation (`docs.tricentis.com`), with AgentScore
**Source file:** Pasted WEBVTT transcript
**Analyst:** Andrew Demers

**Participants** (the VTT uses names, not `SPEAKER_` labels):

- **Victor Franca**, Documentation / `docs.tricentis.com` AI agent owner (exact title not stated). Label: `Victor Franca`.
- **Andrew Demers**, AgentScore. Label: `Andrew Demers`.

---

## Summary

Victor walked through how he built, tested, and maintains the public-facing Tricentis Product Expert agent in Microsoft Copilot Studio, which powers both the `docs.tricentis.com` chatbot and AI search highlights (~8,000 conversations in the last 30 days, stated). Testing is entirely manual and spontaneous in Copilot Studio's built-in test pane, with IT security/approval delays and model-swap behavior shifts as the main friction points. Unlike T1 and ATA's complex multi-system agents, Victor considers manual testing sufficient for a read-only documentation agent today, though he noted Copilot Studio's built-in Evaluate tab is something he wants to try and granted Andrew viewer access to explore the setup.

## What we are currently doing to test AI

1. **Manual, spontaneous testing in Copilot Studio's test pane**
   - Tests directly inside Copilot Studio, where the left pane shows the exact workflow trace (which knowledge sources were fetched, reasoning, and final response).
   - Spent ~5 days (stated) testing extensively before launch by role-playing different user personas (novice vs. experienced, making wrong assumptions to verify the agent corrects them and cites documentation links).
   - Runs adversarial / off-topic guardrail checks—most notably IT's "spaghetti bolognese" test (e.g., asking how to cook spaghetti before creating Tosca modules) to verify the agent refuses off-topic requests.
2. **IT approval & security testing**
   - IT ran their own tests during the purchase/approval ticket (which surfaced the spaghetti bolognese guardrail requirement) before approving public exposure.
3. **Manual pre-publish spot checks**
   - Whenever changing instructions, knowledge sources, or the underlying LLM, Victor runs a few example prompts and guardrail checks in the test pane before clicking **Publish**.
4. **Demo website for team testing**
   - Copilot Studio generates a standalone demo link that can be shared with teammates to test outside the Studio UI.
5. **Production monitoring & user feedback**
   - Uses Copilot Studio's **Monitor** tab to track conversation volume (~8,000 in the last 30 days; >20,000 total, stated), peak topics (e.g., TDM, buffer usage), and resolution rate (~85% resolved on a peak day, stated).
   - Relies on the embedded feedback button on `docs.tricentis.com` pages (only 1 complaint about an incomplete answer across >20,000 conversations, stated).
   - **Not yet used:** Copilot Studio's built-in **Evaluate** tab (automated evals on a cadence / pre-publish) and **User feedback** auto-collection.

## Biggest problems

1. **IT approval friction, repeat checks, and lost session visibility (top pain point):**
   - "The biggest rails for me were, I don't know, IT tickets, dealing with delays, and questions that were already in the ticket, you know, the usual." — Victor Franca
   - IT came back weeks after approving to re-check, alongside licensing/billing model issues.
   - IT/privacy restrictions also removed Victor's access to individual session transcripts in the Monitor tab: "I used to see a lot of, like, the sessions individually... I cannot see it anymore. I guess privacy, you know." — Victor Franca
2. **Model swaps cause major behavioral shifts:**
   - Changing the underlying LLM has "the biggest impact, even more than the MD file sometimes" (e.g., OpenAI models being overly verbose vs. more direct models), requiring manual re-testing before publishing.
3. **Manual knowledge curation & stale-source risk:**
   - New products (e.g., Tenant Management) must be manually added and out-of-support products manually removed from the Knowledge tab.
   - Enabling general web search previously caused the agent to pull outdated Tosca guides from third-party testing forums, so web search and ungrounded responses are both turned off.
4. **Built-in moderation causes false refusals:**
   - Turning up Copilot Studio's moderation guardrails caused the agent to refuse honest, legitimate product questions, forcing Victor to keep moderation set to low and rely on prompt instructions instead.

## Process for creating and maintaining scenarios

1. **No formal test suite or scenario catalog:** Testing is "more spontaneous" / organic, grounded in Victor's domain knowledge of how documentation users struggle.
2. **Iterative prompt-tuning loop:** Run persona-based or adversarial prompts in the test pane → inspect the left-hand source/workflow trace → edit the `.md` instruction file (scope, tone, Shift Sync fallback, no competitor comparisons, sensitive data rules) → re-test.
3. **Knowledge curation:** Manually add/remove `docs.tricentis.com` sources in the Knowledge tab; relies on page metadata tagging which version is latest for on-premises products like Tosca.

## How the agent & publishing workflow works

- **Platform & model:** Microsoft Copilot Studio (`copilotstudio.microsoft.com`), currently running "GPT-6 LUNA quick response" (stated).
- **Cost & guardrails:** Flat fee covering ~10,000 credits/month with per-credit overage; actual spend stays under $300/month, with an alert at $400 and a hard cap at $500 to prevent public abuse (stated).
- **Exposure:** Published via **Channels → Native App** (API endpoint), which powers both the `docs.tricentis.com` chatbot and Google-style AI highlights in documentation search.
- **Release flow:** All edits stay local until clicking **Publish**, which can either force the newest version to all active endpoints or apply only to new sessions.
- **MCP channel:** Not yet enabled on the tenant; requires contacting Microsoft to turn on (expected in the coming weeks), which would allow connecting the docs agent to Claude or other agents.

## Decisions

- **Copilot Studio exploration:** Victor granted Andrew viewer access to his Copilot Studio agent so Andrew can inspect the configuration, test pane, Monitor, and Evaluate tabs.

## Action items

| # | Action | Owner | Due | Status |
|---|--------|-------|-----|--------|
| 1 | Explore Victor's Copilot Studio agent (viewer access granted) to review its test pane, Monitor, and Evaluate capabilities | Andrew Demers | Not set | Open |

## What this means for AgentScore

- **Simple, read-only docs RAG is not the primary wedge:** Unlike T1 and ATA (multi-system agentic workflows with daily breakage and hours of manual triage), a single-domain, read-only Copilot Studio docs agent is "good enough" with manual testing and built-in Studio analytics. AgentScore should not lead with simple FAQ/docs bots.
- **Where AgentScore *does* add value for Copilot Studio and similar teams:**
  - **Model-swap & prompt-change regression testing:** Victor's biggest technical testing trigger is swapping LLMs. Running a repeatable regression set + guardrail checks (like IT's "spaghetti bolognese" test) before publishing replaces ad-hoc manual spot-checking.
  - **Defensible IT / governance sign-off reports:** Victor's #1 pain point was IT approval delays and repeat re-checks. A shareable evaluation report covering grounding, off-topic/injection guardrails, moderation false-refusal rate, and cost/latency directly accelerates IT sign-off—especially when teams connect internal sources (ServiceNow, SharePoint, Jira) or add write/tool actions.
  - **Quality signal without violating session privacy:** IT revoked Victor's access to individual user sessions for privacy reasons. Aggregated task-level failure clustering and governed/redacted trace evaluation give owners visibility into what is failing without exposing raw user PII.
  - **Platform-native competition check:** Copilot Studio already ships a built-in **Evaluate** tab, **Monitor** tab, and **Demo Website**. AgentScore's differentiation must be cross-platform evaluation (Copilot Studio alongside Tosca Cloud, ATA, Snowflake Cortex, etc.), calibrated judge trust, and defensible release/IT-approval reports—not duplicating a basic single-platform prompt runner.

## Parking lot

- Enabling Microsoft Copilot Studio's MCP channel on the tenant (via Microsoft contact) to allow connecting the docs agent to Claude or other internal agents.

## Transcript notes

- **Corrections applied:**
  - "ClassGab" → Tosca (context: "create modules in Tosca").
  - "book spaghetti" → cook spaghetti.
  - "connector in cloud" / "cloud connector" → likely Claude (context: exposing via MCP to create a connector).
  - "GPT-6 LUNA" / "LiDAR" → kept as stated; likely ASR mishearings of Copilot Studio model names.
- **Unconfirmed names and roles:**
  - Victor Franca: owns the `docs.tricentis.com` AI agent in Copilot Studio; exact job title not stated.
