# What we learned
- Evals are hard
  - Finding: Users questioned how we know we can trust the judge and how we know an agent is covered by the generated evals
  - Learning: We need a way to calibrate the judge and _prove_ that judge is reliable
- Teams are testing evals by hand or not at all
  - Finding: 
  - Learning: Expected users to understand and implement connecting traces and recursive improvement loops is _way_ too much to expect. We need to start at a simple implementation that is easy to implement and understand
- Users want us to decide what to measure
  - Finding: Most users do not know what to test, what good looks like, or how to tell an agent is ready to ship
  - Learning: Users want a highly opinionated platform to tell them what to measure

# v2 - Rubric and trust built in
- Main JTBD:
  - Validator - The tester who answers "did the agnet do the right thing?" Not an AI expert

- Goals for this first iteration
1. A first-time, non-expert user can create a rubric and reach a "trusted" or "not yet trusted" verdict on it in one sitting. [ASSUMPTION: the target is under 2 hours including labeling. Not backed by any session.]
2. The product shows measured agreement between the judge and the user, corrected for chance (Cohen's κ, shown in plain words), not a claim of accuracy.
3. Work from the data people actually have, with traces as the best case and not a requirement.
4. Cut routine manual checking to a short list of cases that need a human.


