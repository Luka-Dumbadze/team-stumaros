# StumarOS · Proof that the gate blocks

**Golden set:** `evals/golden.yaml` at commit `[PHASE 2: short SHA]` · 10 items · factual 3, reasoning 2, edge 2, refusal 2, format 1
**Judge model:** `anthropic/claude-haiku-5.5` when `OPENROUTER_API_KEY` is set; CI has no key secret, so it runs the offline stand-in (figures only) · **Answering model:** `gemini-3.8-flash` live, the mock client in CI

## The green run

Pull request `#[PHASE 2]` · run link `[PHASE 2]` · last line of the gate step:

```
[PHASE 2]
```

## The red run

Branch `[PHASE 2]` · one line in `src/llm.py::build_messages`:

```diff
-        "policy_sections": [{"id": s["id"], "text": s["text"]} for s in sections],
+        "policy_sections": [],
```

Pull request `#[PHASE 2]` (closed, not merged) · run link `[PHASE 2]` · the lines that failed:

```
[PHASE 2]
```

The exact text GitHub showed on the merge button: `[PHASE 2]`

## What the red run taught us

[LUKA: two or three sentences. Which question caught the change, was it the one you expected, and did one you thought strong pass anyway?]

## One failure the code checks could not see

None yet: every failure so far was caught by a code check. The kind only a judge would catch here is a claim with no number added to an otherwise correct, cited answer, for example "late check-out is free for returning guests".
