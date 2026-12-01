"""Create a fresh curator packet outside this checkout."""
import argparse
from pathlib import Path
import shutil

HERE = Path(__file__).resolve().parent


def prepare(arm, destination, repeat=False):
    destination = destination.resolve()
    if destination.is_relative_to(HERE.parents[2]):
        raise ValueError("Choose a fresh scratch directory outside the checkout.")
    destination.mkdir(parents=True, exist_ok=False)
    for name in ("desk.py", "notes.md"):
        shutil.copyfile(HERE / "source" / name, destination / name)
    if repeat:
        notes = destination / "notes.md"
        lines = notes.read_text(encoding="utf-8").splitlines()
        second = next(i for i, line in enumerate(lines) if line.startswith("- **N02**"))
        target = next(i for i, line in enumerate(lines) if line.startswith("- **N08**"))
        lines[second], lines[target] = lines[target], lines[second]
        notes.write_text("\n".join(lines) + "\n", encoding="utf-8")
    shared = (HERE / "brief.md").read_text(encoding="utf-8").rstrip()
    form = (HERE / f"format-{arm}.md").read_text(encoding="utf-8")
    (destination / "brief.md").write_text(shared + "\n\n" + form, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("arm", choices=("a", "b"))
    parser.add_argument("destination", type=Path)
    parser.add_argument("--repeat", action="store_true", help="swap N02 and N08 for the matched repeat")
    args = parser.parse_args()
    prepare(args.arm, args.destination, args.repeat)
