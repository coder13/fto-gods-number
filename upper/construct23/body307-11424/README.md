# Fixed-body row 307

`total-11424.tsv` is a frozen native witness bank. All 11,424 words
passed native replay. A deterministic sample of 64 also passed geometric
replay. One named prior word adds a corner outside the bank. The checked
body has trivial stabilizer in the 576-action inventory, and no other
indexed row has an equivalent body. This leaves 95 corners without a
receipt in the named union. The result is fixed-frame and conditional on
the native corner enumeration.

Run `python3 upper/construct23/audit_body307.py --bank
upper/construct23/body307-11424/total-11424.tsv --out /private/tmp/fto-body307-audit`
from the repository root. The separate indexed-gap audit supplies 115
kernel-checked receipts. The full bank has not been kernel-checked.
