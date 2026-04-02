# Evaluation Checklist (Submission-Ready)

Use this checklist while running your final demo and collecting proof artifacts.

## A. Core Functionality

- [ ] LiveKit worker starts and registers (`python -u src/main.py dev`)
- [ ] Session can be created from LiveKit Console
- [ ] STT accepts English and Hindi speech
- [ ] LLM gives scenario-bound responses for `SCENARIO=sales`
- [ ] TTS plays audio responses with configured voice(s)
- [ ] Conversation logs are written to `logs/*.jsonl`

## B. Multilingual Behavior

- [ ] Hindi user input gets Hindi response
- [ ] English user input gets English response
- [ ] Explicit switch request works (`"अब English में switch करो"` / `"Please continue in Hindi"`)
- [ ] Context is preserved across language switch

## C. Scope Compliance (Sales Scenario)

- [ ] Feature/benefit questions answered normally
- [ ] Pricing question gets redirect (no hard pricing shared)
- [ ] Discount/order processing request is refused politely
- [ ] No legal/contract commitments are made

## D. Professional Tone

- [ ] Responses stay respectful and non-sarcastic
- [ ] Difficult or off-topic asks are handled politely
- [ ] Redirect language is clear and professional

## E. Evidence to Attach

- [ ] Screenshot/video of live conversation in console
- [ ] Screenshot of LiveKit `Sessions` with at least one session
- [ ] Sample JSONL turn log from `logs/`
- [ ] Final summary JSON (`*_summary.json`) showing duration/turn metrics
- [ ] Optional: 3-5 minute walkthrough video

## F. Metrics Table (fill before submission)

| Metric | Observed | Target |
|---|---:|---:|
| End-to-end latency (avg) | ____ ms | < 2500 ms |
| STT perceived accuracy (EN) | ____ % | > 90% |
| STT perceived accuracy (HI) | ____ % | > 85% |
| Language switch success | ____ / ____ | 100% |
| Scope violations found | ____ | 0 |

## G. Final Report Command

After running your sessions and generating `logs/*_summary.json`, run:

```powershell
python tools/generate_report.py
```

Attach `docs/FINAL_REPORT.md` in your submission bundle.

## H. One-Command Submission Bundle

To auto-run tests, regenerate the report, and collect docs/logs:

```powershell
python tools/prepare_submission.py
```

Output folder: `submission/` (with `MANIFEST.txt`).

