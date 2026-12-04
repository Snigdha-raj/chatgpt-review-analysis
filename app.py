from pathlib import Path
import json
from datetime import datetime, timezone
import pandas as pd
import streamlit as st

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "public_feedback_sample.csv"
ARTIFACTS = ROOT / "artifacts"
ARTIFACTS.mkdir(exist_ok=True)

st.set_page_config(page_title="ChatGPT Review Intelligence", page_icon="📊", layout="wide")
st.title("📊 ChatGPT Review Intelligence & Fee Clarity Workflow")
st.caption("Nextleap Product Management Fellowship · Human approval required before local actions")
st.info("Demo data contains two Google Play app-review excerpts and two Google Play Community customer reports. It is a small illustrative sample, not a complete review export.")

uploaded = st.file_uploader("Upload feedback CSV", type=["csv"])
df = pd.read_csv(uploaded) if uploaded else pd.read_csv(DATA)
if not {"date", "text"}.issubset(df.columns):
    st.error("CSV must contain at least these columns: date and text.")
    st.stop()

def classify(value):
    s = str(value).lower()
    rules = {
        "Subscription billing / duplicate-charge confusion": ["duplicate", "charged", "deducted", "autopay", "renewal", "subscription", "payment"],
        "Free-tier access / usage-limit clarity": ["free plan", "free version", "limit", "unavailable", "generation"],
        "Paid-plan value perception": ["not worth", "paid version", "greed", "price", "value"],
        "Product access / reliability": ["crash", "error", "slow", "refresh", "not working"],
    }
    for theme, terms in rules.items():
        if any(term in s for term in terms):
            return theme
    return "Other feedback"

df["theme"] = df["text"].fillna("").apply(classify)
a, b, c = st.columns(3)
a.metric("Feedback records", len(df))
b.metric("Themes identified", df["theme"].nunique())
c.metric("Billing-related reports", int(df["theme"].str.contains("billing", case=False).sum()))
st.subheader("Theme breakdown")
st.bar_chart(df["theme"].value_counts())
st.dataframe(df, use_container_width=True, hide_index=True)

pulse_path = ROOT / "outputs" / "weekly_product_pulse.md"
pulse_default = pulse_path.read_text(encoding="utf-8") if pulse_path.exists() else "# Weekly Product Pulse"
pulse = st.text_area("Weekly Product Pulse (editable)", value=pulse_default, height=260)
fee_default = """# Customer fee / subscription clarity response

Thanks for raising this concern. ChatGPT subscriptions can be managed through the platform where they were purchased (web, Apple App Store, or Google Play). If you may have subscriptions on more than one platform, check each platform's subscription settings and receipts to confirm which subscription is active. A second payment report should be investigated against the relevant receipt, billing provider, and renewal date; this sample alone cannot establish that a charge was incorrect.

Official guidance:
- Avoid being charged twice: https://help.openai.com/en/articles/20001043-how-do-i-avoid-being-charged-twice-if-i-subscribe-to-chatgpt-on-ios-android-and-the-web
- Cancel a subscription: https://help.openai.com/en/articles/7232927-canceling-your-chatgpt-subscription
- Request a refund: https://help.openai.com/en/articles/7232895-how-do-i-request-a-refund-for-my-chatgpt-subscription
"""
fee = st.text_area("Customer-ready fee explanation (editable)", value=fee_default, height=240)
st.warning("This demo writes local files only. It does not create a live Google Doc / Notion page or Gmail draft, and it never sends email.")
approved = st.checkbox("I approve these exact outputs")
if st.button("Approve & create local records", type="primary", disabled=not approved):
    record = {
        "created_at": datetime.now(timezone.utc).isoformat(),
        "feedback_count": int(len(df)),
        "theme_counts": {str(k): int(v) for k, v in df["theme"].value_counts().items()},
        "weekly_product_pulse": pulse,
        "customer_fee_explanation": fee,
        "email_status": "Draft text only; not sent",
    }
    with (ARTIFACTS / "notes_log.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\\n")
    (ARTIFACTS / "email_draft.txt").write_text("Subject: Update on subscription and billing questions\\n\\n" + fee, encoding="utf-8")
    st.success("Approved outputs saved locally in the artifacts folder.")
st.caption("Method: transparent keyword-based theme classification, not an LLM or semantic clustering. Review source records and edit outputs before approval.")
