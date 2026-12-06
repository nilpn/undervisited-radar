"""Run all twelve named practice snapshots in isolated local directories."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from scorer import score


def run(kit):
    root = Path(__file__).resolve().parent
    scores = []
    with tempfile.TemporaryDirectory(prefix=".radar-", dir=root) as temporary:
        inputs = Path(temporary) / "input"
        outputs = Path(temporary) / "output"
        inputs.mkdir()
        for number in range(1, 13):
            name = f"p{number:02}"
            shutil.copyfile(kit / "examples/input" / f"{name}.in", inputs / f"{name}.in")
        result = subprocess.run(
            [sys.executable, str(root / "main.py"), str(inputs), str(outputs)],
            capture_output=True, text=True, check=True,
        )
        assert not result.stdout and not result.stderr, "main.py must be silent"
        for number in range(1, 13):
            name = f"p{number:02}"
            snapshot = json.loads((inputs / f"{name}.in").read_text())
            prediction = json.loads((outputs / f"{name}.out").read_text())
            reference = json.loads((kit / "examples/reference" / f"{name}.out").read_text())
            value = score(snapshot, prediction, reference)
            scores.append(value)
            print(f"{name}: {value:.6f}  picks={len(prediction['ranked'])}")
    for bar in (0.2, 0.4, 0.6):
        print(f"Pass {bar:.1f}: {sum(value >= bar for value in scores)}/12")
    return scores


if __name__ == "__main__":
    run(Path(sys.argv[1]))
