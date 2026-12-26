# Architecture

## Task 1: Intelligent Maintenance Agent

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
