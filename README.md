# ChatGPT Review Intelligence & Fee Clarity Workflow

A Streamlit prototype for the Nextleap Product Management Fellowship. It accepts a public feedback CSV, groups feedback into up to five transparent keyword-based themes, identifies billing-related reports, displays an editable weekly product pulse and customer fee explainer, then waits for explicit approval before writing local Notes/email artifacts.

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## CSV format
Required columns: `date`, `text`. Optional: `review_id`, `source_type`, `source_url`, `rating`.

The included `data/public_feedback_sample.csv` contains two Google Play app-review excerpts and two Google Play Community customer reports. It is a small illustrative sample, not a complete 8–12-week app-review export. Do not generalize prevalence from four records.

## Approval gate
The app requires the user to tick **I approve these exact outputs** and press **Approve & create local records**. It then writes:
- `artifacts/notes_log.jsonl` — structured local record
- `artifacts/email_draft.txt` — unsent email draft text

These are local simulated actions only. The app does not connect to a live Google Doc, Notion workspace, or Gmail account and never sends email.

## Method and limitations
- Keyword-based theme classification; not an LLM and not semantic clustering.
- Counts and quotes are derived from uploaded rows.
- Billing reports are customer reports, not proof that a charge was incorrect.
- Review the evidence and edit outputs before approval.
