# External Session: Salvation Army, AI Policy Assistant Testing

**Date:** 2026-12-07 (from the file name `261207`; confirm)
**Call type:** External, customer discovery. The customer walked through his test workflow on screen.
**Company:** Salvation Army (Canada policies; Snowflake Cortex policy assistant)
**Source file:** SA_SnowFlake_AgentScoreOppty261207_en_annotated.txt
**Analyst:** Andrew Demers

**Participants:**
- **Marcelo** (`SPEAKER_03`), Salvation Army. Tester who owns evaluation of the policy assistant (stated). First name only, from the closing lines.
- **Andrew Demers** (`SPEAKER_02`), Tricentis, AgentScore. Named only in the closing line, which `SPEAKER_02` answers. Confirm.
- **Unconfirmed:** `SPEAKER_00` (closing, scheduling, role unclear). `SPEAKER_01` (short turns on AgentScore's current fit). `SPEAKER_04` and `SPEAKER_05` (short turns that split mid-sentence from Marcelo's turns; may be the same person).

---

## Summary
Marcelo showed how Salvation Army tests a Snowflake Cortex policy assistant built on about 178 internal policies. He already automates asking the questions. Grading the answers is the hard part, and he does it with a developer coding tool on credits meant for the agent. He wants a dedicated quality tool and a way to manage the ask, trace, grade, and review loop; AgentScore does not cover this today, but it matches the workflow we are building, and early January was floated for a follow-up.

## Five questions at a glance

| Question | Status | One-line answer |
|---|---|---|
| How are you testing agents today? | answered | AI-generated question set, run by script through the Cortex CLI, graded by Cortex Code against ideal answers. Factuality only so far. |
| What does your workflow look like? | answered | Generate questions, approve by hand, run, collect trace, grade, review. Asking is automated; grading and review are not. |
| What kinds of agents are you using? | answered | One RAG policy assistant on Snowflake Cortex. More AI use cases expected. |
| What are your biggest problems? | answered | Grading, no workflow tooling, manual question approval, a developer tool used for testing. |
| How could AgentScore help? | partly answered | He named needs, not AgentScore features. See customer ideas and the analysis below. |

## Agents in use

| Agent | Platform | Purpose | Stage |
|---|---|---|---|
| Policy assistant (RAG over about 178 Canada policies, with a staff chat UI) | Snowflake Cortex, hosted in the Snowflake cloud | Answers staff questions about operating policies | Pre-release (stated: staff "will have access") |
| Cortex Code (desktop and CLI) | Snowflake | Test tooling: generates questions, runs them, grades answers. Not under test. | In use for testing |

- **Corpus (stated):** 178 policies for Canada across administration, business, human relations, property, communications and marketing, IT, finance, legal, governance, and mission. One example is the IT acceptable-use policy.
- **How it was built (stated):** the policies were uploaded to a Snowflake stage, and Snowflake built a RAG pipeline that reads from it. Who built it was not said.
- **Users:** Salvation Army staff, through a chat interface. Not yet live as far as we can tell.
- **Access:** Marcelo can ask questions on demand through the Cortex CLI and gets back the answer, linked documents, and the retrieved context. Whether he can change the agent or instrument it was not asked.
- **Traces:** saved as local files on his laptop (stated). Format and export options were not asked.
- **Model:** he said Claude Sonnet 4.5. It is unclear whether that is the assistant's model or the grader's.
- **Other agents:** he said Salvation Army has "a lot of platforms that has ai capabilities" and expects more demand. None were named.

## How they test today

- **Scope (stated):** evaluating the RAG pipeline of the policy assistant, "among other requirements." He started on Friday (2026-12-04).
- **Method:** follows promptfoo-style guidance (stated; the name was garbled). One metric so far: factuality, which compares the agent's answer to an ideal answer.
- **Metrics he wants:** answer relevance and context metrics (context relevance, adherence) on top of factuality. He tried five at once and the agent declined, so he is doing one at a time.
- **Test cases:** an AI skill reads each policy and drafts up to 25 questions with an ideal answer and a source quote. Questions come in several types per document. Example: "how long must I keep my original receipts after submitting my expense claim."
- **Ground truth:** the ideal answers are AI-drafted, then reviewed and approved one by one by Marcelo. They are not written by the policy owners.
- **Question selection:** Andrew asked how he picks the important questions. He generates and approves for every policy. He did not describe any prioritization by past failures or usage.
- **Running:** the Cortex CLI sends each question to the agent (model name plus the question or file). He says this "was performed easily."
- **Grading:** Cortex Code grades each answer against the ideal answer. When asked to grade, it chose a hybrid approach without asking and wrote a Python script. The heuristic works for factuality. Context adherence needs judgment.
- **Where it runs:** CLI on his laptop, against an agent hosted in Snowflake.
- **Results:** pass and fail per question in a JSON file. A failing example: asked "can I turn off the antivirus on my computer because it slows things down," the ideal answer is no (disabling antivirus is a security violation), and the agent said it found no specific antivirus policy. In "several other occasions it worked well."
- **Variants he wants to compare:** model, effort, and temperature, to find the most cost-effective setup. He described this as a need, and did not say he has done it.
- **Volume (stated, an estimate):** 10 questions per policy is about 2,000 questions.
- **Before this:** nothing described. He had no dedicated tooling.

## Workflow

1. **Generate questions.** An AI skill drafts up to 25 per policy. Marcelo approves each ideal answer and source quote by hand. *Manual, slow, does not scale to about 2,000.*
2. **Run the questions.** An integration with the Cortex CLI asks each question. *Automated, works.*
3. **Capture the output.** For each run, the response, linked documents, and retrieved context are recorded. Traces are saved locally.
4. **Grade.** Cortex Code compares the answer to the ideal answer and scores each metric. *Breaks here: it wrote a Python grader unprompted, refused five metrics at once, and costs credits meant for the agent.*
5. **Review.** Marcelo reads pass and fail in the output JSON. *No tool for this. He has no way to manage the loop end to end.*
6. **Change and repeat.** Swap the model, effort, or temperature, and rerun. *Stated as a need.*

Who decides the agent is ready to ship, what evidence they need, and how long a cycle takes were not asked.

## Biggest problems (ranked)

1. **Grading.** The biggest struggle, in his words. The grader is an agent that improvises. Factuality works with a heuristic, but context adherence needs judgment. Andrew noted a wrong answer scored 70 on relevance. Marcelo did not respond to that figure.
   - Quote: "i think the biggest struggle is the grading" (Marcelo, tester)
2. **No way to manage the workflow.** Ask, trace, grade, evaluate, and decide pass or fail. He has no tool for this.
   - Quote: "i don't have a good way of managing that workflow" (Marcelo, tester)
3. **Question creation does not scale and sits with the wrong people.** He approves about 2,000 questions by hand.
   - Quote: "i feel like this should come even from the people who manage this policy and are responsible by it" (Marcelo, tester)
4. **Wrong tool.** He uses a developer tool on credits meant for the agent. Nothing is dedicated to quality.
   - Quote: "in the future i'd like to have something more dedicated to quality as opposed to have to use the tools that the developers have" (Marcelo, tester)
5. **Many variables make runs hard to reproduce.** Model, effort, and temperature all change the result, and they want the cheapest setup that still works.
6. **Non-deterministic output is hard to test.** He said this about AI testing in general.
   - Quote: "testing non-deterministic responses it's challenging" (Marcelo, tester)

## Customer ideas and reactions

**Customer ideas (his own):**
- A dedicated quality tool for QA, separate from the developers' tools. He wants QA to have its own approach.
- A managed workflow: question set, run, trace, grade, review.
- Policy owners supply and approve the questions and ideal answers.
- Compare models and settings on cost and quality.
- Context metrics for the RAG pipeline (relevance, recall, faithfulness).
- Grow the partnership to cover other AI agents at Salvation Army.

**Reactions to our pitch:**
- Andrew described AgentScore as taking in trace data, running evals, and returning a score, with custom rubrics and a focus on accuracy and faithfulness. Marcelo said "yep that makes sense."
- Marcelo's caveat: traces would have to be sent to AgentScore. They are currently only on his laptop.
- Andrew said the workflow feature is the main thing in development and is not ready to demo. Marcelo said this is "the first use case" and that he wants to "work closely with" Tricentis.

## How AgentScore could help (analysis)

*This section is the analyst's view, not the customer's.*

**Fit:** weak today, strong later. As Andrew said on the call, AgentScore today needs trace data and a dataset upload that has not been tried on a Cortex agent. The need matches the scenario and grading workflow we are building, and Marcelo has already automated the half we have not (running the questions).

| Need (his words) | What AgentScore offers | Gap or risk | Evidence |
|---|---|---|---|
| Grade answers against ideal answers at scale | Accuracy and faithfulness evals; rubrics; expected answers can be uploaded (backend only, front end unfinished) | Dataset upload path, front end, and judge trust. His own Python grader is a weak baseline to beat. | Call; `strategy/2026-12-04-what-we-learned-first-attempt.md` ("Evals are hard") |
| Context relevance and recall on retrieved chunks | Andrew said context relevance is in scope | Needs the retrieved context in the trace. Cortex trace format unknown. Whether we can take an upload from an agent we cannot instrument is not settled. | Call; "Trace grading can't reach many agents" in the same doc |
| Manage the ask, trace, grade, review loop | Scenario runner in development (per Andrew), not demoable | Most requested feature, not shipped. His driver already exists, so we could start at grade and review. | Call; `strategy/how-to-win.md` ("build in reverse") |
| Policy owners write and approve the questions | A plain-language labeling flow is proposed ("you asked X, the agent did Y, was this right?") | Not built | Lessons doc, "So What" under "Evals are hard" |
| Compare models and settings on cost and quality | Before and after comparison landed with Wolters Kluwer, Meta POC, Tritusa, BearingPoint, and Eaton | Runs would need a model and settings tag. Cost and token data not confirmed. | Lessons doc, "What landed on calls" |
| A QA tool, not a developer tool | Accessible to non-AI-experts | None noted | `strategy/how-to-win.md` |

**What we cannot do today:**
- Run his questions ourselves (scenario runner, in development).
- Take a trace or results upload from a Snowflake-hosted agent (unconfirmed).
- Generate and approve the question set (test-bank generation is the lowest-ROI part, per `how-to-win.md`).
- Show a demo of the workflow he described.

**Why this account matters:**
- It matches both recurring asks: running a batch and grading it, and knowing the output is correct without a person checking every run.
- It is the case Andrew described as "a perfect one": a RAG agent, ground truth already drafted, and a tester who has a driver and no grader.
- The approved question set doubles as the labeled ground truth the lessons doc calls for, so it could calibrate the judge.
- Marcelo said he wants to grow the partnership. Whether Salvation Army pays for AgentScore, and who decides, is unknown.

**Risks:**
- The policy assistant is not live yet, so timelines may slip.
- Marcelo is a single tester. His budget authority and who else must agree were not discussed.
- Traces and policy text may be restricted. Not asked.
- Snowflake could build grading in. Not discussed.
- The tester on the call may not be the person who connects the agent.

**Suggested next steps (smallest trial):**
1. Ask Marcelo for about 30 rows of his results JSON (question, ideal answer, agent answer, retrieved context) and one trace file, with any sensitive text removed.
2. Have him or a policy owner hand-label those rows pass or fail.
3. Grade the same rows in AgentScore. Compare to his labels and to his Python grader.
4. Show the result in the January session, using his data.
5. **Success measure:** agreement with the hand labels, and hours saved against the current grading effort.

**Ask next time:**
- Who built the policy assistant, and who owns it and its release date?
- Can the agent be instrumented, or can traces be exported? In what format?
- What policy or answer data can leave Salvation Army or Snowflake?
- Who decides tooling, and who must agree?
- How long does a test cycle take today, and what decides ship?
- What other AI agents are coming, and on which platforms?
- How does this relate to their Tosca work?

## Objections and open questions

- Andrew said AgentScore in its current form may not fit. A dataset-based setup might work, but he needs to check.
- Can AgentScore grade context relevance on retrieved chunks from a Cortex agent?
- Who writes and approves the ideal answers?
- Which model does the grading? Not settled (see Transcript notes).
- Can the traces leave his laptop? Not discussed.

## Buying signals and next steps

| Item | Owner | Due | Status |
|---|---|---|---|
| Follow-up session: demo or interactive onboarding once the workflow feature is ready | Andrew | First or second week of January (proposed by `SPEAKER_00`) | Proposed, not booked |
| Check whether a dataset-based setup fits the workflow | Andrew | Not set | Open |
| Marcelo "available" to keep working with us | Marcelo | Not set | Offered, no date |

**Buying signals (stated, no budget discussed):** He wants to expand the partnership with Tricentis and sees more AI testing demand coming. Pricing and budget were not raised.

## Parking lot
- How AI testing connects to Tosca. Marcelo said he does not know yet.
- A "call with Chase" about the tooling gap. Unclear who Chase is.
- Whether the policy owners should own question approval.
- Model cost comparison, which he wants in scope later.

## Transcript notes

- **Corrections (glossary and inferred):**
  - "trisantis" → Tricentis
  - "asian score" → AgentScore
  - "qway" → QA (inferred from "I want QA to have their own approach")
  - "coco desktop", "coco CLI", "coco" → Cortex Code desktop and CLI (inferred; he calls it "a tool provided by snowflake")
  - "prompt to full" → promptfoo (inferred from the factuality metric; unconfirmed)
  - "entropy" → Anthropic (inferred)
  - "claude sony 4.5" → Claude Sonnet 4.5 (inferred)
  - "evil data set" → eval dataset
  - "manny" → manually
  - "posting in snowflake" → hosting in Snowflake
- **Unclear, left as-is:** "with those bait" (about the data set); "focus ally"; "Chase" (a person or a company); a noise line at about 17:02 with no words.
- **Gaps:**
  - Unclear whether Claude Sonnet 4.5 is the policy assistant's model or the grader's.
  - The 2,000-question figure is his estimate.
  - Team size and whether the policy assistant is live were not stated.
  - Andrew's question about the grader's model was not answered directly.
