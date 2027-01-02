# Corrected conditional overlap with B-centre grouping

The overlap adapter previously combined different B-centre rows.
This made the reported overlap depend on the sample size and could
lose previously matched blocks. The corrected adapter partitions
by B-centre row before running the original conditional scan.

| Matched source tokens per list | Overlap with 29,988 mixed blocks | Remaining |
|---|---:|---:|
| 1,024 | 906 | 29,082 |
| 16,369 | 910 | 29,078 |

The larger sample contains every smaller sample token at stride 16.
The set comparison found zero lost matches and four new ones.
The earlier figures of 900 and 882 are superseded.

[Small overlap](results/family-wave/mixed-aligned/overlap.tsv) ·
[Expanded overlap](results/family-wave/mixed-expanded/overlap.tsv)

These counts apply only to the selected four lists. They do not deduct
overlap with the complete historical search. The 29,988 mixed blocks
passed the existing native audit. No GPU rental was started.
