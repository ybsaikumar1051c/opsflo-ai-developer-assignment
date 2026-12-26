# Assumptions

## Task 1

- Complaints are in English, and each one gets a single category.
- An overheating motor or a burning smell from it counts as Electrical.
- If a machine has stopped and nobody says why, the category is Unknown but the priority is still High.
- Damaged wiring is always High because someone could get hurt.
- Unusual noise is Medium unless the complaint says it is minor.
- The program only knows what is written in the complaint. It doesn't know how important that machine is to production.
- There is one user on one computer, so SQLite is enough.
- Complaints don't contain anything confidential, since they are sent to Gemini.

## Task 4

- The documents are correct. The assistant doesn't question them.
- If the documents don't have the answer, saying so is better than answering from general knowledge.
- Everything is in English and in plain text files.
- There are only a few documents, so rebuilding the whole index after a change is fine.
- Each question is separate from the one before.
