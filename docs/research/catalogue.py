"""Index tracked reports. Use --check to detect stale listings and broken local links."""
import argparse
from collections import defaultdict
from pathlib import Path
import re
import subprocess
from urllib.parse import quote, unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
OUTPUT = Path("docs/research/catalogue.md")


def section(path):
    name = path.name.lower()
    key = path.as_posix()
    for prefix, title in [
        ("docs/research/", "Orientation and decisions"),
        ("docs/review/", "Independent review and follow-ups"),
        ("docs/road-to-23/", "Search history and timing"),
        ("docs/research-evidence/", "Benchmark snapshots and research notes"),
        ("docs/history/", "Original proposals"),
        ("lower/proof23/", "Proof of distance 23"),
        ("lower/candidates/", "Candidate selection and pilot searches"),
        ("lower/h200/center-fibers-audit/", "Centre fibres, boundary decisions and bypasses"),
        ("lower/h200/repeated_edge/", "Repeated edges and overlap"),
        ("lower/h200/overnight-guided-two-run/", "Two-run coverage and uniform transfers"),
        ("lower/h200/results/", "Recorded experiments and replay notes"),
        ("upper/construct23/body_pilot/", "Corner coverage pilots"),
        ("upper/construct23/", "Constructions for 23"),
        ("upper/", "Upper bounds and shorter catalogues"),
    ]:
        if key.startswith(prefix):
            return title
    if key.startswith("lower/"):
        if name.startswith("family"):
            return "Checkerboard families and shared endings"
        if name.startswith("six"):
            return "Six-axis and six-run constructions"
        if name.startswith("global"):
            if any(x in name for x in ("capacity", "ceiling", "budget", "bound", "veto")):
                return "Global search · counting restrictions"
            if any(x in name for x in ("palette", "fibre", "fiber", "center", "stripe", "slice")):
                return "Global search · centres and slices"
            return "Global search · joins, routes and transfers"
        return "Lower bounds, models and native search"
    if key.startswith("docs/") or key.startswith("native/"):
        return "Implementation guides and earlier workflows"
    return "Orientation and decisions"


def render(paths):
    sections = defaultdict(list)
    for path in paths:
        if path == OUTPUT:
            continue
        content = (ROOT / path).read_text()
        match = re.search(r"^# +(.+)", content, re.MULTILINE)
        title = match.group(1) if match else path.stem
        title = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", title).replace("[", "(").replace("]", ")")
        sections[section(path)].append((title, path.as_posix()))
    lines = ["# Research catalogue", "",
             "[Start here](README.md) · [Decisions](experiments.md) · [Open work](open.md) · [Replay](verify.md)", "",
             "This index lists the tracked Markdown reports, including historical checkpoints. "
             "Search by title or filename. The decision register records which conclusions still hold.", "",
             "Regenerate with `python3 docs/research/catalogue.py` after staging reports.", ""]
    groups = sorted(sections, key=lambda name: (name != "Orientation and decisions", name))
    for i, name in enumerate(groups, 1):
        lines.append(f"- [{name}](#topic-{i}) ({len(sections[name])})")
    for i, name in enumerate(groups, 1):
        lines.extend(["", f'<a id="topic-{i}"></a>', "", f"## {name}", ""])
        for title, key in sorted(sections[name], key=lambda item: item[1].lower()):
            lines.append(f"- [{title}](../../{quote(key)}) · `{key}`")
    return "\n".join(lines) + "\n"


def check_links(paths, tracked):
    # Resolve relative file links against the tracked tree, even with ignored data present.
    targets = set(tracked)
    for path in tracked:
        targets.update(path.parents)
    errors = []
    for path in paths:
        content = (ROOT / path).read_text()
        content = re.sub(r"^```.*?^```", "", content, flags=re.MULTILINE | re.DOTALL)
        for link in re.findall(r"\]\(([^)\s]+)\)", content):
            url = urlsplit(link)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (ROOT / path.parent / unquote(url.path)).resolve()
            if not target.is_relative_to(ROOT) or target.relative_to(ROOT) not in targets:
                errors.append(f"{path} -> {link}")
    return errors


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
    tracked = [Path(p) for p in files.decode().split("\0") if p]
    paths = [p for p in tracked if p.suffix.lower() == ".md"]
    index = render(paths)
    if args.check:
        errors = check_links(paths, tracked)
        if (ROOT / OUTPUT).read_text() != index:
            errors.insert(0, "Regenerate the research catalogue.")
        if errors:
            raise SystemExit("\n".join(errors))
        print(f"Checked the catalogue and local Markdown file links in {len(paths)} files.")
    else:
        (ROOT / OUTPUT).write_text(index)
