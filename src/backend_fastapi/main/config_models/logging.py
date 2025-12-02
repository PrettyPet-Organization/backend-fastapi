from dataclasses import dataclass
from pathlib import Path
from typing import Any


@dataclass(frozen=True, slots=True)
class LoggingConfig:
    logs_dir: Path
    dict_config: dict[str, Any]
