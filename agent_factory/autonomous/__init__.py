"""
Autonomous Code Improvement System

This module provides autonomous code improvement capabilities using a
Planner → Worker → Judge pipeline powered by local Ollama models via OpenHands SDK.
"""

from .autonomous_runner import AutonomousRunner
from .config import AutonomousConfig
from .models import (
    AutonomousRun,
    RunStatus,
    Suggestion,
    SuggestionCategory,
    SuggestionStatus,
    Verdict,
    VerdictStatus,
)
from .suggestion_generator import SuggestionGenerator

__all__ = [
    # Models
    "Suggestion",
    "SuggestionStatus",
    "SuggestionCategory",
    "Verdict",
    "VerdictStatus",
    "AutonomousRun",
    "RunStatus",
    # Config
    "AutonomousConfig",
    # Core
    "SuggestionGenerator",
    "AutonomousRunner",
]
