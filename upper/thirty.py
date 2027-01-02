"""Make a disposable probe for a 30-turn pilot, or replay its output independently."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from pathlib import Path
from shutil import copyfile

HERE = Path(__file__).resolve().parent


def prepare(dest):
    """Compile in a separate directory so the original probe remains untouched."""
    dest.mkdir()
    (dest / "results").mkdir()
    copyfile(HERE / "results/targets.txt", dest / "results/targets.txt")
    for src in [*HERE.glob("*.rs"), HERE / "Cargo.toml", HERE / "Cargo.lock"]:
        copyfile(src, dest / src.name)
    source = (HERE / "probe31.rs").read_text()

    def edit(old, new):
        nonlocal source
        assert source.count(old) == 1, old
        source = source.replace(old, new)

    edit("(31, 11, usize::MAX)", """(30,
         std::env::var("DEPTH").unwrap().parse::<u8>().unwrap(),
         std::env::var("LIMIT").unwrap().parse::<usize>().unwrap())""")
    # The optional first pass exports keys instead of looking up any words.
    edit("    offsets: Vec<u32>,", """    offsets: Vec<u32>,
    keys: std::cell::RefCell<std::collections::BTreeSet<usize>>,""")
    edit("            let start = self.offsets[key]", """            if self.data.is_empty() {
                self.keys.borrow_mut().insert(key);
                continue;
            }
            let start = self.offsets[key]""")
    edit("    let data = fs::read(&args[2]).unwrap();", """    let (data, offsets) = if args[2] == "--keys" {
        (Vec::new(), Vec::new())
    } else {
    let data = fs::read(&args[2]).unwrap();""")
    edit("    let s = space();", """    (data, offsets)
    };
    let s = space();""")
    edit("        offsets,", """        offsets,
        keys: Default::default(),""")
    edit("        if !hit {", """        if !hit && !a.data.is_empty() {""")
    edit("    out.flush().unwrap();", """    if a.data.is_empty() {
        for k in a.keys.borrow().iter() { writeln!(out, "{k}").unwrap(); }
    }
    out.flush().unwrap();""")
    (dest / "probe31.rs").write_text(source)


def verify(starts, files, remaining, merged):
    from convert import faces, project, record
    # Independent ordered start digests from results/words.log (Lean unpacking).
    expected = [
        (100540, "eabd02d585940c60128fd164dc719a78ce6f0842d5da10c67e11b91d58699e0b"),
        (56714, "b11bbb9231dd82c9a4007f29992a823a1febd7c85ed59d644b07bc0bbf208962"),
    ]
    pending = {}
    with starts.open() as stream:
        for n, digest in expected:
            h = sha256()
            for _ in range(n):
                raw = next(stream).split()[0]
                native = project(list(map(int, raw)))
                h.update(native)
                pending[raw] = native
            assert h.hexdigest() == digest
            print("native starts", n, digest)
        assert not stream.read()
    assert len(set(pending.values())) == len(pending) == 157254
    allowed = set(faces) | {f + "'" for f in faces}
    ordered = dict.fromkeys(pending)
    lengths = Counter()
    for path in files:
        data = path.read_bytes()
        lines = data.decode().splitlines()
        for line in lines:
            raw, turns = line.split("\t")
            assert set(turns.split()) <= allowed
            state, moves, _ = record(line)
            assert 0 < len(moves) <= 30
            assert pending.pop(raw) == state.to_bytes(60, "little")
            lengths[len(moves)] += 1
            ordered[raw] = line
        print(path.name, len(lines), "sha256", sha256(data).hexdigest())
    print("verified", sum(lengths.values()), "lengths", sorted(lengths.items()), "missing", len(pending))
    if merged is not None:
        assert not pending
        merged.write_text("".join(line + "\n" for line in ordered.values()))
        print(merged.name, "sha256", sha256(merged.read_bytes()).hexdigest())
    if remaining is not None:
        with remaining.open("w") as stream:
            for raw in pending:
                print(raw, file=stream)
    else:
        assert not pending, "incomplete run, pass --remaining FILE to save unresolved starts"


if __name__ == "__main__":
    assert __debug__
    p = ArgumentParser(description=__doc__)
    commands = p.add_subparsers(required=True, dest="command")
    commands.add_parser("prepare").add_argument("dest", type=Path)
    check = commands.add_parser("verify")
    check.add_argument("starts", type=Path)
    check.add_argument("files", nargs="+", type=Path)
    mode = check.add_mutually_exclusive_group()
    mode.add_argument("--remaining", type=Path)
    mode.add_argument("--merged", type=Path)
    a = p.parse_args()
    if a.command == "prepare":
        prepare(a.dest)
    else:
        verify(a.starts, a.files, a.remaining, a.merged)
