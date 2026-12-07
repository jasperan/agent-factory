"""Repo conventions that used to live in prose, enforced mechanically."""

import ast
import inspect
from pathlib import Path

import pydantic

import agent_factory.autonomous as autonomous
from agent_factory.autonomous import models

ROOT = Path(__file__).resolve().parent.parent
CLI_MODULES = {"autonomous_cli", "openhands_cli"}


def test_programmatic_entry_point_exports():
    from agent_factory.autonomous import AutonomousConfig, AutonomousRunner  # noqa: F401

    for name in autonomous.__all__:
        assert hasattr(autonomous, name), f"__all__ lists missing name {name}"


def test_data_structures_are_pydantic_v2_models():
    for name in ("Suggestion", "Verdict", "AutonomousRun"):
        cls = getattr(models, name)
        assert issubclass(cls, pydantic.BaseModel)
        assert "Config" not in vars(cls), f"{name} uses deprecated class-based Config"
    for _, cls in inspect.getmembers(models, inspect.isclass):
        if cls.__module__ == models.__name__ and issubclass(cls, pydantic.BaseModel):
            assert hasattr(cls, "model_fields")  # v2 API


def test_library_does_not_import_cli_entry_points():
    offenders = []
    for path in (ROOT / "agent_factory").rglob("*.py"):
        for node in ast.walk(ast.parse(path.read_text())):
            names = []
            if isinstance(node, ast.Import):
                names = [a.name.split(".")[0] for a in node.names]
            elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
                names = [node.module.split(".")[0]]
            offenders += [f"{path.relative_to(ROOT)}: {n}" for n in names if n in CLI_MODULES]
    assert not offenders, offenders


def test_test_files_are_collectable():
    stray = [
        p.name
        for p in (ROOT / "tests").glob("*.py")
        if p.name not in {"conftest.py", "__init__.py"} and not p.name.startswith("test_")
    ]
    assert not stray, f"not collected by pytest (python_files = test_*.py): {stray}"
