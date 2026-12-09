# What we learned from the first attempt

## Evals are hard

### Claims
- We can't yet show our scores are correct, and our own research team says so (11-04).
- Buyers ask the same question: Workday ("why trust the judge"), Eaton (ground truth), Tritusa (63.4), DEVK (sample size).
- Experts converge on labeled ground truth: Aptiv's Brennan, Tritusa's best practice, and our own internal research team.

### Evidence
- Internal working session, 2026-11-04: we could not say how to know the evals cover an agent's use case, or how to check an eval measures the right thing without deep knowledge of the agent. ATA scored 93 on automation task success, which "feels too high", and the rubrics were moved into AgentScore without separate validation. The judge is not fully repeatable. The agreed method is a manually labeled ground-truth set of 30 or more traces. [session](../discovery/sessions/2026-11-04-internal-eval-benchmarks.md)
- Workday's QA lead asked "there's a response, no error, how do you know it's accurate?" The answer wandered from LLM judge to golden dataset to "probably not a replacement if you're thorough." [session](../discovery/sessions/2026-07-24-workday.md)
- Labeled results are stored and could become ground truth, but nobody has used them that way yet. [session](../discovery/sessions/2026-11-04-internal-eval-benchmarks.md)

### Confidence
Medium

### So What
- Make ground truth a first-class object in the product. Store labeled trace sets per agent and run every eval or rubric change against a fixed set before it ships (the 11-04 method, built in). It is the same mechanism as the customer golden dataset (Workday, Meta POC, Aptiv, Eaton), so one build serves our own benchmark and the customer feature. Labels are already stored but nothing reads them as ground truth.
- Build the labeling flow in plain language. Summarize a trace as "you asked X, the agent did Y, the output was Z", then ask whether that was right and, if not, what should have happened. That gives non-technical users a way to contribute ground truth and lets us check the evaluator.
- Finish the front end for what the backend already does: upload expected answers up front (Eaton hit this on day one).
- Show how far to trust each score. Today only the composite has a confidence interval. DEVK asked for one per eval, and BearingPoint asked to set the trace minimum and repeat-run count, which exist only on the backend. Expose both, and say when the sample is too small.
- Explain every score as a breakdown of what pulled it down. Tritusa left unable to say where 63.4 came from. Plain-language judge output is already in the backlog and should move up.


## Trace grading can't reach many agents, and users want to run their own scenarios

### Claims
- Many users are testing/integrating systems that they either do not have access to the root traces or cannot make updates to the agent itself
  - These users must still test their agent and need a valid testing strategy
- The single most requested feature is test scenarios/test bank/simulation testing. Seven sessions across six accounts asked for it

### Evidence
- Aptiv has fully managed Gemini/Dialogflow and Google NL2SQL agents with no instrumentation surface. The call notes say "that might be a gap then that we have." [session](../discovery/sessions/2026-09-25-aptiv.md)
- Wolters Kluwer's internal FAB platform needs the FAB team to add the endpoint config, so individual teams can't instrument their own agents. [session](../discovery/sessions/2026-09-wolters-kluwer.md)
- Tritusa's agent was built in AI Workspace and calls only standard Tricentis MCP functions, so the prompt is the only lever its owner thinks he has. He said the improvement suggestions were not readable enough. [session](../discovery/sessions/2026-11-10-tritusa-follow-up.md)
- LGT Financial's agent uses MCPs that exist only inside the bank. The workaround is manual: run the agent locally, export chosen traces, apply the advice locally. [session](../discovery/sessions/2026-11-19-lgt-financial.md)
- Tritusa also has SAP Joule and Microsoft Copilot agents. Neither platform is supported today. [session](../discovery/sessions/2026-11-10-tritusa-follow-up.md)

Counter-evidence: where the user does own the agent, the loop landed. LGT's David "specifically liked agents talking to each other to improve and retest", where the coding agent reads scores and advice through the MCP, applies the fix, and rescores. [session](../discovery/sessions/2026-11-19-lgt-financial.md)

### Confidence
High

### So What
- Version 1 assumed we could read the agent's traces. The next version needs more than one way in: OTel traces, a supported trace upload (API or CLI) for agents we can't instrument, and scenario runs we drive ourselves. LGT's manual export-and-apply workflow is the upload path without the product support. DEVK's CLI and the API Tritusa asked for are the starting points.
- Build the scenario runner as a core capability, not a roadmap item. It is the most requested missing feature (seven sessions) and probably the only way to reach agents with no instrumentation surface, like Aptiv's Google-managed ones. The open question is whether those platforms expose an endpoint we can call - this needs to be confirmed.
- Pick connectors by repetition. Microsoft Copilot Studio and Azure Foundry appear in three accounts (Aptiv, Eaton, Tritusa) with no confirmed path. SAP Joule appears in one, with agents Tritusa has offered to test against. Test one real Foundry-built agent end to end first.
- Keep the coding-agent loop (MCP reads scores and advice, applies the fix, rescores). It landed where the user owns the agent (LGT, Tritusa). For prompt-only agents, the advice has to name the specific change and why, or it reads as "improve your prompt".

## Most teams test by hand, or not at all

### Claims
- Many users are currently typing prompts/inputs into their agent and evaluating the outputs
- Some users are utilizing automation but still comparing or evaluating the outputs manually

### Evidence
- L'Oreal's testing is "entirely manual": run a prompt, open the dashboard, compare the agent's answer to the query results, and track accuracy, tokens, and latency by hand. He asked twice whether he could hand AgentScore 10 to 15 test prompts to run, and was told no. [session](../discovery/sessions/2026-09-24-loreal.md)
- DEVK has no production agents and does not test agents with automation. Testing is a prompt compared by hand to the result they wanted. Their Tosca expert described the same habit inside Tosca: fill the prompts, export the results, and measure them. Neither pushed back when Andrew said this is how most teams test. [session](../discovery/sessions/2026-12-03-devk.md)
- Meta has no QA function for agents. Sri is removing engineer self-testing and has nothing to replace it with. [session](../discovery/sessions/2026-08-11-meta.md)
- Aptiv's most advanced builder tests with a human-in-the-loop pass with component engineers before release. [session](../discovery/sessions/2026-09-25-aptiv.md)
- Workday's QA lead expected testing to mean author cases, invoke the agent, and assert outcomes, and asked "where are the tests in the demo?" [session](../discovery/sessions/2026-07-24-workday.md)
- The same need shows up as a request: user-defined scenarios and synthetic test data came up with Meta (twice), L'Oreal, Tritusa, Eaton, PG&E, Accenture, and DEVK. [session: Meta POC scoping](../discovery/sessions/2026-09-11-meta-poc-scoping.md), [session: Tritusa](../discovery/sessions/2026-09-11-tritusa.md), [session: Eaton](../discovery/sessions/2026-10-01-eaton.md) (the PG&E and Accenture rows are only in the feedback log, which is not migrated yet)

### Confidence
High

### So What
- Version 1 replaces only the "compare" half of manual testing, and only once real traffic exists. Users also want to replace the "run my prompts" half (L'Oreal asked twice). The smallest useful slice of the scenario runner is a user-supplied batch of prompts, with optional expected outcomes, run against the agent and graded. Scenarios are asked for in several forms: a prompt batch (L'Oreal), edge cases from Jira stories (DEVK), adversarial runs (Meta, Eaton), synthetic data (Tritusa). The prompt batch is the common denominator, so build it first and leave adversarial and synthetic generation for later.
- Decide explicitly whether we build the driver or use Tosca as the driver. The Workday buyers drew "Driver → Agent → Traces → AgentScore grades" themselves. Meta's partner already has an underused Tosca footprint. DEVK expected a Tosca module and found none. Integrating avoids building test authoring from scratch, but couples us to Tosca.
- Keep time to first score short for teams with no testing habit (BearingPoint, LGT, M2Q's customers). Auto profile and verdict work for them. Don't add setup steps ahead of the first score.
- No session quantifies time saved. Log in-product how many scoring runs replace manual checks, so the savings claim comes from usage and not from interviews.

## The person on the call isn't the person who connects the agent

### Claims
- The booker is rarely the person who would connect an agent: Aptiv, WK, Merito, Meta, Workday.

### Evidence
- Aptiv: the Test Architect who owns the Tricentis tools (Sundaram) brought the call, but the agents are built by three other people on Copilot Studio, Azure Foundry, and Gemini/ADK. [session](../discovery/sessions/2026-09-25-aptiv.md)
- Wolters Kluwer: the buyer (Paul) thought AgentScore would be "pointed at a GitHub repo and read the traces". The Labs signup contact (Chris) did not know how WK stores traces or whether they use OpenTelemetry. A third person (Hope) wanted hands-on access before giving feedback. [session](../discovery/sessions/2026-09-wolters-kluwer.md)
- Merito: the CTO and a Director of Professional Services were on the call. The person who signed up through Labs was not. Merito has no production agents. [session](../discovery/sessions/2026-10-06-merito.md)
- Meta: the buyer (Sri) leads 30 to 40 engineers who build the agents. The POC was scoped through a delivery partner. [session](../discovery/sessions/2026-09-11-meta-poc-scoping.md)
- Workday: a delivery director (buyer) and a senior QA lead (the likely user) heard different things. The QA lead left unconvinced it was a testing tool. [session](../discovery/sessions/2026-07-24-workday.md)
- Love's and DEVK are Tosca customers who came out of curiosity, with no agent to score. [session: Love's](../discovery/sessions/2026-10-02-loves.md), [session: DEVK](../discovery/sessions/2026-12-03-devk.md)
- Activation: of 6 companies invited on 2026-10-12, 1 had signed in by 2026-11-04. None of the 3 invited on 2026-11-02 had. This is in `Beta Cohorts.md` in the old repo and is not migrated. The sign-in dates there were entered by hand.

### Confidence
Low

### So What
- Make the output something a booker can forward: a read-only shareable report (score, profile, verdict, root cause) or an export. Tritusa needs a client-facing audit report and the HTML save failed live. BearingPoint, L'Oreal and Eaton asked for something to show a manager. Aptiv needs documents for an architecture review board. This is the product surface that crosses the booker/builder gap.
- Let the booker hand setup to the builder. M2Q accepted "connect the MCP so your coding agent answers setup questions", and LGT liked the coding-agent flow. Make that a single link or prompt a booker can pass on.
- Give users without an agent a first score. Love's, DEVK, Merito, M2Q and New Vision had no connectable agent, and Merito suggested a toy fantasy-football agent. A sample agent or demo tenant with example use cases is an inference, not something anyone asked for. It would still let a curious booker see a score.
- Instrument first trace, first scoring run and repeat runs in the product. The activation numbers above are small, hand-entered and unmigrated, so the next retrospective should rest on usage

## Users want us to decide what to measure

### Claims
- Many users do not know what to test, what good looks like, or how to tell an agent is ready to ship

### Evidence
- "Knowing what to measure" is called the strongest and most differentiated message in the Workday and Wolters Kluwer debriefs, and Andrew made the same point to New Vision: evals are largely a solved problem and knowing which to apply to which agent is the hard part. [session: Workday](../discovery/sessions/2026-07-24-workday.md), [session: Wolters Kluwer](../discovery/sessions/2026-09-wolters-kluwer.md), [session: New Vision](../discovery/sessions/2026-10-08-new-vision.md)
- BearingPoint's contact asked for the evaluation criteria and the setup steps so he can show his manager and, later, BearingPoint's own clients. He expects clients to ask "how do you know the agent works?" in a couple of months. [session](../discovery/sessions/2026-09-23-bearingpoint.md)
- Tritusa asked for ready-made packs per industry and region (BFSI, EU/GDPR data privacy, risk and regulatory). Custom evals only partly answer this. [session](../discovery/sessions/2026-11-10-tritusa-follow-up.md)
- Tritusa's contact called Andrew's advice "brilliant": start from the agent's success criteria, map each behavior to an eval with a clear rubric, and add a golden dataset of good and bad results. [session](../discovery/sessions/2026-11-10-tritusa-follow-up.md)
- Eaton wants "one consistent standard" across all its agents without slowing teams down. [session](../discovery/sessions/2026-10-01-eaton.md)
- Merito's open question is the evaluation side and "what kinds of agents are generally used". [session](../discovery/sessions/2026-10-06-merito.md)
- LGT Financial framed the product as "is it ready to ship" governance. [session](../discovery/sessions/2026-11-19-lgt-financial.md)

Counter-evidence: some users already know what to test. Aptiv's Brennan runs his own evals practice, and Meta's Sri arrived with a 95% correct-behavior target and a deterministic versus non-deterministic split. They asked for different things, mainly fleet-level scoring and golden datasets. [session: Aptiv](../discovery/sessions/2026-09-25-aptiv.md), [session: Meta](../discovery/sessions/2026-08-11-meta.md)

### Confidence
High

### So What
- Treat profile assignment as the core algorithm. Most users can't say what to measure, so the inferred profile, weights and verdict must be right without configuration. A wrong profile gives a misleading score, as it may have for Tritusa's 63.4. Validate assignment against labeled traces (see Evals are hard) before adding more evals.
- Organize around agent archetypes, not the eval count. Eaton's RAG, workflow and research agents each define "good" differently, and Meta's POC relied on auto-assigned profiles. Ship a small set of archetype profiles validated on ground truth before widening the 41-eval catalog.
- When a score is low, check profile fit first. Offer "does this profile match what the agent does?" with a regenerate-from-traces action. It reframed the 63.4 score on the Tritusa call.
- Keep every default overridable: criteria, weights, thresholds (Eaton, Merito, New Vision, Aptiv). Expert users (Aptiv, Meta) want depth, not fewer options.
- Try a compliance starter pack (PII, GDPR, BFSI) on top of custom evals. Tritusa asked in September and again in November. It's one account, so treat it as an experiment.

## What landed on calls

### Claims
- Root-cause attribution is the capability that landed most consistently: a score, the exact trace and tool call behind it, and a fix.
- Two-line OpenTelemetry setup removed the integration objection for most accounts.
- An auto-built, editable agent profile (purpose, success criteria, failure modes) made "what to measure" feel handled, which supports the "decide what to measure" section above.

### Evidence
- Root-cause attribution drew a positive reaction in 11 of the 16 external sessions:
  - Workday called it the hero feature because it answers "so what do I do now". [session](../discovery/sessions/2026-07-24-workday.md)
  - Tritusa said "brilliant" at the walkthrough of an agent that reported a task done when no tool call fired. [session](../discovery/sessions/2026-09-11-tritusa.md)
  - BearingPoint's contact volunteered enthusiasm for it unprompted and floated turning it into an internal best-practices reference. [session](../discovery/sessions/2026-09-23-bearingpoint.md)
  - It also landed with Meta, Aptiv, Wolters Kluwer, Eaton, L'Oreal, Merito, LGT Financial, and M2Q. [session: Meta POC scoping](../discovery/sessions/2026-09-11-meta-poc-scoping.md), [session: Aptiv](../discovery/sessions/2026-09-25-aptiv.md), [session: Wolters Kluwer](../discovery/sessions/2026-09-wolters-kluwer.md), [session: Eaton](../discovery/sessions/2026-10-01-eaton.md), [session: L'Oreal](../discovery/sessions/2026-09-24-loreal.md), [session: Merito](../discovery/sessions/2026-10-06-merito.md), [session: LGT Financial](../discovery/sessions/2026-11-19-lgt-financial.md), [session: M2Q](../discovery/sessions/2026-12-01-m2q.md)
- Two-line OTel was shown to resonate in 8 sessions:
  - Meta watched traces flow into a fresh tenant on screen. [session](../discovery/sessions/2026-08-11-meta.md)
  - Meta's delivery partner accepted it as low-friction under POC-scoping pressure. [session](../discovery/sessions/2026-09-11-meta-poc-scoping.md)
  - Aptiv's Brennan confirmed his ADK agents already support OpenTelemetry. [session](../discovery/sessions/2026-09-25-aptiv.md)
  - Tritusa liked the "any model, anywhere" answer, including local Llama and Mistral. [session](../discovery/sessions/2026-09-11-tritusa.md)
  - It also landed with Workday, Wolters Kluwer, BearingPoint, and L'Oreal. [session: Workday](../discovery/sessions/2026-07-24-workday.md), [session: Wolters Kluwer](../discovery/sessions/2026-09-wolters-kluwer.md), [session: BearingPoint](../discovery/sessions/2026-09-23-bearingpoint.md), [session: L'Oreal](../discovery/sessions/2026-09-24-loreal.md)
- Auto-derived agent profile and editable criteria: Tritusa said the inferred purpose, success criteria, and failure modes read well against a Tosca agent they recognized. Merito raised no objection to the auto-built profile and verdict. Eaton asked early whether it could override the inferred criteria, and the answer was yes. [session: Tritusa](../discovery/sessions/2026-09-11-tritusa.md), [session: Merito](../discovery/sessions/2026-10-06-merito.md), [session: Eaton](../discovery/sessions/2026-10-01-eaton.md)
- Smaller wins that are specific to one account:
  - Wolters Kluwer called comparing scores before and after an LLM swap the strongest single hit of the call. [session](../discovery/sessions/2026-09-wolters-kluwer.md)
  - Meta's Sri said "that makes sense" unprompted at scoring an individual agent and the collective hierarchy together. [session](../discovery/sessions/2026-08-11-meta.md)

### Confidence
Medium. Every item is a reaction on a call, not usage. Tritusa is the only account recorded as actively using the product, and only 1 of 6 invited companies had signed in by 2026-11-04. Two-line OTel also had limits: it took several back-and-forths to land with L'Oreal, New Vision's Playwright agents were never confirmed to emit traces, and Eaton's Foundry question went unanswered.

### So What
- Keep root cause as the spine: score, trace, advice, fix, rescore. Make the last steps measurable. Show the score change after a fix, and have the advice name the specific change. Tritusa has not moved off the 63.4 score and found the advice unreadable, so getting that agent to a defensible score is the proof point for the next version.
- Keep OTel as the on-ramp and add an ingestion check. After connecting, show what arrived and what is missing (spans, tool calls). Then unknowns like Foundry and Palantir (Eaton), Playwright (New Vision) and Love's Tosca MCP surface in the product, not on a call. Productize the "ask your coding agent to instrument it" path WK liked.
- Promote two features that landed but sit outside this section. Before/after comparison across a model or release change landed with WK, Meta POC, Tritusa, BearingPoint and Eaton. Golden datasets from real traces landed with Workday, Meta POC, Aptiv and Eaton. Both should be named features in the next version, not answers given under questioning.
- Everything in this section is reaction, not usage. The usage instrumentation in the people section is what lets the next retrospective say whether any of it worked.
