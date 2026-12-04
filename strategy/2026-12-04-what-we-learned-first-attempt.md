# What we learned from the first attempt

## Evals are hard

### Claims
- 

### Evidence
- Internal working session, 2026-11-04: we could not say how to know the evals cover an agent's use case, or how to check an eval measures the right thing without deep knowledge of the agent. ATA scored 93 on automation task success, which "feels too high", and the rubrics were moved into AgentScore without separate validation. The judge is not fully repeatable. The agreed method is a manually labeled ground-truth set of 30 or more traces. [session](../discovery/sessions/2026-11-04-internal-eval-benchmarks.md)
- Workday's QA lead asked "there's a response, no error, how do you know it's accurate?" The answer wandered from LLM judge to golden dataset to "probably not a replacement if you're thorough." [session](../discovery/sessions/2026-07-24-workday.md)
- Labeled results are stored and could become ground truth, but nobody has used them that way yet. [session](../discovery/sessions/2026-11-04-internal-eval-benchmarks.md)

### Confidence
Medium

### So What


## Recursive loops are ahead of their time

### Claims
- Many users are testing/integrating systems that they either do not have access to the root traces or cannot make updates to the agent itself
  - These users must still test their agent and need a valid testing strategy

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

## Many companies currently manually test their agentic workflows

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
- Even a small amount of automation could mean big cost/time savings for our users

## The people we are talking to aren't always the ones actually using the product

### Claims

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

## Users want opinionated evals

### Claims
- Many users do not know what to test, what good looks like, or how to tell an agent is ready to ship
- 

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

## What worked

### Claims
- Root-cause attribution is the capability that landed most consistently: a score, the exact trace and tool call behind it, and a fix.
- Two-line OpenTelemetry setup removed the integration objection for most accounts.
- An auto-built, editable agent profile (purpose, success criteria, failure modes) made "what to measure" feel handled, which supports the opinionated-evals section above.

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
