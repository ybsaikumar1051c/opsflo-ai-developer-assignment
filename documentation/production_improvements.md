# What I would improve for production

## Task 1

The first thing would be a set of real complaints with the correct labels, to measure how often it is right. After that:

- Have a person check High and Unknown complaints, and anything classified by the backup rules.
- Record the machine ID, so the priority can depend on how critical the machine is.
- Alert the maintenance team when something is High.
- Replace the command line with an API with login, and SQLite with PostgreSQL.
- Remove personal details before sending text to an outside API.
- Track API errors, response time, cost and how often the backup rules are used.

## Task 4

Here too, testing comes first: a list of questions with known answers, used to tune the chunk size, number of chunks and cut-off properly. After that:

- Combine keyword search with vector search and re-rank the results, since the right chunk sometimes ranks low.
- Check each statement in the answer against its source.
- Support PDF and Word manuals, with page numbers in the sources.
- Keep track of document versions and who is allowed to see them.
- Only re-embed the documents that changed.
- Support follow-up questions.
- Store the logs in a database instead of one growing JSON file.
