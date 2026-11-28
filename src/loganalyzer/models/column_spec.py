"""Description of a table column derived from log content."""
from dataclasses import dataclass
from typing import Optional

ROLE_TIME = "time"
ROLE_LEVEL = "level"
ROLE_LOGGER = "logger"
ROLE_MESSAGE = "message"

ROLE_ORDER = (ROLE_TIME, ROLE_LEVEL, ROLE_LOGGER, ROLE_MESSAGE)

ROLE_TITLES = {
    ROLE_TIME: "Time",
    ROLE_LEVEL: "Level",
    ROLE_LOGGER: "Logger",
    ROLE_MESSAGE: "Message",
}


@dataclass(frozen=True)
class ColumnSpec:
    """One table column: which record key it shows and how to render it."""

    key: str                       # source key in the record dictionary
    title: str                     # column heading
    role: Optional[str] = None     # semantic role (time/level/logger/message)
    kind: str = "text"             # informational: text/number/bool/object/array
    width: int = 160               # preferred width in pixels
    stretch: bool = False          # whether the column may take extra width