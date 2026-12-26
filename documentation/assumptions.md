# Assumptions

## Task 1

- Each complaint is in English and gets exactly one category: Electrical, Mechanical,
  Sensor or Unknown.
- Motor overheating or a burning smell counts as Electrical, as in the reference guide.
- A stopped machine with no stated cause is Unknown, but still High priority.
- Damaged wiring is always High because it is a safety hazard.
- Unusual noise is Medium unless the complaint calls it minor.
- Priority is based only on what the complaint says; the agent does not know how critical
  the machine is.
- SQLite and a single local user are sufficient for this demonstration.
- Complaints contain no confidential data, because they are sent to an external API.

## Task 4

- The documents were written for this project and are treated as the source of truth.
- A question the documents do not answer should be refused, not answered from general
  knowledge.
- Documents and questions are in English, and documents are plain text.
- The document set is small enough to re-embed completely when any document changes.
- Each question stands alone; there is no conversation history.
