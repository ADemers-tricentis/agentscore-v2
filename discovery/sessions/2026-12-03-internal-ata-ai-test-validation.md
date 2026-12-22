# Internal Session: ATA AI Chat Test Validation

**Date:** 2026-12-03 (from the recording file name, GMT)
**Call type:** Internal working session
**Team:** ATA (AI chat test automation), with AgentScore
**Source file:** GMT20261203-093819_Recording.transcript.vtt
**Analyst:** Andrew Demers

**Participants** (the VTT uses names, not `SPEAKER_` labels):

- **Eran Sher**, role unconfirmed. Udi says Eran runs the ATA daily meetings. Label: `Eran Sher`.
- **Udi Weinberg**, role unconfirmed. Speaks for ATA's model and agent decisions. Label: `Udi Weinberg`.
- **Catalin Vasilescu**, ATA tester in Vienna (stated). Runs the nightly AI chat suite. Label: `Catalin Vasilescu`.
- **liornabat**, AgentScore side. Called "Leo" on the call. The 2026-11-04 notes name Lior as the contact for ATA trace data. Label: `liornabat`.

---

## Summary
ATA runs about 200 hand-written prompts through the AI chat every night, driven by Playwright across six AWS VMs, and about 10% of cases fail for flaky reasons. Catalin spends 3-4 hours each morning checking results by hand, because "task completed" only shows that the chat finished, not that the test is correct. The team agreed to tackle morning validation first, and Leo will start by confirming that test-run traces reach AgentScore in full.

## Biggest problems (ranked)
Eran named three problems, in this order. The team then agreed to take morning validation first, and to leave prompt coverage, response time, and token cost until that is faster.
1. **Morning review does not show the test is correct.** This is the problem they agreed to solve first. Catalin spends 3–4 hours each morning on the nightly run. The chat ends with "task completed" or "completed successfully, task finished," which only shows the chat finished. Through Commander MCP he can confirm a test case landed in a folder. He cannot tell whether the steps are the ones he wanted. Two paths (click Create Sales Order, or search for it) can both be valid, and only a person can say so. He inspects by asking another agent what the test did. A Cursor check they tried only reported "succeeded."
   - Quote: "3-4 hours, at least." (Catalin Vasilescu, tester)
   - Quote: "I cannot really see, okay, is what I really wanted or not." (Catalin Vasilescu, tester)
   - Quote: "it could see only succeeded, but succeeded doesn't mean anything." (Catalin Vasilescu, tester)
   - Quote: "the task was completed even doesn't mean anything." (Eran Sher)
   - Quote: "It must be that the validation that we will do with AgentScore will match the quality of the manual inspection, but with less time." (Eran Sher)
2. **About 10% of nightly cases fail because the agent is not deterministic.** Even a move from A to B can fail, and Catalin reruns those in the morning by asking Cursor to try again. Deterministic operations are checked automatically. On the non-deterministic cases the result differs every time, and the inspection is manual.
   - Quote: "let's say 10% of the test cases, in the nightly, eventually failed, because it's not 100% deterministic" (Catalin Vasilescu, tester)
3. **A model change turns the suite red.** They started on Haiku because of cost (Udi) and moved to Sonnet 5.5 just before release. A switch from Haiku to Haiku 4.5 once made every case red, and they could not run a test case. The Haiku version is unconfirmed; Catalin hedged it.
   - Quote: "every time when we switch to a new model, everything will be a mess." (Catalin Vasilescu, tester)
   - Quote: "We switched from Haiku, I think it was 4, to Haiku 4.5, and everything was red." (Catalin Vasilescu, tester)
4. **Prompt creation is manual, and nobody reviews it for gaps.** Eran called this his first problem, then parked it. About 200 prompts across 11 scenarios. No one checks for a missing critical prompt. He wants a partner that says the coverage is good, or names what to add. Leo suggested generating about 2,000 prompts. The team is not ready for that.
   - Quote: "The prompt creation is done manually, and it's not supervised." (Eran Sher)
   - Quote: "No one is reviewing, it's like you're working on your own." (Eran Sher)
5. **Response time and token cost are not tested.** Eran called this the third problem, and the next one after validation. The suite runs at night, so nobody sees that a user would find it slow. He also said validation cannot go into CI while it takes hours and burns tokens. Catalin said they do not test either today.
   - Quote: "There is no other test, not response time, and not tokens." (Eran Sher)
   - Quote: "our AI budget is exploding anyway, so the testing will be very, very expensive." (Eran Sher)
6. **There is no single owner for the AI agent.** The work has split across Tosca Commander, MCPs, and the chat. Catalin files agent bugs as tickets to whoever picks them up. The agent has moved between teams in recent weeks.
   - Quote: "there's not a single contact point for AI." (Udi Weinberg)
7. **Deterministic operations go through an LLM.** Most of the suite is simple work (create a folder, move a test case) that does not need reasoning. Eran wants this raised with product and engineering. It is outside the testing pilot.
   - Quote: "Why do we use AI for basic operations that you don't need reasoning?" (Eran Sher)


## Decisions
- **Validation comes first.** Cut the morning review from hours to minutes. Prompt coverage and response time and token criteria come after.
- **Define the problem before choosing a product.** Eran set AgentScore aside on purpose so the team would not "force" a solution onto the problem.
- **Two steps.** First confirm that every test-run trace lands in AgentScore. Then make any ATA-side changes that are needed.
- **Side-by-side work.** Leo works with Catalin through one full validation cycle.

## Action items

| # | Action | Owner | Due | Status |
|---|--------|-------|-----|--------|
| 1 | Confirm that every trace from an ATA test run arrives in AgentScore, starting with one run | Lior (Leo) | Not set | Open |
| 2 | Walk through one full validation cycle with Catalin and define what "correct" means per test | Lior (Leo), Catalin | Not set | Open |
| 3 | Share one sample run's trace IDs and its Tosca ScratchBook result log with Lior | Catalin | Not set | Implied, not agreed |
| 4 | Talk with Colwell about the approvals and pipeline access needed to export traces (OpenTelemetry, CI) | Eran, with Colwell | Not set | Open |
| 5 | Join the Colwell conversation | Andrew Demers | Not set | Named by Eran, not confirmed |
| 6 | Find who owns the ATA AI agent in engineering and how they test it | Eran | Not set | Open |
| 7 | Raise with product and engineering why deterministic operations (create folder, move test case) go through an LLM | Eran | Not set | Open |
| 8 | Bring the second ATA tester into the pilot | Eran | Not set | Offered, not agreed |
| 9 | Check whether the validation problem also applies to customers building conversational agents | Not assigned | Not set | Open |

## Parking lot
- **Prompt coverage review.** Nobody reviews the 200 prompts for gaps. Eran wants a partner that flags missing critical prompts. Leo floated generating about 2,000 prompts, which the team is not ready for.
- **Requirements as input.** Udi asked whether Jira or Confluence requirements feed the prompts. Eran said Tricentis One should own that, so it is parked.
- **Response time and token cost are not measured.** Eran wants both as criteria and flagged the AI budget. Catalin said they do not test either today.
- **Model changes break the suite.** The team moved from Haiku to Sonnet 5.5 before release, mainly for cost. Haiku 4.5 once turned everything red. Leo says the flakiness comes from instructions that do not fit the model, and offered help with instruction tuning.
- **Agent ownership is unclear.** The agent has moved between teams several times in recent weeks. Catalin raises agent bugs as tickets to whoever picks them up. Udi says there is no single AI contact point.
- **Why Playwright and not Tosca.** Catalin says it was not his decision. Eran flagged it as a question for later.
- **Test source of truth.** Test cases live in repo files and scenarios in Jira epics, with no test management tool.
- **Earlier attempt.** Catalin tried a Cursor-based check. It reported only "succeeded", which was not enough.
- **Traces already in AgentScore.** The 2026-11-04 notes say ATA traces already show up in AgentScore. Confirm whether test-run traces are a separate stream.
- **Agent Browser.** Leo suggested headless Agent Browser runs. Eran set it aside.
- **Evals and prompt management.** Eran wants to talk with Dro about evals and prompt testing, where "you're managing prompts and data" (Leo calls it stimulation testing).

## Transcript notes
- **Corrections applied:**
  - "Agent School" and "Agent Score" (also "Agency") → AgentScore. Inferred from Eran's question and Leo's reply. Confirm.
  - "Toscale Commander" → Tosca Commander.
  - "Kursor" → Cursor.
  - "Playwriter" → Playwright.
  - "Better Stake" and "BetterStake" → Better Stack.
  - "Sana" and "Sonet" → Sonnet.
  - "Fiority" → Jira. Inferred from the epics context.
  - "scratch book" → ScratchBook (Tosca's result log). Inferred.
  - "AIC" and "AI Jed" → AI chat (the ATA AI chat).
  - "Paula" in Catalin's line is Leo (liornabat).
- **Unconfirmed names and roles:**
  - Colwell. Probably David Colwell, VP AI/ML, per the 2026-10-01 Eaton notes. Not confirmed on this call.
  - Dro. Possibly Dave, the AI/agent lead named in the Wolters Kluwer notes.
  - Haydn, Benedict, Michelle, Roger, Victor, Mario, Matt, Yan. Mentioned without roles.
  - Florian. Eran and Udi call him an engineering manager.
- **Garbled or unclear:**
  - "Neaga was soap" right after the 3-4 hours figure.
  - The "Husto" tool reference. Probably a general-purpose LLM.
  - The "Cox" and "Kirsten" line.
  - "Yan" and "Young".
  - The "Haiku 4" and "Haiku 4.5" version (Catalin hedged).
- **Gaps:** Who owns the ATA agent was not resolved. The Playwright decision has no recorded reason. Several passages overlap.
