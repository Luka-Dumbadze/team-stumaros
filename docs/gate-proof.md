# StumarOS · Proof that the gate blocks

**Golden set:** `evals/golden.yaml` at commit `811ae14` · 10 items · factual 3, reasoning 2, edge 2, refusal 2, format 1
**Judge model:** `anthropic/claude-haiku-5.5` when `OPENROUTER_API_KEY` is set; CI has no key secret, so it runs the offline stand-in (figures only) · **Answering model:** `gemini-3.8-flash` live, the mock client in CI

## The green run

Pull request [#16](https://github.com/Luka-Dumbadze/team-stumaros/pull/16) · run link https://github.com/Luka-Dumbadze/team-stumaros/actions/runs/49140552335 · last line of the gate step:

```
9/10 passed · pass rate 0.90 · threshold 0.7 · gate PASS · offline (mock)
```

## The red run

Branch `throwaway/no-guide-in-prompt` (deleted) · one line in `src/llm.py::build_messages`:

```diff
-        "policy_sections": [{"id": s["id"], "text": s["text"]} for s in sections],
+        "policy_sections": [],
```

Pull request [#17](https://github.com/Luka-Dumbadze/team-stumaros/pull/17) (closed, not merged) · run link https://github.com/Luka-Dumbadze/team-stumaros/actions/runs/49140643375 · failed step `golden set gate`: g1, g2, g4, g6, g7, g8 and g10 failed; g3, g5 and g9 passed. The full FAIL lines are in [`audit.md`](audit.md) A1.

```
3/10 passed · pass rate 0.30 · threshold 0.7 · gate FAIL · offline (mock)
```

While the pull request was open, GitHub reported its merge state as `BLOCKED`.

## What the red run taught us

Emptying `policy_sections` broke 7 of 10 cases (`g1`, `g2`, `g4`, `g6`, `g7`, `g8`, `g10`), dropping the pass rate from `0.90` to `0.30` and blocking PR #17. As expected, every factual, reasoning, and format question that depended on hotel rules failed (`g6` late checkout, `g10` pool hours). The interesting result was that `g3`, `g5`, and `g9` still passed with no guide context at all, because missing-room clarification and ungrounded refusals do not rely on policy text—proving that a blind refusal fallback can hide missing context unless the gate tests real guide answers.

## One failure the code checks could not see

None yet: every failure so far was caught by a code check. The kind only a judge would catch here is a claim with no number added to an otherwise correct, cited answer, for example "late check-out is free for returning guests".
