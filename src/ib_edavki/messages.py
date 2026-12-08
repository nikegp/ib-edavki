"""User-facing messages (docs/spec/07-cli-and-outputs.md section 4).

Every message is one line: ``<SEVERITY> [<RULE-ID>] <text>``. Texts are Slovenian.
"""
from __future__ import annotations

from dataclasses import dataclass, field

INCOMPLETE = "NEPOPOLNO"
ERROR = "NAPAKA"
WARNING = "OPOZORILO"
ORDER = {ERROR: 0, INCOMPLETE: 1, WARNING: 2}


class InputError(Exception):
    """Unusable input or configuration; stops the run (exit code 2)."""

    def __init__(self, code: str, text: str):
        super().__init__(text)
        self.code = code
        self.text = text


class NetworkError(Exception):
    """Exchange rates or reference data could not be obtained (exit code 3)."""

    def __init__(self, code: str, text: str):
        super().__init__(text)
        self.code = code
        self.text = text


@dataclass(frozen=True)
class Message:
    severity: str
    code: str
    text: str

    def line(self) -> str:
        return f"{self.severity} [{self.code}] {self.text}"


@dataclass
class Messages:
    items: list[Message] = field(default_factory=list)

    def add(self, severity: str, code: str, text: str):
        m = Message(severity, code, text)
        if m not in self.items:
            self.items.append(m)

    def warn(self, code: str, text: str):
        self.add(WARNING, code, text)

    def incomplete(self, code: str, text: str):
        self.add(INCOMPLETE, code, text)

    def error(self, code: str, text: str):
        self.add(ERROR, code, text)

    @property
    def has_incomplete(self) -> bool:
        return any(m.severity == INCOMPLETE for m in self.items)

    def sorted(self) -> list[Message]:
        return sorted(self.items, key=lambda m: (ORDER[m.severity], m.code, m.text))

    def lines(self) -> list[str]:
        return [m.line() for m in self.sorted()]
