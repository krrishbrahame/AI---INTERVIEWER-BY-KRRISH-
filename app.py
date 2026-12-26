"""Streamlit entry point for the resume-based AI Interviewer."""

import os
import time
from typing import Any

import streamlit as st
from dotenv import load_dotenv

from ai_helpers import (
    LLMError,
    evaluate_answer,
    extract_profile,
    generate_question,
    make_client,
)
from avatar import render_avatar
from brand import LOGO_PATH
from brand import PRIYA_AVATAR_PATH
from utils import (
    QUESTION_CATEGORIES,
    QUESTION_LIMIT,
    ResumeValidationError,
    average_score,
    calculate_answer_score,
    extract_resume_text,
    lines_to_profile,
    profile_lines,
    validate_candidate,
)


load_dotenv()

st.set_page_config(
    page_title="AI Interviewer",
    page_icon=str(LOGO_PATH),
    layout="centered",
)


def _state_defaults() -> None:
    defaults = {
        "step": "setup",
        "answers": [],
        "current_question": None,
        "submitted_question_ids": set(),
        "evaluations": {},
        "report": None,
        "profile": {},
        "mode": "Text",
        "interview_done": False,
        "revealed_question_ids": set(),
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def _clear_interview() -> None:
    for key in list(st.session_state.keys()):
        del st.session_state[key]
    _state_defaults()


def _client() -> tuple[Any, str]:
    return make_client()


def _setup_screen() -> None:
    st.title("AI Interviewer")
    st.write(
        "A private practice space for resume-based mock interviews. Get role-specific "
        "questions and practical feedback—not a hiring decision."
    )
    st.info(
        "Your resume is parsed in memory and is not saved by this app. If you continue, "
        "contact details are removed and relevant resume text and your answers are sent "
        "to Groq for processing. Review Groq and Beyond Presence privacy terms separately."
    )

    with st.form("candidate_setup"):
        name = st.text_input("Your name", max_chars=80)
        role = st.text_input(
            "Target job role",
            max_chars=120,
            placeholder="e.g. Junior Python Developer",
        )
        resume = st.file_uploader("Resume (text-based PDF, up to 5 MB / 20 pages)", type=["pdf"])
        consent = st.checkbox(
            "I agree to send resume text and my interview answers to Groq for profile "
            "creation and scoring."
        )
        submitted = st.form_submit_button(
            "Review my resume",
            type="primary",
            icon=":material/arrow_forward:",
        )

    if not submitted:
        return
    try:
        clean_name, clean_role = validate_candidate(name, role)
        if not consent:
            raise ValueError("Please confirm the data-processing notice to continue.")
        if resume is None:
            raise ResumeValidationError("Choose a PDF resume to continue.")
        resume_text = extract_resume_text(resume.getvalue())
        with st.spinner("Reading your resume and preparing an editable profile…"):
            client, model = _client()
            profile = extract_profile(client, model, resume_text)
    except (ValueError, LLMError) as error:
        st.error(str(error))
        return

    st.session_state["name"] = clean_name
    st.session_state["role"] = clean_role
    st.session_state["profile"] = profile
    st.session_state["step"] = "profile"
    st.rerun()


def _profile_screen() -> None:
    st.title("Review your profile")
    st.caption("Correct anything that is missing or inaccurate before the interview.")
    profile = st.session_state["profile"]

    with st.form("profile_review"):
        updated = {
            "skills": st.text_area(
                "Skills", value=profile_lines(profile.get("skills")), max_chars=3000
            ),
            "education": st.text_area(
                "Education", value=profile_lines(profile.get("education")), max_chars=3000
            ),
            "experience": st.text_area(
                "Experience", value=profile_lines(profile.get("experience")), max_chars=3000
            ),
            "projects": st.text_area(
                "Projects", value=profile_lines(profile.get("projects")), max_chars=3000
            ),
        }
        mode = st.radio(
            "Interview format",
            ["Text", "Video avatar"],
            horizontal=True,
            help="Video mode embeds a Beyond Presence managed agent. Its transcript "
            "must be entered here manually for scoring.",
        )
        confirmed = st.form_submit_button(
            "Confirm profile and choose interview",
            type="primary",
            icon=":material/check:",
        )

    if confirmed:
        st.session_state["profile"] = {
            key: lines_to_profile(value) for key, value in updated.items()
        }
        st.session_state["mode"] = mode
        st.session_state["step"] = "interview"
        st.rerun()

    if st.button(
        "Start over and delete this session",
        icon=":material/restart_alt:",
    ):
        _clear_interview()
        st.rerun()


def _history_for_model() -> list[dict[str, Any]]:
    return [
        {
            "question": item["question"],
            "category": item["category"],
            "answer": item["answer"],
            "skipped": item["skipped"],
        }
        for item in st.session_state["answers"]
    ]


def _create_next_question() -> bool:
    history = _history_for_model()
    if len(history) >= QUESTION_LIMIT:
        st.session_state["interview_done"] = True
        return True
    try:
        client, model = _client()
        with st.spinner("Preparing your next question…"):
            question = generate_question(
                client,
                model,
                st.session_state["role"],
                st.session_state["profile"],
                history,
            )
    except LLMError as error:
        st.session_state["question_error"] = str(error)
        return False

    st.session_state["current_question"] = {
        **question,
        "id": f"question-{len(history) + 1}",
    }
    st.session_state.pop("question_error", None)
    return True


def _record_answer(answer: str, skipped: bool) -> None:
    question = st.session_state["current_question"]
    question_id = question["id"]
    if question_id in st.session_state["submitted_question_ids"]:
        st.error("This question has already been submitted.")
        return
    if not skipped and not answer.strip():
        st.error("Enter an answer, or choose Skip question.")
        return

    st.session_state["submitted_question_ids"].add(question_id)
    st.session_state["answers"].append(
        {
            "question": question["question"],
            "category": question["category"],
            "answer": answer.strip(),
            "skipped": skipped,
        }
    )
    st.session_state["current_question"] = None
    if len(st.session_state["answers"]) >= QUESTION_LIMIT:
        st.session_state["interview_done"] = True
    else:
        _create_next_question()
    st.rerun()


def _interview_screen() -> None:
    st.title("Your mock interview")
    st.caption(f"Candidate: {st.session_state['name']} · Role: {st.session_state['role']}")
    st.caption("Eight question slots maximum. You can skip or finish early.")

    if st.session_state["mode"] == "Video avatar":
        video_consent = st.checkbox(
            "I consent to open Beyond Presence. It may request microphone or camera "
            "access and process that media under the provider's privacy terms.",
            key="video_processing_consent",
        )
        if video_consent:
            render_avatar(os.getenv("BEYOND_PRESENCE_AGENT_ID"))
            st.warning(
                "The embedded managed agent runs its own conversation. It does not "
                "receive this app's resume or selected question automatically. Enter "
                "the transcript below to use the same Groq scoring report as text mode."
            )
        else:
            st.info("Enable the consent checkbox above to open the video avatar.")

    completed = len(st.session_state["answers"])
    st.progress(min(completed / QUESTION_LIMIT, 1.0))
    st.write(f"Question slots used: **{completed} / {QUESTION_LIMIT}**")

    if st.session_state["interview_done"]:
        st.success("Interview ended. Generate your practice report when ready.")
        if st.button("Generate my report", type="primary"):
            st.session_state["step"] = "report"
            st.rerun()
    elif st.session_state["current_question"] is None:
        if "question_error" in st.session_state:
            st.error(st.session_state["question_error"])
        if st.button("Retry next question", type="primary"):
            if _create_next_question():
                st.rerun()
    else:
        question = st.session_state["current_question"]
        question_id = question["id"]
        if question_id not in st.session_state["revealed_question_ids"]:
            typing_placeholder = st.empty()
            with typing_placeholder.container():
                with st.chat_message(
                    "Priya",
                    avatar=str(PRIYA_AVATAR_PATH),
                ):
                    st.markdown("**Priya is typing...**")
            time.sleep(1.35)
            st.session_state["revealed_question_ids"].add(question_id)
            typing_placeholder.empty()

        with st.chat_message(
            "Priya",
            avatar=str(PRIYA_AVATAR_PATH),
        ):
            st.markdown("**Priya · AI Interviewer**")
            st.markdown(f"### Question {completed + 1}: {question['question']}")
            st.caption(f"Question type: {question['category'].replace('_', ' ').title()}")
        with st.form(f"answer_{question['id']}"):
            answer = st.text_area(
                "Your answer or confirmed transcript",
                height=170,
                max_chars=5000,
                key=f"answer_text_{question['id']}",
                disabled=question["id"] in st.session_state["submitted_question_ids"],
            )
            submitted = st.form_submit_button(
                "Submit answer",
                type="primary",
                icon=":material/send:",
            )
        if submitted:
            _record_answer(answer, skipped=False)

        left, right = st.columns(2)
        with left:
            if st.button(
                "Skip question",
                key=f"skip_{question['id']}",
                icon=":material/skip_next:",
            ):
                _record_answer("", skipped=True)
        with right:
            if st.button(
                "End interview now",
                icon=":material/stop_circle:",
            ):
                st.session_state["interview_done"] = True
                st.session_state["current_question"] = None
                st.session_state["step"] = "report"
                st.rerun()

    with st.expander("Delete interview data"):
        st.write(
            "This clears the candidate profile, answers, and report held in this "
            "Streamlit session."
        )
        if st.button("Delete this interview", type="secondary"):
            _clear_interview()
            st.rerun()


def _score_evaluation(item: dict[str, Any], evaluation: dict[str, Any]) -> float:
    score = calculate_answer_score(evaluation["ratings"])
    evaluation["score"] = score
    item["evaluation"] = evaluation
    return score


def _build_report() -> dict[str, Any] | None:
    answers = st.session_state["answers"]
    scored: list[dict[str, Any]] = []
    for index, item in enumerate(answers):
        if item["skipped"]:
            continue
        key = str(index)
        if key not in st.session_state["evaluations"]:
            client, model = _client()
            with st.spinner(f"Evaluating answer {len(scored) + 1}…"):
                evaluation = evaluate_answer(
                    client,
                    model,
                    st.session_state["role"],
                    item["question"],
                    item["answer"],
                    item["category"],
                )
            st.session_state["evaluations"][key] = evaluation
        evaluation = st.session_state["evaluations"][key]
        _score_evaluation(item, evaluation)
        scored.append({"item": item, "evaluation": evaluation})

    total = average_score([entry["evaluation"]["score"] for entry in scored])
    category_scores: dict[str, list[float]] = {}
    for entry in scored:
        category = entry["item"]["category"]
        category_scores.setdefault(category, []).append(entry["evaluation"]["score"])
    return {
        "score": total,
        "answered": len(scored),
        "skipped": sum(1 for item in answers if item["skipped"]),
        "completion_rate": round(len(answers) / QUESTION_LIMIT * 100),
        "partial": len(answers) < QUESTION_LIMIT,
        "category_scores": {
            category: average_score(scores) for category, scores in category_scores.items()
        },
        "evaluations": scored,
    }


def _score_band(score: float | None) -> str:
    if score is None:
        return "No score — no answers were submitted."
    if score >= 85:
        return "Strong practice result"
    if score >= 70:
        return "Competent, with room to improve"
    if score >= 50:
        return "More practice recommended"
    return "Substantial practice recommended"


def _report_screen() -> None:
    st.title("Your practice report")
    if st.session_state["report"] is None:
        try:
            with st.spinner("Preparing your explainable feedback…"):
                st.session_state["report"] = _build_report()
        except (LLMError, ValueError) as error:
            st.error(str(error))
            st.info("Your completed answers are still here. Retry report generation.")
            if st.button("Retry report", type="primary"):
                st.rerun()
            if st.button("Return to interview"):
                st.session_state["step"] = "interview"
                st.rerun()
            return

    report = st.session_state["report"]
    if report is None:
        st.warning("No report is available.")
    elif report["partial"]:
        st.warning("Partial interview — this result is not equivalent to a full interview.")

    if report is not None:
        if report["score"] is None:
            st.subheader("No score available")
        else:
            st.metric("Practice score", f"{report['score']} / 100")
            st.write(_score_band(report["score"]))
        st.write(
            f"Answered: **{report['answered']}** · Skipped: **{report['skipped']}** · "
            f"Question slots completed: **{report['completion_rate']}%**"
        )
        if report["category_scores"]:
            st.subheader("Average by question type")
            for category, score in report["category_scores"].items():
                st.write(f"**{category.replace('_', ' ').title()}:** {score} / 100")

        st.subheader("Answer-by-answer feedback")
        for index, entry in enumerate(report["evaluations"], start=1):
            item = entry["item"]
            evaluation = entry["evaluation"]
            with st.expander(
                f"{index}. {item['category'].replace('_', ' ').title()} — "
                f"{evaluation['score']} / 100"
            ):
                st.markdown(f"**Question:** {item['question']}")
                st.markdown(f"**Your answer:** {item['answer']}")
                st.markdown("**Rubric ratings (0–4)**")
                for dimension, rating in evaluation["ratings"].items():
                    if rating is not None:
                        st.write(f"- {dimension.replace('_', ' ').title()}: {rating}")
                if evaluation["evidence"]:
                    st.markdown("**Evidence considered**")
                    for evidence in evaluation["evidence"]:
                        st.write(f"- {evidence}")
                if evaluation["strengths"]:
                    st.markdown("**What worked**")
                    for strength in evaluation["strengths"]:
                        st.write(f"- {strength}")
                if evaluation["improvements"]:
                    st.markdown("**Try improving**")
                    for improvement in evaluation["improvements"]:
                        st.write(f"- {improvement}")
                if evaluation["improved_answer"]:
                    st.markdown("**Example answer structure**")
                    st.write(evaluation["improved_answer"])
                if evaluation["practice_topic"]:
                    st.markdown(f"**Practice next:** {evaluation['practice_topic']}")

        topics: list[str] = []
        for entry in report["evaluations"]:
            topic = entry["evaluation"]["practice_topic"]
            if topic and topic not in topics:
                topics.append(topic)
        if topics:
            st.subheader("Prioritized practice topics")
            for topic in topics[:3]:
                st.write(f"- {topic}")
        st.caption(
            "These rubric scores are indicative practice feedback, not validated "
            "measures of ability or employability."
        )

    if st.button("Delete data and start a new interview", type="primary"):
        _clear_interview()
        st.rerun()


def main() -> None:
    _state_defaults()
    step = st.session_state["step"]
    if step == "setup":
        _setup_screen()
    elif step == "profile":
        _profile_screen()
    elif step == "interview":
        if (
            st.session_state["current_question"] is None
            and not st.session_state["interview_done"]
            and "question_error" not in st.session_state
        ):
            if not _create_next_question():
                st.error(st.session_state.get("question_error", "Could not create a question."))
        _interview_screen()
    else:
        _report_screen()


if __name__ == "__main__":
    main()
