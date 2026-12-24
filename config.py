
"""Central project configuration and filesystem paths."""

from pathlib import Path


# Resolve the project root from this file, not from the
# terminal's current working directory.
PROJECT_ROOT = Path(__file__).resolve().parent

CREDENTIALS_FILE = PROJECT_ROOT / "credentials.txt"
BUILD_DIRECTORY = PROJECT_ROOT / "build_workspace"
SCENARIO_FILE = PROJECT_ROOT / "scenario" / "compose.yaml"
