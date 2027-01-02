# Running the research without bulk datasets

[Guide](README.md) · [Checks](verify.md) · [Local file manifest](local-data.tsv)

For the current source and compact evidence, use a shallow clone. A full Git clone also downloads older revisions, including an earlier snapshot with bulk data.

```sh
git clone --depth 1 https://github.com/coder13/fto-gods-number.git
```

## What the default checkout checks

- The original [distance-23 verification package](../../lower/proof23/README.md) is retained as one compressed release of about 4 MB. It contains the archived partition records and verifier.
- The existing [32-turn census](../../upper/STATUS.md), the B03 receipt audits and its 3,456 bypass words remain available.
- The [panel checker](../review/check_results.py) replays all four complete corner families and 8,739 older witnesses. It counts the six-run coverage from a [compressed length table](../review/panel/lengths.bin.gz). Each body occupies 11,520 bytes in [manifest order](../review/panel/manifest.json). A byte is the recorded word length, with zero reserved for a missing entry. The length table alone cannot verify that each word solves its position.
- When `docs/review/panel/witnesses.tsv.gz` is present, the same checker verifies its uncompressed digest and replays all 455,252 six-run solutions. The output says which check ran.

## Local data

The [manifest](local-data.tsv) lists 3,683 optional files totalling 744,731,637 bytes. Each line gives SHA-256, byte count and repository-relative path. A “local file” reference in a report links to the corresponding manifest entry. These files include search ledgers, generated trial proofs, bulk witnesses and experimental tables. The manifest describes one historical snapshot. It does not establish mathematical completeness.

If you have a local copy, keep its directory structure. Copy only the inputs required by the experiment into the same relative paths in a clean working tree. The matching paths are ignored by Git. Check a file before use, for example with the full six-run ledger from the repository root.

```sh
python3 -B docs/research/check_data.py . docs/review/panel/witnesses.tsv.gz
python3 -B docs/review/check_results.py
```

To check the entire optional collection, pass its root as the only argument to `check_data.py`. The script reads files in place. It never downloads or writes data.

For fresh computation see [the panel reconstruction](../review/REPRODUCE.md#regenerate-the-search-with-project-dependencies). The smaller [projected index](verify.md#recount-the-two-catalogues-on-one-centre-pair) can be regenerated independently. Many historical scripts refer to a specific local experiment directory. Read the adjacent report before using them.
