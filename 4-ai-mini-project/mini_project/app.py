"""
app.py
Assignment AI-30: MCQ Quiz Generator from Question Bank
Tech Stack: Streamlit · Groq API (openai/gpt-oss-20b) · Pandas

Features:
- Upload CSV (or load default data/topic_facts.csv) and preview with st.dataframe
- Validate required columns and compute all stats/filters strictly with Pandas
- Send only filtered rows & required columns to Groq API (openai/gpt-oss-20b)
- Enforce Critical AI Rule in Python: exactly 4 unique options, 1 valid correct answer,
  verified fact_id, and full rejection-rate reporting
- Quiz Preview (with answer reveal) + Interactive Quiz Mode (with Pandas scoring)
- Export valid MCQs as an LMS-ready CSV
"""

import json
import os
import re
from typing import Any, Dict, List, Tuple

import pandas as pd
import streamlit as st
from groq import Groq

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

# ==============================================================================
# CONFIGURATION & CONSTANTS
# ==============================================================================
GROQ_MODEL = "openai/gpt-oss-20b"
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATASET_PATH = os.path.join(BASE_DIR, "data", "topic_facts.csv")
REQUIRED_COLUMNS = {"fact_id", "subject", "topic", "fact", "difficulty"}

# System prompt (v2 — tightened after prompt improvement for strict uniqueness & grounding)
SYSTEM_PROMPT = """You are an expert technical assessment designer.
Your job is to generate high-quality Multiple Choice Questions (MCQs) strictly grounded in the provided verified facts.

STRICT RULES (MUST FOLLOW):
1. Generate EXACTLY ONE MCQ per provided fact, preserving its exact `fact_id`.
2. Each MCQ MUST have EXACTLY 4 DISTINCT, non-empty options in the `options` list (no duplicates, no "All of the above", no "None of the above").
3. Exactly ONE option must be the `correct_answer`, and the `correct_answer` string MUST match one of the 4 strings in `options` character-for-character.
4. The correct answer MUST be directly supported ONLY by the provided fact—never invent outside claims.
5. The 3 distractors MUST be plausible technical statements that are clearly wrong when checked against the provided fact.
6. Write a concise ONE-LINE `explanation` (max 1 sentence) justifying why the correct answer is right based on the fact.
7. If a fact is very short (e.g., 3 words), keep the question strictly scoped to what that short fact explicitly states without adding unverified claims.
8. Return ONLY a valid raw JSON object with this exact schema—no markdown fences, no extra text:
{
  "mcqs": [
    {
      "fact_id": "FACT001",
      "question": "Clear question text ending with a question mark?",
      "options": ["Option 1", "Option 2", "Option 3", "Option 4"],
      "correct_answer": "Option 1",
      "explanation": "One-line explanation grounded directly in the fact."
    }
  ]
}"""


# ==============================================================================
# HELPER FUNCTIONS (PURE PYTHON / PANDAS — TESTABLE INDEPENDENTLY)
# ==============================================================================
def get_groq_api_key() -> str:
    """Safely read GROQ_API_KEY from st.secrets or environment variables (.env)."""
    key = ""
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
    except Exception:
        key = ""

    if not key:
        key = os.getenv("GROQ_API_KEY", "")

    key = str(key).strip()
    placeholder_values = {
        "",
        "your_groq_api_key_here",
        "gsk_paste_your_real_key_here",
        "gsk_your_real_key_here",
    }
    if key in placeholder_values:
        return ""
    return key


def load_and_validate_csv(file_source: Any) -> Tuple[pd.DataFrame, str]:
    """Load CSV into a Pandas DataFrame and validate required columns and content."""
    try:
        df = pd.read_csv(file_source)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(), "The uploaded CSV file is empty. Please upload a valid question bank CSV."
    except Exception as exc:
        return pd.DataFrame(), f"Could not read CSV file: {exc}"

    if df.empty:
        return pd.DataFrame(), "The CSV file contains headers but 0 rows of facts."

    # Normalize column names (strip whitespace)
    df.columns = [str(col).strip() for col in df.columns]
    missing_cols = REQUIRED_COLUMNS - set(df.columns)
    if missing_cols:
        return (
            pd.DataFrame(),
            f"Missing required column(s): {', '.join(sorted(missing_cols))}. "
            f"Required columns are: {', '.join(sorted(REQUIRED_COLUMNS))}.",
        )

    # Keep clean string values and drop rows with missing core fields
    for col in ["fact_id", "subject", "topic", "fact", "difficulty"]:
        df[col] = df[col].fillna("").astype(str).str.strip()

    empty_fact_rows = df["fact"] == ""
    if empty_fact_rows.any():
        df = df[~empty_fact_rows].copy()

    if df.empty:
        return pd.DataFrame(), "All rows had empty facts after cleaning. Please check your CSV."

    return df.reset_index(drop=True), ""


def detect_edge_cases(selected_df: pd.DataFrame) -> Dict[str, List[str]]:
    """Detect edge cases in selected facts using Pandas/Python before calling Groq."""
    warnings: Dict[str, List[str]] = {"short_facts": [], "contradictions": []}

    # 1. Very short facts (< 5 words)
    word_counts = selected_df["fact"].str.split().str.len()
    short_rows = selected_df[word_counts < 5]
    for _, row in short_rows.iterrows():
        warnings["short_facts"].append(f"{row['fact_id']}: \"{row['fact']}\" ({len(row['fact'].split())} words)")

    # 2. Potential contradicting facts within the same topic
    negation_pairs = [
        ("connectionless", "connection-oriented"),
        ("does not", "requires"),
        ("cannot", "can"),
        ("stateless", "stateful"),
        ("volatile", "non-volatile"),
        ("mutable", "immutable"),
        ("synchronous", "asynchronous"),
    ]
    for topic, group in selected_df.groupby("topic"):
        if len(group) < 2:
            continue
        rows = group.to_dict("records")
        for i in range(len(rows)):
            for j in range(i + 1, len(rows)):
                f1 = rows[i]["fact"].lower()
                f2 = rows[j]["fact"].lower()
                for term_a, term_b in negation_pairs:
                    if (term_a in f1 and term_b in f2) or (term_b in f1 and term_a in f2):
                        warnings["contradictions"].append(
                            f"Topic '{topic}': {rows[i]['fact_id']} vs {rows[j]['fact_id']} "
                            f"(opposing terms: '{term_a}' / '{term_b}')"
                        )
                        break

    return warnings


def build_user_prompt(filtered_df: pd.DataFrame) -> str:
    """Build a minimal prompt containing ONLY the filtered rows and required columns."""
    minimal_records = filtered_df[["fact_id", "topic", "difficulty", "fact"]].to_dict(orient="records")
    facts_json = json.dumps(minimal_records, indent=2, ensure_ascii=False)
    return (
        f"Generate exactly {len(minimal_records)} MCQs (one per fact below). "
        "Follow every rule strictly and return ONLY valid JSON.\n\n"
        f"FACTS:\n{facts_json}"
    )


def parse_json_response(raw_text: str) -> Dict[str, Any]:
    """Parse JSON from model response, safely stripping markdown code fences if present."""
    cleaned = raw_text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)
    return json.loads(cleaned)


def validate_mcqs(
    raw_mcqs: List[Dict[str, Any]], filtered_df: pd.DataFrame
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """
    Critical AI Rule Validator (Python):
    - fact_id must exist in filtered_df (anti-hallucination check) and not be duplicated
    - question must be non-empty
    - options must be a list of EXACTLY 4 unique, non-empty strings
    - correct_answer must match EXACTLY ONE of the 4 options
    - explanation must be a non-empty string
    Returns: (valid_mcqs, rejected_mcqs)
    """
    valid_mcqs: List[Dict[str, Any]] = []
    rejected_mcqs: List[Dict[str, Any]] = []

    fact_lookup = filtered_df.set_index("fact_id").to_dict(orient="index")
    seen_fact_ids = set()

    if not isinstance(raw_mcqs, list):
        return [], [{"fact_id": "N/A", "reason": "Model did not return a JSON list under 'mcqs'."}]

    for idx, item in enumerate(raw_mcqs, start=1):
        if not isinstance(item, dict):
            rejected_mcqs.append({"fact_id": f"Item #{idx}", "reason": "MCQ entry is not a valid JSON object."})
            continue

        fact_id = str(item.get("fact_id", "")).strip()
        question = str(item.get("question", "")).strip()
        options = item.get("options", [])
        correct_answer = str(item.get("correct_answer", "")).strip()
        explanation = str(item.get("explanation", "")).strip()

        reasons = []

        # 1. Verify fact_id exists in filtered DataFrame (No Hallucination Check)
        if not fact_id or fact_id not in fact_lookup:
            reasons.append(f"Invalid or invented fact_id '{fact_id}' not in filtered dataset.")
        elif fact_id in seen_fact_ids:
            reasons.append(f"Duplicate MCQ generated for fact_id '{fact_id}'.")

        # 2. Verify question
        if not question:
            reasons.append("Missing or empty question text.")

        # 3. Verify exactly 4 unique non-empty options
        if not isinstance(options, list):
            reasons.append("'options' is not a list.")
            cleaned_options: List[str] = []
        else:
            cleaned_options = [str(opt).strip() for opt in options]
            if len(cleaned_options) != 4:
                reasons.append(f"Expected exactly 4 options, got {len(cleaned_options)}.")
            if any(opt == "" for opt in cleaned_options):
                reasons.append("One or more options are empty.")
            normalized_opts = [opt.lower() for opt in cleaned_options if opt]
            if len(set(normalized_opts)) != len(cleaned_options):
                reasons.append("Duplicate options detected.")

        # 4. Verify exactly one matching correct_answer
        if not correct_answer:
            reasons.append("Missing 'correct_answer'.")
        elif cleaned_options:
            exact_matches = [opt for opt in cleaned_options if opt == correct_answer]
            if len(exact_matches) != 1:
                # Try case-insensitive fallback match to keep exact string if uniquely matched
                ci_matches = [opt for opt in cleaned_options if opt.lower() == correct_answer.lower()]
                if len(ci_matches) == 1:
                    correct_answer = ci_matches[0]
                else:
                    reasons.append(
                        f"correct_answer '{correct_answer}' does not uniquely match any of the 4 options."
                    )

        # 5. Verify explanation
        if not explanation:
            reasons.append("Missing one-line explanation.")

        if reasons:
            rejected_mcqs.append(
                {
                    "fact_id": fact_id or f"Item #{idx}",
                    "question": question,
                    "reason": " | ".join(reasons),
                }
            )
        else:
            seen_fact_ids.add(fact_id)
            meta = fact_lookup[fact_id]
            valid_mcqs.append(
                {
                    "fact_id": fact_id,
                    "subject": meta["subject"],
                    "topic": meta["topic"],
                    "difficulty": meta["difficulty"],
                    "source_fact": meta["fact"],
                    "question": question,
                    "options": cleaned_options,
                    "correct_answer": correct_answer,
                    "explanation": explanation,
                }
            )

    return valid_mcqs, rejected_mcqs


def call_groq_generate_mcqs(api_key: str, filtered_df: pd.DataFrame) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], str]:
    """Call Groq API (openai/gpt-oss-20b) on filtered facts and validate output in Python."""
    client = Groq(api_key=api_key)
    user_prompt = build_user_prompt(filtered_df)

    try:
        response = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
            temperature=0.2,
            response_format={"type": "json_object"},
        )
    except Exception as exc:
        return [], [], f"Groq API call failed: {exc}"

    raw_content = response.choices[0].message.content if response.choices else ""
    if not raw_content:
        return [], [], "Groq API returned an empty response."

    try:
        parsed = parse_json_response(raw_content)
    except json.JSONDecodeError as exc:
        return [], [], f"Invalid JSON returned by AI model: {exc}"

    raw_mcqs = parsed.get("mcqs", [])
    valid_mcqs, rejected_mcqs = validate_mcqs(raw_mcqs, filtered_df)
    return valid_mcqs, rejected_mcqs, ""


def mcqs_to_lms_csv(valid_mcqs: List[Dict[str, Any]]) -> bytes:
    """Convert validated MCQs to an LMS-ready CSV file using Pandas."""
    rows = []
    for mcq in valid_mcqs:
        opts = mcq["options"]
        rows.append(
            {
                "fact_id": mcq["fact_id"],
                "subject": mcq["subject"],
                "topic": mcq["topic"],
                "difficulty": mcq["difficulty"],
                "question": mcq["question"],
                "option_a": opts[0],
                "option_b": opts[1],
                "option_c": opts[2],
                "option_d": opts[3],
                "correct_answer": mcq["correct_answer"],
                "explanation": mcq["explanation"],
            }
        )
    export_df = pd.DataFrame(rows)
    return export_df.to_csv(index=False).encode("utf-8")


# ==============================================================================
# STREAMLIT UI
# ==============================================================================
def main():
    st.set_page_config(
        page_title="AI-30 · MCQ Quiz Generator",
        page_icon="📝",
        layout="wide",
    )

    st.title("📝 MCQ Quiz Generator from Question Bank")
    st.caption("Generative AI Mini-Project (AI-30) · Streamlit · Pandas · Groq API (`openai/gpt-oss-20b`)")

    # Initialize session state
    if "valid_mcqs" not in st.session_state:
        st.session_state.valid_mcqs = []
    if "rejected_mcqs" not in st.session_state:
        st.session_state.rejected_mcqs = []
    if "quiz_submitted" not in st.session_state:
        st.session_state.quiz_submitted = False

    # Sidebar: API Key Status & Dataset Loader
    with st.sidebar:
        st.header("1. API & Dataset Setup")
        api_key = get_groq_api_key()
        if api_key:
            st.success("Groq API Key loaded securely.")
        else:
            st.error(
                "Missing `GROQ_API_KEY`. Add it to `.streamlit/secrets.toml` "
                "or `.env` (never hardcode in `app.py`)."
            )

        use_default = st.checkbox(
            "Load sample dataset (`data/topic_facts.csv`)",
            value=True,
        )
        uploaded_file = st.file_uploader(
            "Or upload your own facts CSV",
            type=["csv"],
            help="Required columns: fact_id, subject, topic, fact, difficulty",
        )

    # Load Dataset
    df = pd.DataFrame()
    load_error = ""
    if uploaded_file is not None:
        df, load_error = load_and_validate_csv(uploaded_file)
    elif use_default:
        if os.path.exists(DEFAULT_DATASET_PATH):
            df, load_error = load_and_validate_csv(DEFAULT_DATASET_PATH)
        else:
            load_error = (
                f"Default dataset `{DEFAULT_DATASET_PATH}` not found. "
                "Run `python generate_data.py` in your terminal or upload a CSV file."
            )
    else:
        st.info("Upload a CSV file or check 'Load sample dataset' in the sidebar to begin.")
        st.stop()

    if load_error:
        st.error(load_error)
        st.stop()

    # Dataset Summary Metrics (100% computed with Pandas)
    st.subheader("📊 Question Bank Overview (Computed with Pandas)")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Facts", int(len(df)))
    c2.metric("Subjects", int(df["subject"].nunique()))
    c3.metric("Topics", int(df["topic"].nunique()))
    avg_words = round(float(df["fact"].str.split().str.len().mean()), 1)
    c4.metric("Avg Fact Length (words)", avg_words)

    with st.expander("Preview Uploaded Question Bank (st.dataframe)", expanded=False):
        st.dataframe(df, use_container_width=True, height=260)

    # Section 2: Pandas Filtering BEFORE AI
    st.subheader("🔍 Filter Facts with Pandas (Before Calling Groq)")
    f_col1, f_col2, f_col3, f_col4 = st.columns([2, 2, 2, 1.5])

    all_subjects = sorted(df["subject"].unique().tolist())
    selected_subjects = f_col1.multiselect("Subject", options=all_subjects, default=[all_subjects[0]] if all_subjects else [])

    # Dynamically filter available topics using Pandas
    topic_pool_df = df[df["subject"].isin(selected_subjects)] if selected_subjects else df
    available_topics = sorted(topic_pool_df["topic"].unique().tolist())
    selected_topics = f_col2.multiselect("Topic (optional — blank = all)", options=available_topics, default=[])

    available_difficulties = sorted(df["difficulty"].unique().tolist())
    selected_difficulties = f_col3.multiselect(
        "Difficulty", options=available_difficulties, default=available_difficulties
    )

    # Apply Pandas Filter
    filtered_df = df.copy()
    if selected_subjects:
        filtered_df = filtered_df[filtered_df["subject"].isin(selected_subjects)]
    if selected_topics:
        filtered_df = filtered_df[filtered_df["topic"].isin(selected_topics)]
    if selected_difficulties:
        filtered_df = filtered_df[filtered_df["difficulty"].isin(selected_difficulties)]

    filtered_count = len(filtered_df)
    max_selectable = min(filtered_count, 15) if filtered_count > 0 else 1
    default_num = min(5, max_selectable)

    num_questions = f_col4.number_input(
        "Facts to send",
        min_value=1,
        max_value=max_selectable,
        value=default_num,
        step=1,
        help="Only these filtered rows (and 4 required columns) are sent to Groq.",
    )

    if filtered_count == 0:
        st.warning("No facts match your current filter selection. Adjust Subject, Topic, or Difficulty above.")
    else:
        batch_df = filtered_df.head(int(num_questions)).copy()
        st.caption(
            f"Showing **{len(batch_df)}** of **{filtered_count}** matching facts "
            f"(out of {len(df)} total). Only these {len(batch_df)} rows will be sent to Groq."
        )
        st.dataframe(batch_df, use_container_width=True, height=200)

        # Edge-Case Detection (Very Short Facts & Contradictions)
        edge_warnings = detect_edge_cases(batch_df)
        if edge_warnings["short_facts"]:
            st.warning(
                "⚠️ **Very short fact(s) detected** (< 5 words) — review generated MCQs carefully for grounding:\n- "
                + "\n- ".join(edge_warnings["short_facts"])
            )
        if edge_warnings["contradictions"]:
            st.error(
                "🚨 **Potential contradicting facts detected in this batch!** "
                "Resolve conflicting facts before publishing this quiz to students:\n- "
                + "\n- ".join(edge_warnings["contradictions"])
            )

        # Generate Quiz Button
        if st.button("✨ Generate MCQ Quiz with Groq AI", type="primary", use_container_width=True):
            if not api_key:
                st.error("Cannot call Groq API because `GROQ_API_KEY` is not configured.")
            else:
                with st.spinner(f"Generating {len(batch_df)} MCQs with {GROQ_MODEL} and validating in Python..."):
                    valid_mcqs, rejected_mcqs, err_msg = call_groq_generate_mcqs(api_key, batch_df)

                if err_msg:
                    st.error(err_msg)
                else:
                    st.session_state.valid_mcqs = valid_mcqs
                    st.session_state.rejected_mcqs = rejected_mcqs
                    st.session_state.quiz_submitted = False
                    if not valid_mcqs:
                        st.warning("No MCQs passed Python validation. Inspect the Rejection Log below.")
                    else:
                        st.success(
                            f"Generated {len(valid_mcqs)} valid MCQ(s) "
                            f"({len(rejected_mcqs)} rejected by Python validation)."
                        )

    # Section 3: Validation Report + Quiz Modes + LMS Download
    valid_mcqs = st.session_state.valid_mcqs
    rejected_mcqs = st.session_state.rejected_mcqs

    if valid_mcqs or rejected_mcqs:
        st.subheader("✅ Python Validation & Rejection Report")
        total_returned = len(valid_mcqs) + len(rejected_mcqs)
        rejection_rate = round((len(rejected_mcqs) / total_returned) * 100, 1) if total_returned > 0 else 0.0

        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Total Returned by AI", total_returned)
        m2.metric("Valid MCQs Accepted", len(valid_mcqs))
        m3.metric("Rejected MCQs", len(rejected_mcqs))
        m4.metric("Rejection Rate", f"{rejection_rate}%")

        if rejected_mcqs:
            with st.expander(f"View Rejected Questions ({len(rejected_mcqs)})", expanded=True):
                st.dataframe(pd.DataFrame(rejected_mcqs), use_container_width=True)

    if valid_mcqs:
        # LMS CSV Download
        csv_bytes = mcqs_to_lms_csv(valid_mcqs)
        st.download_button(
            label="⬇️ Download Valid MCQs as CSV (LMS Ready)",
            data=csv_bytes,
            file_name="generated_mcq_quiz_lms.csv",
            mime="text/csv",
            use_container_width=True,
        )

        tab_preview, tab_take = st.tabs(["👀 Quiz Preview & Answer Reveal", "🎯 Take Quiz & Get Score"])

        # TAB 1: Preview with Answer Reveal
        with tab_preview:
            reveal_all = st.toggle("Reveal all answers & explanations", value=False)
            labels = ["A", "B", "C", "D"]

            for idx, mcq in enumerate(valid_mcqs, start=1):
                with st.container(border=True):
                    st.markdown(
                        f"**Q{idx}. {mcq['question']}**  \n"
                        f"`{mcq['fact_id']}` · **{mcq['subject']}** → {mcq['topic']} · Difficulty: `{mcq['difficulty']}`"
                    )
                    for opt_label, opt_text in zip(labels, mcq["options"]):
                        if reveal_all and opt_text == mcq["correct_answer"]:
                            st.markdown(f"- **{opt_label}. {opt_text} ✅**")
                        else:
                            st.markdown(f"- {opt_label}. {opt_text}")

                    if reveal_all:
                        st.success(f"**Correct Answer:** {mcq['correct_answer']}  \n**Explanation:** {mcq['explanation']}")
                        st.caption(f"Source Fact ({mcq['fact_id']}): {mcq['source_fact']}")
                    else:
                        with st.expander("Show Answer & Explanation"):
                            st.success(
                                f"**Correct Answer:** {mcq['correct_answer']}  \n"
                                f"**Explanation:** {mcq['explanation']}"
                            )
                            st.caption(f"Source Fact ({mcq['fact_id']}): {mcq['source_fact']}")

        # TAB 2: Interactive Quiz Mode
        with tab_take:
            with st.form("take_quiz_form"):
                user_answers = {}
                for idx, mcq in enumerate(valid_mcqs, start=1):
                    st.markdown(
                        f"**Q{idx}. {mcq['question']}**  \n"
                        f"*{mcq['subject']} · {mcq['topic']} · {mcq['difficulty']}*"
                    )
                    user_answers[mcq["fact_id"]] = st.radio(
                        label=f"Select answer for Q{idx}",
                        options=mcq["options"],
                        index=None,
                        key=f"quiz_radio_{mcq['fact_id']}",
                        label_visibility="collapsed",
                    )

                submitted = st.form_submit_button("Submit Quiz & Calculate Score", type="primary")

            if submitted:
                st.session_state.quiz_submitted = True

            if st.session_state.quiz_submitted:
                # Score calculation strictly in Pandas
                results_rows = []
                for idx, mcq in enumerate(valid_mcqs, start=1):
                    picked = st.session_state.get(f"quiz_radio_{mcq['fact_id']}")
                    is_correct = picked == mcq["correct_answer"]
                    results_rows.append(
                        {
                            "Q#": idx,
                            "fact_id": mcq["fact_id"],
                            "difficulty": mcq["difficulty"],
                            "your_answer": picked if picked else "Unanswered",
                            "correct_answer": mcq["correct_answer"],
                            "is_correct": is_correct,
                            "explanation": mcq["explanation"],
                        }
                    )

                results_df = pd.DataFrame(results_rows)
                total_q = int(len(results_df))
                correct_q = int(results_df["is_correct"].sum())
                accuracy_pct = round((correct_q / total_q) * 100, 1) if total_q > 0 else 0.0

                s1, s2, s3 = st.columns(3)
                s1.metric("Score", f"{correct_q} / {total_q}")
                s2.metric("Accuracy", f"{accuracy_pct}%")
                s3.metric("Incorrect / Skipped", total_q - correct_q)

                for _, row in results_df.iterrows():
                    if row["is_correct"]:
                        st.success(
                            f"**Q{row['Q#']} ({row['fact_id']}): Correct!** — {row['correct_answer']}  \n"
                            f"{row['explanation']}"
                        )
                    else:
                        st.error(
                            f"**Q{row['Q#']} ({row['fact_id']}): Incorrect** — "
                            f"Your answer: *{row['your_answer']}* | Correct: **{row['correct_answer']}**  \n"
                            f"{row['explanation']}"
                        )

    # Responsible AI Note (Mandatory)
    st.caption(
        "**Responsible AI Notice:** Never upload personal, confidential, or student PII data. "
        "All counts, filters, and scores are computed deterministically with Pandas, and every MCQ is validated in Python "
        "for 4 unique options and a verified `fact_id`. Always have a subject-matter expert review at least 10 generated "
        "questions before publishing to a live LMS."
    )


if __name__ == "__main__":
    main()
