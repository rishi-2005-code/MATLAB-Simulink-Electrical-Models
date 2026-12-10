"""Small declarative representation of a continuous-time electrical model (SI)."""
from dataclasses import dataclass


@dataclass
class Model:
    key: str
    title: str
    group: str
    note: str
    params: dict
    states: dict
    signals: dict
    rates: dict
    outputs: tuple
    stop: float
    step: float
