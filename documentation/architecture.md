# Architecture

## Task 1

If Gemini can't be used, the keyword rules take over, so every valid complaint is saved.

```mermaid
flowchart TD
    A[User complaint] --> B[Validate input]
    B --> C{API key set?}
    C -- yes --> D[Gemini: category + priority]
    D --> E{Matches schema?}
    E -- yes --> G[JSON record]
    E -- "no, or temporary API error" --> R{Attempts left?}
    R -- yes --> D
    R -- no --> F[Keyword rules]
    D -- "permanent API error" --> F
    C -- no --> F
    F --> G
    G --> H[(SQLite)]
    H --> I[Display result]
```

## Task 4

The top part only runs when a document or setting changes. The bottom part runs for every question.

```mermaid
flowchart TD
    subgraph Ingestion [Ingestion: only when something changes]
        A[Documents] --> B[Chunking] --> C[Local embedding model] --> D[(ChromaDB)]
    end
    subgraph Answering [Question answering]
        Q[User question] --> E[Embed with the same model] --> F[Top 5 similar chunks]
        F --> G{Any above the cut-off?}
        G -- yes --> H[Gemini: answer + cited chunks]
        H --> I{Answerable, with a valid citation?}
        I -- yes --> J[Answer with sources]
        I -- no --> K[Not enough information]
        G -- no --> K
    end
    D --> F
    J --> L[Display and log with retrieved chunks]
    K --> L
```
