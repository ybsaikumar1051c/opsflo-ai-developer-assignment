# Production improvements

## Task 1

1. **Measure accuracy** on a labelled set of real complaints, and re-run it whenever the
   prompt or model changes.
2. **Human review** of High-priority, Unknown and rule-classified records.
3. **Re-classify fallback records** once the LLM is available again.
4. **Equipment context**: capture a machine ID and use its criticality and history when
   setting the priority.
5. **API with authentication** in place of the command line, and PostgreSQL in place of SQLite.
6. **Monitoring** of fallback rate, latency, API errors and cost.
7. **Privacy**: remove personal data before calling the external API.
8. **Alerts** to the maintenance team for High-priority complaints.

## Task 4

1. **Evaluation set** of questions with known answers, to measure retrieval and
   faithfulness and to tune chunk size, number of chunks and cut-off.
2. **Better retrieval**: combine keyword and vector search, and re-rank the results.
3. **Answer verification**: a second check that each claim is supported by its citation.
4. **More formats**: PDF and Word manuals, with page numbers in citations.
5. **Document versioning and access control**, so users see current, permitted documents.
6. **Incremental indexing** that re-embeds only changed documents.
7. **Conversation history** for follow-up questions.
8. **Structured log storage** with rotation, in place of one growing JSON file.
