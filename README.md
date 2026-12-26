# OpsFlo AI Developer Intern Assignment

This repo has my two tasks for the OpsFlo technical assessment:

- [Task 1 - Intelligent Maintenance Agent](task-1-maintenance-agent/): takes a maintenance complaint, works out the category and priority, and saves it to a database.
- [Task 4 - RAG Assistant](task-4-rag-assistant/): answers maintenance questions from a small set of documents, and says so when the answer isn't in them.

Both are Python programs that run in the terminal and use Gemini as the LLM. There is also a simple web page (`app.py`) for trying them in a browser. Task 1 stores data in SQLite. Task 4 uses LangChain and ChromaDB.

## Setup

You need Python 3.10 or newer and a Gemini API key (free from [Google AI Studio](https://aistudio.google.com/apikey)).

```
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

On Mac/Linux, activate with `source venv/bin/activate`.

Then, in each task folder, copy `.env.example` to `.env` and put your key in it.

## Running

```
cd task-1-maintenance-agent
python main.py
```

Task 4 works the same way from its own folder. To run the tests, use `python -m pytest` inside either folder. They don't need an API key.

### Web page

From the main folder:

```
streamlit run app.py
```

It uses the key from `task-1-maintenance-agent/.env`. Each visitor only sees their own complaints, and there is a limit on requests because the page is meant to be public. Its tests run with `python -m pytest tests` from the main folder.

If you just want to see what the programs do, look in the `sample_inputs` and `sample_outputs` folders. The outputs are from real runs.

## Folders

```
task-1-maintenance-agent/
task-4-rag-assistant/
documentation/
app.py                  (web page for both tasks)
tests/                  (tests for the web page)
requirements.txt        (covers everything)
```

## Notes on the design

- [Architecture](documentation/architecture.md)
- [Assumptions](documentation/assumptions.md)
- [Trade-offs](documentation/tradeoffs.md)
- [What I would improve for production](documentation/production_improvements.md)
