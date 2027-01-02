# Imported free-body certificate

The coordinator supplied the `0198465b32a7` edge-fiber body ledger.
Its compressed SHA-256 is `cd64f969a9a7de81066d480f7a92297d0452c2a78905d6bed16827a35b8569bf`.
The source ledger was independently replayed in both models. A new Lean source
was generated from that ledger and kernel-checked. The uncompressed ledger hash
matches the coordinator's `b318d024e2de1e2621d44c79b5ac2f49fab69a80612785a13616f38c02cedb01`.

The certificate covers 11,520 fixed-body corner rows. The body has 576 images
and stabilizer 1 under the paired body action. The inventory audit found no
matching orbit among the named complete, seam and frozen indexed bodies. It
does not reconcile historical partial coverage or establish global novelty.

From `lean/` after building the project, check the ledger and regenerated proof
with

```sh
lake env python3 -B ../upper/construct23/external_family.py --check \
  ../upper/construct23/body_pilot/neighbor-wave196/bundle
```

The inventory comparison can be repeated from the repository root with

```sh
python3 -B upper/construct23/body_pilot/audit_external_body.py \
  upper/construct23/body_pilot/neighbor-wave196/bundle free019846
```
