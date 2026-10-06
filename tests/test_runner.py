"""Behavioural tests for AutonomousRunner with stubbed worker and LLM."""

from types import SimpleNamespace

import pytest

from agent_factory.autonomous import autonomous_runner as ar
from agent_factory.autonomous.autonomous_runner import AutonomousRunner
from agent_factory.autonomous.config import AutonomousConfig
from agent_factory.autonomous.models import Suggestion, VerdictStatus


class StubWorker:
    def __init__(self):
        self.prompts = []

    def run_task(self, prompt, timeout=300):
        self.prompts.append(prompt)
        return SimpleNamespace(success=True, message="ok", logs="log", files_changed=[])


def make_runner(tmp_path, monkeypatch, verdicts, max_iterations=2):
    config = AutonomousConfig(
        target_repo=str(tmp_path / "repo"),
        history_dir=str(tmp_path / "history"),
        max_iterations=max_iterations,
    )
    (tmp_path / "repo").mkdir(exist_ok=True)
    runner = AutonomousRunner(config)
    runner._worker = StubWorker()
    replies = iter(verdicts)
    monkeypatch.setattr(ar, "ollama_complete", lambda *a, **k: next(replies))
    return runner


def suggestion(**kw):
    return Suggestion(
        title="t", description="d", affected_files=kw.get("files", []),
        acceptance_criteria=["c"],
    )


FAIL = '{"status": "fail", "score": 0.1, "feedback": "missing docstring"}'
PASS = '{"status": "pass", "score": 1.0, "feedback": "ok"}'


def test_retry_prompt_includes_judge_feedback(tmp_path, monkeypatch):
    runner = make_runner(tmp_path, monkeypatch, [FAIL, PASS])
    assert runner.run_suggestion(suggestion()) is True
    first, second = runner._worker.prompts
    assert "missing docstring" not in first
    assert "missing docstring" in second


def test_judge_does_not_read_files_outside_target(tmp_path, monkeypatch):
    secret = tmp_path / "secret.txt"
    secret.write_text("TOP-SECRET")
    seen = []
    runner = make_runner(tmp_path, monkeypatch, [])
    monkeypatch.setattr(
        ar, "ollama_complete", lambda prompt, *a, **k: seen.append(prompt) or PASS
    )
    s = suggestion(files=["../secret.txt", str(secret)])
    verdict = runner.judge_implementation(s, "logs")
    assert verdict.status == VerdictStatus.PASS
    assert "TOP-SECRET" not in seen[0]


def test_run_all_creates_run_so_save_run_works(tmp_path, monkeypatch):
    runner = make_runner(tmp_path, monkeypatch, [PASS])
    calls = []
    run = runner.run_all(
        [suggestion()],
        before_suggestion=lambda i, n, s: calls.append(("before", i, n)),
        after_suggestion=lambda i, n, s, ok: calls.append(("after", i, n, ok)),
    )
    assert run.completed_count == 1
    assert calls == [("before", 0, 1), ("after", 0, 1, True)]
    path = runner.save_run()
    assert path.exists()
    assert runner.list_runs()[0]["completed"] == 1
