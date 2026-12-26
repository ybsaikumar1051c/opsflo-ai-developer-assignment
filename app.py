"""Web page for both tasks. Run with: streamlit run app.py"""

import importlib.util
import sys
import tempfile
import time
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).parent
TASK_1 = ROOT / "task-1-maintenance-agent"
TASK_4 = ROOT / "task-4-rag-assistant"

# The page is public, so limit how much of the free LLM quota can be used.
MAX_REQUESTS_PER_VISITOR = 20
MAX_REQUESTS_PER_DAY = 200


@st.cache_resource
def load_task(name: str, folder: str):
    """Import a task's main.py. Both files are called main, so each gets its own name."""
    if folder not in sys.path:
        sys.path.append(folder)
    spec = importlib.util.spec_from_file_location(name, Path(folder) / "main.py")
    module = importlib.util.module_from_spec(spec)
    # Pydantic looks the module up by name when it builds the models.
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


@st.cache_resource(show_spinner="Loading the documents (slower the first time)...")
def load_vector_store():
    load_task("task_4_main", str(TASK_4))
    from embeddings import LocalEmbeddings
    from vector_store import open_vector_store

    return open_vector_store(LocalEmbeddings())


@st.cache_resource
def daily_usage() -> dict:
    """Shared by all visitors; starts again when the app restarts."""
    return {"day": "", "count": 0}


def request_allowed() -> bool:
    usage = daily_usage()
    today = time.strftime("%Y-%m-%d")
    if usage["day"] != today:
        usage.update(day=today, count=0)
    used = st.session_state.get("requests", 0)
    if used >= MAX_REQUESTS_PER_VISITOR or usage["count"] >= MAX_REQUESTS_PER_DAY:
        st.warning("The request limit for this demo has been reached. Please try again later.")
        return False
    st.session_state["requests"] = used + 1
    usage["count"] += 1
    return True


def visitor_database() -> Path:
    """Each visitor gets a temporary database, so they only see their own complaints."""
    if "db_dir" not in st.session_state:
        # Kept in the session: the folder is deleted when the object is discarded.
        st.session_state["db_dir"] = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
    return Path(st.session_state["db_dir"].name) / "maintenance.db"


def show_maintenance_agent() -> None:
    task = load_task("task_1_main", str(TASK_1))
    database = visitor_database()

    st.write("Describe an equipment problem to get its category and priority.")
    with st.form("complaint_form"):
        text = st.text_area(
            "Complaint",
            placeholder="Conveyor belt is making noise",
            max_chars=task.MAX_COMPLAINT_LENGTH,
        )
        submitted = st.form_submit_button("Submit complaint")

    if submitted:
        if len(text.strip()) < 3:
            st.error("Please describe the problem in a few words.")
        elif request_allowed():
            with st.spinner("Classifying..."):
                record = task.process_complaint(text, db_path=database)
            category, priority = st.columns(2)
            category.metric("Category", record.category.value)
            priority.metric("Priority", record.priority.value)
            st.text(record.explanation)
            if record.classified_by == "rules":
                st.info("The LLM was not available, so keyword rules were used.")
            st.json(record.model_dump(mode="json"))

    records = task.list_complaints(database)
    if records:
        st.subheader("Saved complaints")
        st.dataframe([r.model_dump(mode="json") for r in records], hide_index=True)
        st.caption("Read back from SQLite. Only you can see these, and they are temporary.")


def show_rag_assistant() -> None:
    task = load_task("task_4_main", str(TASK_4))

    st.write("Ask a maintenance question. Answers come only from the sample documents.")
    with st.form("question_form"):
        question = st.text_input(
            "Question", placeholder="Why is the conveyor belt vibrating?", max_chars=500
        )
        submitted = st.form_submit_button("Ask")

    if submitted:
        if not question.strip():
            st.error("Please enter a question.")
        elif request_allowed():
            store = load_vector_store()
            with st.spinner("Searching the documents..."):
                entry = task.ask(store, question.strip())
            show_answer(entry)

    with st.expander("Read the documents"):
        for path in sorted((TASK_4 / "documents").glob("*.txt")):
            st.markdown(f"**{path.name}**")
            st.text(path.read_text(encoding="utf-8"))


def show_answer(entry) -> None:
    if entry.error:
        st.error("The LLM is not available right now. The passages found are shown below.")
    elif entry.answer.answerable:
        st.subheader("Answer")
        st.text(entry.answer.text)
        st.caption(f"Sources: {', '.join(entry.answer.cited_chunk_ids)}")
    else:
        st.warning(entry.answer.text)

    st.subheader("Retrieved chunks")
    if not entry.retrieved_chunks:
        st.write("Nothing in the documents was similar enough to the question.")
    for chunk in entry.retrieved_chunks:
        with st.expander(f"{chunk.chunk_id} (similarity {chunk.similarity:.3f})"):
            st.text(chunk.text)


def main() -> None:
    st.set_page_config(page_title="Maintenance Assistant", page_icon="🔧")
    # Online, the key comes from the host's secrets. Locally, from Task 1's .env file.
    load_dotenv(TASK_1 / ".env")

    st.title("Maintenance Assistant")
    st.caption("Demo for the OpsFlo AI Developer assessment. Don't enter confidential information.")
    agent_tab, rag_tab = st.tabs(["Maintenance Agent", "RAG Assistant"])
    with agent_tab:
        show_maintenance_agent()
    with rag_tab:
        show_rag_assistant()


main()
