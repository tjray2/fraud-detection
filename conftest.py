import sys
from pathlib import Path

# Let tests import modules from src/ (e.g. `from risk_rules import ...`).
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
