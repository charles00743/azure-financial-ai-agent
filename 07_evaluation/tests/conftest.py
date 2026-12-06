import sys
from pathlib import Path


# Configure project import paths
PROJECT_ROOT = Path(__file__).resolve().parents[2]

MODULE_DIRECTORIES = [
    "02_agent_development",
    "05_api_deployment",
    "07_evaluation",
]

for directory in MODULE_DIRECTORIES:

    module_path = str(PROJECT_ROOT / directory)

    if module_path not in sys.path:
        sys.path.insert(0, module_path)