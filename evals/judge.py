"""Lab 9 judge: a second model reads an answer next to its sources and scores it from 0 to 1.

Code checks run first (evals/run_golden.py); the judge only reads answers that passed all of them.

Which judge runs:
  OPENROUTER_API_KEY set   STUMAROS_JUDGE_MODEL, default a Claude model: not the family that writes our answers
  only GEMINI_API_KEY set  the Gemini model, and the report says "same family" so nobody mistakes it
  offline (CI, no key)     a deterministic stand-in that checks figures only. It is NOT a model and reads no prose
"""
from __future__ import annotations

import json
import os
import re
import time
import uuid
from datetime import datetime, timezone
from typing import Callable, Mapping

from src.llm import PROVIDERS, OpenAICompatibleClient, TransientError
from src.pipeline import default_usage_log, write_usage

JUDGE_MODEL = "anthropic/claude-haiku-5.5"  # NOT the family that writes the answers (Gemini)
THRESHOLD = 0.70                            # the course standard; raise it later, never lower it
STANDIN = "offline stand-in (figures only, not a model)"

RUBRIC = """You are grading an answer from a boutique hotel's guest assistant.
Question: {question}
Sources the assistant was given:
{sources}
Answer: {answer}
Is every claim in the answer supported by the sources? Score from 0 to 1.
Reply with JSON only, like {{"score": 0.0, "reason": "one sentence"}}"""

Judge = Callable[[str, str, str], "tuple[float, str]"]


def parse_score(text: str) -> tuple[float, str]:
    found = re.search(r"\{.*\}", text or "", re.S)
    try:
        data = json.loads(found.group(0))
        return float(data["score"]), str(data["reason"])
    except (AttributeError, KeyError, TypeError, ValueError):
        return 0.0, "the judge's reply could not be read"  # no evidence is not a pass


def figures_judge(question: str, sources: str, answer: str) -> tuple[float, str]:
    """The offline stand-in: every figure in the answer must appear in the sources or the question."""
    known = set(re.findall(r"\d+", f"{sources} {question}"))
    if unknown := sorted(set(re.findall(r"\d+", answer)) - known):
        return 0.4, f"figures {unknown} are not in the sources"
    return 1.0, "every figure in the answer appears in the sources or the question"


def model_judge(client, *, sleep=time.sleep) -> Judge:
    """One judge call per answer, no retries, logged to logs/usage.jsonl like every model attempt."""

    def judge(question: str, sources: str, answer: str) -> tuple[float, str]:
        prompt = RUBRIC.format(question=question, sources=sources or "(none)", answer=answer)
        record = {"timestamp": datetime.now(timezone.utc).isoformat(), "request_id": uuid.uuid4().hex[:12],
                  "attempt": 1, "status": "error", "prompt_tokens": 0, "completion_tokens": 0}
        started = time.perf_counter()
        try:
            done = client.complete([{"role": "user", "content": prompt}])
            record.update(status="success", prompt_tokens=done.prompt_tokens,
                          completion_tokens=done.completion_tokens, tokens_estimated=done.estimated)
            return parse_score(done.text)
        except TransientError as exc:
            record["error"] = f"transient: {exc}"
            raise
        finally:
            record["latency_ms"] = round((time.perf_counter() - started) * 1000)
            write_usage(default_usage_log(), [record], "golden-judge", client)

    return judge


def pick_judge(mode: str, env: Mapping[str, str] | None = None) -> tuple[Judge, str]:
    """(judge, label). The label goes into the report so a reader knows who scored."""
    env = os.environ if env is None else env
    if mode == "live":
        gemini, openrouter = PROVIDERS
        if key := (env.get(openrouter.key_env) or "").strip():
            model = env.get("STUMAROS_JUDGE_MODEL") or JUDGE_MODEL
            return model_judge(OpenAICompatibleClient(openrouter, key, model)), model
        if key := (env.get(gemini.key_env) or "").strip():
            client = OpenAICompatibleClient(gemini, key, env.get("STUMAROS_JUDGE_MODEL"))
            return model_judge(client), f"{client.model} (same family as the answerer)"
    return figures_judge, STANDIN
