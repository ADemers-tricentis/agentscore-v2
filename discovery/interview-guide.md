# AgentScore Discovery Interview Guide

Use this to run a customer discovery call. The sections follow the five questions in the `feedback-session-notes` skill, so the notes map straight into a debrief in `sessions/`. Ask before you pitch. Aim for about 45 minutes, with most of the time on the customer talking.

## Before the call

- Confirm who will connect the agent and who will use the output. The booker is often neither (see the people section of [the strategy notes](../strategy/2026-12-04-what-we-learned-first-attempt.md)). Invite the builder if they aren't on the call.
- Ask them to bring one recent agent run, trace, or test result, good or bad.
- Note the agent platform and stage (prototype or production) before the call starts.

## Opening (2 minutes)

- "Tell me about the agents you're building or running, and what they do."
- Don't demo yet. Use the first questions to learn their language. Ask how they define "testing" before you explain what AgentScore does.

## 1. How are you testing agents today?

- Walk me through the last time you changed an agent. What did you run, what did you check, and how long did it take?
- Where do your test prompts or cases live, and who wrote them?
- How many of these checks are manual? Do you compare outputs by hand?
- What have you tried before, and why did it stop working?

## 2. What does your workflow look like?

- Who decides an agent is ready to ship, and what evidence do they look at?
- What does the checking cost in hours per release?
- Where do traces live today? Do you use OpenTelemetry, and who controls that setup?
- Can you run the agent on demand with your own prompts, or only see real traffic?
- What approvals do you need to export traces or connect a test environment?

## 3. What kinds of agents are you using?

- Which agents are in production, which are in build, and on what platform (Copilot Studio, Foundry, Gemini/ADK, Agentforce, custom code, Tosca)?
- Do you own the agent's code and config, or only its outputs?
- Which of these agents matter most, and why?

## 4. What are your biggest problems?

- What must this agent do well, and what failure would actually hurt you?
- Walk me through a recent bad answer or failed run. What happened, and how did you find out?
- How do you know today whether an answer is correct? Do you have any labeled examples?
- If a score said 85, what would you need to see before you believed it?
- What would make you stop trusting an AI judge?
- Which standards apply (GDPR, PII, banking or insurance rules), and who sets them?
- Is any data restricted, and what can leave your environment?

## 5. How could AgentScore help?

- Ask for their ideas before showing anything. "If this worked perfectly, what would it do for you?"
- What would you show your manager, client, or architecture board?
- What decision would a score change for you this month?
- Could your team label 30 real runs by hand this week? Who would do it?
- Who else has to agree before you could use this?
- Would a batch of 10 to 15 of your own prompts, run and graded, be useful on day one?

Only after their answers, show the part of the product that matches what they described. Keep a separate note of their ideas and their reactions to what you showed.

## Close (3 minutes)

- Ask for the next step, its owner, and a date. "What would you need to try this on one agent?"
- Ask whether the builder or someone else should join the follow-up.
- Ask permission to share the trace or run they brought, if they can, and what they can't share.

## Watch-outs

- Don't argue about whether AgentScore is "a testing tool". Find out how they define testing first. The Workday QA lead stopped being convinced when the framing didn't match his.
- Don't describe the product by what it isn't ("not a replacement for..."). Name what it does.
- Ask for specifics. "Show me the last one" beats "how often do you..."
- Log reactions as reactions. They are not usage until we see the product used.

## After the call

- Run the `feedback-session-notes` skill on the transcript. Save it as `discovery/sessions/YYYY-MM-DD-company.md`.
- Add a summary to `discovery/customer-feedback-log.md`.
- Keep the raw transcript in `private/`, not in the repo.
