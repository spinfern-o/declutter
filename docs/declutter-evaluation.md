# Declutter detection evaluation

| Check | Result | Evidence |
|---|---|---|
| Production backend at 41fbc83 | Pass | The Fly.io deployment succeeded. A kitchen photo produced 12 items and zero shelves. |
| Response validator | Pass on fixtures and local real inference | Generated RGBA PNG passes. Corrupt input fails. Complete local FastAPI responses for the kitchen photo and 10 legacy photos passed, including PNG decoding. |
| Duplicate regression | Pass on production response replay | Of 12 reported boxes, 11 were retained. The 32.0%-confidence bottle box was removed in favor of the 81.6%-confidence generic box on the same glass (96.04% IoU). The replay used returned coordinates and scores. |
| Held-out accuracy | Pending | The legacy archive lacks shelf and battery labels and has photos reused across dataset versions. |
| iOS cutout rendering and persistence | Blocked | CoreSimulator was unavailable in the execution environment. The existing Release build targets Fly.io. |
| Checkpoint vocabulary | Fails target vocabulary | The published asset matches the inspected 18-class archive. Missing classes are battery and shelf. |

The kitchen photo is a tuning case because it informed the filter. On this photo, the cleaner bottle was correctly localized, but the food processor bowl and silver sink fixture were incorrectly labeled as bottles. Zero shelves is expected in this scene. Use a cabinet with labeled shelf positions to measure shelf recall.

The published [model asset](https://api.github.com/repos/spinfern-o/declutter/releases/tags/model) reports SHA-256 `44f111c8d57831f60300c24d9ef2a4262d9febba39e1e998907b5e6e19ff1dca`. It matches the local archive inspected for class names. Keep the strict deployment gate out of the live workflow until a compatible candidate passes evaluation.

[Baseline Fly.io deployment](https://github.com/spinfern-o/declutter/actions/runs/47915183054)


## Local inference and regression comparison

The same published checkpoint was used with the original and candidate item filters. Real multipart requests ran through FastAPI on macOS CPU. Every response passed the box, confidence, and PNG checks. The kitchen case returned 12 items and then 11. Only the duplicate glass prediction was removed.

The v6 archive contains 512 train, 12 validation, and 10 test photos. Six of the 10 test photo source names also occur in the older v1 training export. Treat these scores as retrospective checks. The counts below use one-to-one matching at IoU ≥ 0.50. These photos contain 156 annotated items and no annotated shelves or batteries.

| Metric | Original | Candidate |
|---|---:|---:|
| Correct label with matched box | 26 | 26 |
| Matched box with wrong label | 14 | 14 |
| Missed annotated items | 116 | 116 |
| Duplicate predictions | 3 | 3 |
| Other unmatched predictions | 26 | 26 |

The suite passed 16 checks and failed the existing exact-vocabulary test. Running the checkpoint preflight on the inspected asset also reported missing battery and shelf. The malformed-image API case passes locally after isolating Pillow's opener from Ultralytics' fallback. The vocabulary preflight exists as a CLI and has not been added to the production workflow while the current asset fails it.

Run the checkpoint preflight from the backend directory with `python -m train.check_model_classes`. To score a new fixture set, use `python -m train.evaluate_detections truth.json responses`. The truth file maps photo IDs to arrays of records with class labels and normalized `[x, y, width, height]` boxes. The response directory holds one raw Detect JSON per photo using its ID as the file stem. Keep fixtures private and freeze the held-out IDs before candidate selection.
