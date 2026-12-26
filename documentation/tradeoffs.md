# Trade-offs

## Task 1

**LLM instead of only keyword rules.** The LLM copes with different wording and gives a reason. The downside is that it needs internet and the wording can change between runs. I kept the rules as a backup for when the API fails.

**One call for category and priority.** It is quicker and uses less of the free quota than two calls. The downside is that I can't tune them separately.

**gemini-3.5-flash-lite.** In a quick test it replied in about 1 second, while two bigger Flash models took 64 and 149 seconds. That was one try each, so it isn't a proper benchmark. A bigger model might do better on unclear complaints.

**SQLite instead of PostgreSQL.** There is nothing to install, but it isn't meant for many people writing at once.

**Gemini SDK instead of LangChain.** This task only makes one simple call, so LangChain would have added more than it saved.

## Task 4

**Local embeddings instead of an API.** They are free, have no quota, and the documents are embedded on the same machine. A larger model would probably rank results better.

**ONNX version of MiniLM.** ChromaDB already supports it, and it avoids installing PyTorch. The catch is having to pin the `tokenizers` version.

**ChromaDB instead of Pinecone.** It runs locally and doesn't need an account. For a lot of users or documents I would look at a hosted database.

**500 character chunks.** Small chunks make the search more exact, but some of them end up with two short topics in them.

**Checking citations in code.** This is safer than relying on the prompt alone. It could sometimes refuse a valid question that is worded strangely, which I think is better than a made-up answer about machine safety.

## Web page

**Streamlit instead of a separate frontend and API.** It is one Python file that reuses the code from both tasks. It gives less control over the design and wouldn't suit a large application.

**Temporary storage per visitor.** The page is public, so visitors shouldn't see each other's complaints. The downside is that complaints disappear when the session ends. The command-line version keeps them.
