"""Planner must not read files outside the target repo via symlinks."""

import json

from agent_factory.autonomous import suggestion_generator as sg
from agent_factory.autonomous.config import AutonomousConfig


def test_planner_ignores_symlink_escaping_target(tmp_path, monkeypatch):
    repo = tmp_path / "repo"
    repo.mkdir()
    (repo / "real.py").write_text("x = 1\n")
    (tmp_path / "secret.txt").write_text("TOP-SECRET")
    (repo / "leak.py").symlink_to("../secret.txt")
    seen = []
    reply = json.dumps([{"title": "t", "description": "d", "priority": 5,
                         "acceptance_criteria": ["c"], "reasoning": "r"}])
    monkeypatch.setattr(sg, "ollama_complete",
                        lambda prompt, *a, **k: seen.append(prompt) or reply)
    gen = sg.SuggestionGenerator(AutonomousConfig(target_repo=str(repo)))
    assert gen.scan_codebase() == ["real.py"]
    assert gen.analyze_file("leak.py", "maintainability") == []
    assert not any("TOP-SECRET" in p for p in seen)
