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
