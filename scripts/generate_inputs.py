import argparse
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("--dir", type=Path, default=Path("inputs"))
args = parser.parse_args()
args.dir.mkdir(parents=True, exist_ok=True)
for name, content in {
    "arithmetic_small.txt": "3000 3\n",
    "arithmetic_medium.txt": "15000 30\n",
    "arithmetic_large.txt": "60000 100\n",
    "branching.txt": "5\n",
}.items():
    (args.dir / name).write_text(content)
