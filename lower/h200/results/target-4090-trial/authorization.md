# 4090 retry authorization and evidence

The automatic approval review rejected the earlier retry because the recorded upload authorization covered an A40. No pod was created by that rejected attempt. The user was then asked directly whether to approve uploading the corrected CUDA source, runner, puzzle tables and 64-target task data to one temporary Secure RTX 4090 at $0.89/hour within the cumulative $0.30 and 15-minute limit, with automatic expiry and verified deletion. The user replied “Approve this 4090 upload and retry”.

The subsequent retry is recorded in `fto-trial-4c0485a43bb0afd9/receipt.json`. The pod was deleted and independently absent from the provider inventory. The earlier failed compile is recorded in `failure.json` and `fto-trial-86a9c4d465215624/receipt.json`. Billing queries for both IDs returned no records at the time of review; cost estimates are not final billed amounts.
