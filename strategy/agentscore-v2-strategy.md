# AgentScore Strategy

- Data for evaluation can be ingested in any format:
  - Traces are ideal, but we can do Tosca, screenshots, an Excel, markdown, or JSONL file
- Main point for first iteration is creation and running of a _trusted_ rubric
  - Users _must_ be able to trust that their rubric is accurate and reflects their judgement
  - Judge calibration is key
- Main value: walk the user through a rubric creation, allow that rubric to be used for evaluation, and provide an opinionated score of how well that rubric worked for evaluation

## Rubric creation
- _Somehow_ get a list of inputs from the user:
  - Observe their screen
  - Upload CSV, JSONL, or MD file
  - Tosca test
  - Traces
- Does the user have a list of outputs?
  - If yes --> create golden 
  - If no, what can we infer from the output?
    - How do we capture the output?

## Evaluation/Testing
- Deterministic assertions on 100% of runs
- LLM judge on 5 - 10% ? stratified sample
- Human review on all escalations plus a weekly golden-set replay to ensure agreement with LLM judge
- 

### What can we infer without traces?
- Input
- Output
- Tool calls?
- What else?