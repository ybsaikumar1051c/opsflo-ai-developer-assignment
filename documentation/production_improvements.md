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
