"""Presence core – pure Python, no Home Assistant imports (testable on its own)."""

from .classify import classify
from .engine import Engine
from .model import Kind, Person, Result, Setup, Signal, Timings

__all__ = ["Engine", "Kind", "Person", "Result", "Setup", "Signal", "Timings", "classify"]
