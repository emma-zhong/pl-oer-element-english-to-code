# Transactions example

This question asks students to describe the operations needed to count customers
whose total spending in 2025 exceeds \$200. The bundled data is intentionally chosen
so that filtering individual transactions above \$200 gives the wrong answer.

To adapt the example, change the prompt in `question.html`, the reference query in
`server.py`, and the files under `serverFilesQuestion/`:

- `database_schema.json` defines the CSV-backed tables and columns.
- `canonical_dictionary.yml` defines the operations and modifiers students may use.
- `query_intents.yml` defines question-specific interpretation rules.
- `transactions.csv` supplies preview and grading data.

Keep the reference answer server-side. Do not include it in either model request.
