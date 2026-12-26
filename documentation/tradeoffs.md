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
