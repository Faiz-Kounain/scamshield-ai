# Local HTTP API · v1.1.0

The [FastAPI application](../scamshield/api/main.py) serves the compiled checker at `/` and the dashboard at `/analytics`. Build before starting the server. The [setup guide](../README.md#run-locally-on-windows) binds only to loopback. These examples use PowerShell and fictional data.

## POST /api/analyze

Send UTF-8 JSON with `Content-Type: application/json`. The only accepted property is `text`, a string containing 1–2,000 Unicode code points after trimming. Maximum body size is 32 KiB including JSON syntax. Use a visible letter, number, punctuation mark or symbol. Duplicate keys produce 400. Extra fields and invisible-only requests produce 422. [Decoder](../scamshield/core/inputs.py) · [Transport](../scamshield/api/input.py)

```powershell
$body = @{ text = 'Your account will be frozen. Please share your OTP with support to restore access.' } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/api/analyze -ContentType application/json -Body $body
```

The built-in **Bank alert** produced this HTTP 200 body in the local candidate build.

```json
{
  "verificationStep": "Keep the code private. Open the official app independently or, for banking, call the number on your bank card.",
  "uncertainty": "The sender's identity is unverified.",
  "band": "High concern",
  "summary": "The request for a private code could let someone else confirm a sign-in or transaction.",
  "cues": [
    {
      "id": "otp_disclosure",
      "excerpt": "otp",
      "reason": "The message asks you to disclose a one-time code."
    },
    {
      "id": "frozen",
      "excerpt": "frozen",
      "reason": "The message mentions a freeze."
    }
  ],
  "rulesVersion": "rules-v6",
  "reporting": {
    "financialLoss": "Lost money to fraud in India? Call 1930 immediately, then file a complaint on the National Cyber Crime Reporting Portal.",
    "cybercrime": "Report financial loss or other cybercrime through the National Cyber Crime Reporting Portal.",
    "complaintUrl": "https://www.cybercrime.gov.in/",
    "attempt": "For a suspected fraud call, SMS or WhatsApp message in the last 30 days, use Chakshu on Sanchar Saathi.",
    "attemptUrl": "https://www.sancharsaathi.gov.in/"
  }
}
```

| Field | Meaning |
| --- | --- |
| `band` | High concern, Verify first or Insufficient context. |
| `summary` | Short reviewed explanation for rules-v6. |
| `cues` | Array of reviewed IDs, short masked excerpts and reasons. A High requires evidence. The list can be empty when context is missing. |
| `verificationStep` and `uncertainty` | Independent action and limits of the inference. |
| `rulesVersion` | Detector version. The current backend emits `rules-v6`. |
| `reporting` | Reviewed India reporting text and destinations. The user chooses whether to leave the page. |

The [client validator](../web/src/analysis.ts) checks the response before rendering. Treat every excerpt as untrusted plain text. The checker has no confidence field, attachment support or link-fetch operation.

| HTTP status | Response condition |
| --- | --- |
| 400 | Malformed JSON, duplicate keys or invalid length header |
| 413 | Body exceeds 32 KiB |
| 415 | Unsupported media type |
| 422 | Unacceptable shape or text |
| 429 | Rolling peer limit reached. Respect `Retry-After` in seconds. |
| 500 | Fixed analysis failure |

Errors use a fixed `detail` field. The normal in-process policy permits 30 attempts per peer in 60 seconds. The limiter runs before body validation. Separate workers have independent state. Analysis responses use `Cache-Control: no-store`. [Privacy boundaries](privacy.md)

## GET /analytics.json

```powershell
$demo = Invoke-RestMethod http://127.0.0.1:8000/analytics.json
$demo | Select-Object synthetic, schema_version, rules_version, classifier_mode, production_ready
$demo.selections | Select-Object batch, band, accepted, distinct, new, repeats
```

HTTP 200 returns a synthetic schema `"2"` snapshot with version metadata, ordered batches, global intake and 12 selections. The API requires the production rules adapter, intake and the expected two demo batches. The [dashboard](../web/src/analytics.ts) checks rules-v6 and the aggregate contract. `production_ready` refers to snapshot compatibility only.

Each selection gives totals and breakdowns by band and tactic. The UI selects locally and builds the CSV from the chosen aggregates. The empty selection has zero records. Missing, invalid, incomplete or fixture-only data returns 503 with a fixed detail message. Check the [rebuild procedure](architecture.md#recovery-and-compatibility). Both paths work independently.


## Local error check

With the local server running, this deliberately empty input should return **422** and a fixed detail string. Use `curl.exe` from PowerShell so the status line is visible.

```powershell
curl.exe -i -H "Content-Type: application/json" --data '{}' http://127.0.0.1:8000/api/analyze
```
