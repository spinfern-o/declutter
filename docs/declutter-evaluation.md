# Declutter detection evaluation

| Check | Result | Evidence |
|---|---|---|
| Production backend at 41fbc83 | Pass | The Fly.io deployment succeeded. A kitchen photo produced 12 items and zero shelves. |
| Response validator | Pass on generated fixtures | A valid RGBA PNG passes. Base64 that decodes to non-image bytes fails. Validation of the complete live response is pending. |
| Duplicate regression | Pass on production response replay | Of 12 reported boxes, 11 were retained. The 32.0%-confidence bottle box was removed in favor of the 81.6%-confidence generic box on the same glass (96.04% IoU). The replay used returned coordinates and scores. |
| Held-out accuracy | Pending | Evaluate photos with independently labeled objects and shelves before promotion. |
| iOS cutout rendering and persistence | Blocked | CoreSimulator was unavailable in the execution environment. The existing Release build targets Fly.io. |
| Checkpoint vocabulary | Fails target vocabulary | The published asset matches the inspected 18-class archive. Missing classes are battery and shelf. |

The kitchen photo is a tuning case because it informed the filter. On this photo, the cleaner bottle was correctly localized, but the food processor bowl and silver sink fixture were incorrectly labeled as bottles. Zero shelves is expected in this scene. Use a cabinet with labeled shelf positions to measure shelf recall.

The published [model asset](https://api.github.com/repos/spinfern-o/declutter/releases/tags/model) reports SHA-256 `44f111c8d57831f60300c24d9ef2a4262d9febba39e1e998907b5e6e19ff1dca`. It matches the local archive inspected for class names. Keep the strict deployment gate out of the live workflow until a compatible candidate passes evaluation.

[Baseline Fly.io deployment](https://github.com/spinfern-o/declutter/actions/runs/47915183054)
