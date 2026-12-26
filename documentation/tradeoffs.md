# Trade-offs

## Task 1

| Decision | Alternative | Reason | Cost |
|---|---|---|---|
| LLM classification | Keyword rules only | Handles varied wording and explains its decision | Needs network access; answers can vary |
| Rule-based fallback | Fail when the API is down | No complaint is lost | Fallback results are less accurate |
| One LLM call for category and priority | Two calls | Faster and uses less quota | The two cannot be tuned separately |
| `gemini-3.5-flash-lite` | Larger Flash models | Answered in about 1 s in a single trial, against 64-149 s for two larger ones | May be weaker on ambiguous complaints |
| Gemini SDK directly | LangChain | One simple call; fewer dependencies | Changing provider means editing `classifier.py` |
| SQLite | PostgreSQL | No server to set up | Not suited to many simultaneous writers |
| Command line | Web interface | The brief asks for no frontend | Less convenient for non-technical users |

## Task 4

| Decision | Alternative | Reason | Cost |
|---|---|---|---|
| Local MiniLM embeddings | Gemini or OpenAI embeddings | Free, no quota, documents are embedded locally | Less accurate than larger models |
| ONNX version of the model | `sentence-transformers` package | Avoids installing PyTorch | Needs `tokenizers` pinned below 1.0 |
| ChromaDB | Pinecone | Runs locally with no account | Not built for large multi-user loads |
| 500-character chunks | Whole documents | More precise matches | Some chunks mix two short sections |
| 5 chunks per question | 3 chunks | Keeps useful chunks that rank low | Slightly longer prompts |
| Cut-off plus citation check | Prompt instruction only | A prompt alone does not guarantee grounding | May refuse an oddly worded valid question |
| Error message when the LLM fails | Answer without the LLM | Avoids misleading answers; chunks are still shown | No answer during an outage |
