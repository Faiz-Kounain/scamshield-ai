# Screenshot provenance · v1.1.0

All six PNGs came from a local headless Chromium session driven by Playwright against application revision `2bf0527bf31b6c1a07322f23b2af0a54d48bc979`. The compiled frontend and FastAPI used one loopback origin. The dashboard was rebuilt from the two approved demo batches with rules-v6. The checker used only the built-in fictional bank alert. The architecture and pipeline are screenshots of rendered components.

| File | Visible state | Pixels |
| --- | --- | --- |
| [checker.png](checker.png) | Home page before entry | 1440 × 960 |
| [result.png](result.png) | Bank alert with inline evidence and guidance | 596 × 1098 |
| [analytics.png](analytics.png) | All batches and bands, charts and totals | 1216 × 1512 |
| [pipeline.png](pipeline.png) | Global totals with all three stages expanded | 1216 × 424 |
| [architecture.png](architecture.png) | Both lanes in How it works | 1216 × 526 |
| [mobile.png](mobile.png) | Narrow checker before entry | 390 × 844 |

Capture used a fresh browser context, default application styles and reduced motion. Desktop used a 1,440-pixel viewport width. The mobile capture used a 390 × 844 viewport. Element captures frame the result, dashboard, pipeline and diagram. Review included visual inspection and PNG chunk and checksum checks. The files contain no EXIF, timestamp or text chunks.

Retain the [MIT notice](../../LICENSE). Check the underlying radar illustration, branding, dependencies and screenshot rights with the owner before publication. The [earlier rights review](../07-publication-review.md) concerns the prior version. Use the [current publication checklist](../release-notes.md#publication-review) for these assets.

## Asset inventory

The [design record](../13-product-redesign.md) describes the locally converted, AI-generated [radar illustration](../../web/src/radar.webp). Its SHA-256 matches the recorded source. The header mark and [icons](../../web/src/components/Icon.tsx) are application vectors. The captures use system fonts. The sample text is fictional and the charts contain aggregates only. No browser chrome, editor panels or private accounts appear.
