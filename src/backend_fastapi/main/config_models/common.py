from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class CommonConfig:
    base_dir: Path
    """The project root directory that contains the `'src/'` direcrory
    as a direct subdirectory"""
