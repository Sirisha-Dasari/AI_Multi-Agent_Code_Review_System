import os
from datetime import datetime
from typing import Callable, Dict

import streamlit as st
from dotenv import load_dotenv
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


load_dotenv()


SAMPLE_SNIPPETS = {
    "Python: bug-prone login": """def login(user, password):
    if user == "admin" and password == "admin123":
        return True
    if user == "admin":
        return True
    return False
""",
    "Python: inefficient loop": """def find_duplicates(items):
    duplicates = []
    for i in range(len(items)):
        for j in range(i + 1, len(items)):
            if items[i] == items[j] and items[i] not in duplicates:
                duplicates.append(items[i])
    return duplicates
""",
    "JavaScript: readability issues": """function calc(a,b,c,d){if(a>0){if(b>0){return a+b+c+d}else{return a+b}}else{return 0}}""",
}


def inject_styles() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at 15% 0%, #e8f1ff 0%, #f4f8ff 35%, #fffaf2 100%);
        }
        .hero {
            border: 1px solid #d6e2ff;
            border-radius: 14px;
            background: linear-gradient(110deg, #ffffff 0%, #eef5ff 48%, #fff5e8 100%);
            padding: 1rem 1.2rem;
            margin-bottom: 0.8rem;
        }
        .hero-title {
            color: #1e3663;
            font-size: 1.4rem;
            font-weight: 700;
            margin: 0;
        }
        .hero-sub {
            color: #45608a;
            margin: 0.2rem 0 0 0;
        }
        .flow-box {
            border: 1px dashed #95afe3;
            border-radius: 10px;
            background: #ffffffd9;
            padding: 0.8rem 1rem;
            margin-bottom: 0.8rem;
        }
        .flow-box p {
            margin: 0.25rem 0;
            color: #2f4f7a;
            font-weight: 500;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def build_report_markdown(results: Dict[str, str], language: str, focus: str) -> str:
    timestamp = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    return (
        f"# AI Multi-Agent Code Review Report\n\n"
        f"- Generated at: {timestamp}\n"
        f"- Language: {language}\n"
        f"- Focus: {focus}\n\n"
        f"## Bug Agent\n\n{results['Bug Agent']}\n\n"
        f"## Readability Agent\n\n{results['Readability Agent']}\n\n"
        f"## Performance Agent\n\n{results['Performance Agent']}\n\n"
        f"## Final Summary\n\n{results['Final Summary']}\n"
    )


def render_summary_metrics(results: Dict[str, str]) -> None:
    full_text = "\n".join(results.values()).lower()
    high_hits = full_text.count("high")
    medium_hits = full_text.count("medium")
    low_hits = full_text.count("low")

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Agents Run", 3)
    c2.metric("High Severity Mentions", high_hits)
    c3.metric("Medium Severity Mentions", medium_hits)
    c4.metric("Low Severity Mentions", low_hits)


def get_llm() -> ChatOpenAI:
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError("GROQ_API_KEY is not set. Add it to your .env file or environment.")

    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    base_url = os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1")
    return ChatOpenAI(api_key=api_key, model=model, base_url=base_url, temperature=0.2)


def run_specialized_review(
    llm: ChatOpenAI,
    role_name: str,
    role_instruction: str,
    code_snippet: str,
    language: str,
    focus: str,
) -> str:
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are a senior code reviewer working in a multi-agent review system. "
                "Return concise, practical findings.",
            ),
            (
                "human",
                "Reviewer role: {role_name}\n"
                "Role instruction: {role_instruction}\n"
                "Language: {language}\n"
                "Additional focus: {focus}\n\n"
                "Code:\n{code_snippet}\n\n"
                "Output format:\n"
                "1) Top findings (3-5 bullets)\n"
                "2) Severity (High/Medium/Low) for each finding\n"
                "3) Suggested fixes\n"
                "4) One short improved-code recommendation",
            ),
        ]
    )

    chain = prompt | llm
    response = chain.invoke(
        {
            "role_name": role_name,
            "role_instruction": role_instruction,
            "language": language,
            "focus": focus,
            "code_snippet": code_snippet,
        }
    )
    return response.content if hasattr(response, "content") else str(response)


def run_final_synthesis(llm: ChatOpenAI, code_snippet: str, reviews: Dict[str, str]) -> str:
    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                "You are the lead reviewer. Merge multi-agent findings into one clean review summary.",
            ),
            (
                "human",
                "Code:\n{code_snippet}\n\n"
                "Bug Agent Review:\n{bug_review}\n\n"
                "Readability Agent Review:\n{readability_review}\n\n"
                "Performance Agent Review:\n{performance_review}\n\n"
                "Create final output with:\n"
                "1) Prioritized action list\n"
                "2) Most critical risk\n"
                "3) Quick wins\n"
                "4) Refactor recommendation",
            ),
        ]
    )

    chain = prompt | llm
    response = chain.invoke(
        {
            "code_snippet": code_snippet,
            "bug_review": reviews["Bug Agent"],
            "readability_review": reviews["Readability Agent"],
            "performance_review": reviews["Performance Agent"],
        }
    )
    return response.content if hasattr(response, "content") else str(response)


def run_multi_agent_review(code_snippet: str, language: str, focus: str) -> Dict[str, str]:
    return run_multi_agent_review_with_progress(code_snippet, language, focus, None)


def run_multi_agent_review_with_progress(
    code_snippet: str,
    language: str,
    focus: str,
    progress_cb: Callable[[str], None] | None,
) -> Dict[str, str]:
    llm = get_llm()

    if progress_cb:
        progress_cb("Running Bug Agent")

    bug_review = run_specialized_review(
        llm,
        role_name="Bug Agent",
        role_instruction="Focus on defects, incorrect logic, security vulnerabilities, edge-case failures.",
        code_snippet=code_snippet,
        language=language,
        focus=focus,
    )

    if progress_cb:
        progress_cb("Running Readability Agent")

    readability_review = run_specialized_review(
        llm,
        role_name="Readability Agent",
        role_instruction="Focus on naming, structure, maintainability, comments, and clarity.",
        code_snippet=code_snippet,
        language=language,
        focus=focus,
    )

    if progress_cb:
        progress_cb("Running Performance Agent")

    performance_review = run_specialized_review(
        llm,
        role_name="Performance Agent",
        role_instruction="Focus on complexity, bottlenecks, memory/cpu usage, and optimization opportunities.",
        code_snippet=code_snippet,
        language=language,
        focus=focus,
    )

    reviews = {
        "Bug Agent": bug_review,
        "Readability Agent": readability_review,
        "Performance Agent": performance_review,
    }

    if progress_cb:
        progress_cb("Generating final synthesis")

    reviews["Final Summary"] = run_final_synthesis(llm, code_snippet, reviews)

    return reviews


def main() -> None:
    st.set_page_config(page_title="AI Multi-Agent Code Review System", layout="wide")
    inject_styles()

    st.markdown(
        """
        <div class="hero">
            <p class="hero-title">AI Multi-Agent Code Review System</p>
            <p class="hero-sub">Three specialized AI reviewers plus one synthesis agent for high-quality code feedback.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.caption("Stack: Python, LangChain, Groq API")

    st.markdown("### Linear Flow")
    st.markdown(
        """
        <div class="flow-box">
            <p>1. Paste code snippet or load a quick sample</p>
            <p>2. Select language and review focus</p>
            <p>3. Run multi-agent review</p>
            <p>4. Inspect agent tabs and download report</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("### Quick Samples")
    sample_cols = st.columns(3)
    sample_labels = list(SAMPLE_SNIPPETS.keys())
    for idx, label in enumerate(sample_labels):
        if sample_cols[idx].button(label, use_container_width=True):
            st.session_state["code_snippet"] = SAMPLE_SNIPPETS[label]

    col1, col2 = st.columns([2, 1])
    with col1:
        language = st.selectbox(
            "Programming language",
            options=["Python", "JavaScript", "Java", "C++", "Go", "TypeScript", "Other"],
        )
    with col2:
        focus = st.selectbox(
            "Review focus",
            options=["General", "Security", "Performance", "Maintainability"],
        )

    code_snippet = st.text_area(
        "Paste code to review",
        key="code_snippet",
        height=320,
        placeholder="def add(a,b):\n    return a+b",
    )

    if st.button("Run Multi-Agent Review", type="primary"):
        if not code_snippet.strip():
            st.warning("Please paste a code snippet first.")
            return

        try:
            with st.status("Multi-agent review in progress...", expanded=True) as status:
                def update_progress(step: str) -> None:
                    status.write(step)

                results = run_multi_agent_review_with_progress(code_snippet, language, focus, update_progress)
                status.update(label="Review completed", state="complete")

            render_summary_metrics(results)

            tabs = st.tabs(["Bug Agent", "Readability Agent", "Performance Agent", "Final Summary"])
            with tabs[0]:
                st.markdown(results["Bug Agent"])
            with tabs[1]:
                st.markdown(results["Readability Agent"])
            with tabs[2]:
                st.markdown(results["Performance Agent"])
            with tabs[3]:
                st.markdown(results["Final Summary"])

            report_md = build_report_markdown(results, language, focus)
            st.download_button(
                "Download Review Report (.md)",
                data=report_md,
                file_name="multi_agent_code_review_report.md",
                mime="text/markdown",
            )

        except ValueError as exc:
            st.error(str(exc))
        except Exception as exc:
            st.error(f"Groq API error: {exc}")


if __name__ == "__main__":
    main()
