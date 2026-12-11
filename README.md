# English to Code

English to Code is a PrairieLearn element that turns a student's English data-analysis
plan into editable code. The element first maps the student's wording to an
instructor-authored canonical dictionary, then asks a language model to generate code
from the validated plan. Students can inspect the generated code and a result preview
before submitting it for result-based grading.

This project was developed at the University of California, Berkeley through the STAR
Assessments for Mastery Learning course. Go Bears!

- [STAR project slide deck](https://docs.google.com/presentation/d/1KWZ33PbI-q3BZpCrBtLpXyHHr3IE2aNnRuWfWk1xBgE/edit?usp=sharing)
- Customer-spending example: `questions/english-to-sql-transactions`
- Cook County housing example: `questions/english-to-sql-cook-county-housing`
- Example assessment: **English to Code Element Examples**

## Example preview

![Customer-spending English-to-SQL question](questions/english-to-sql-transactions/screenshot0.png)

## Student workflow

1. The student writes an English analysis plan using the operations supported by the
   question's canonical dictionary.
2. **Generate SQL** sends the plan through two model stages: dictionary mapping and
   code generation.
3. The generated code remains visible and editable, and PrairieLearn displays a
   result preview.
4. Generating again replaces the existing generated code and any student edits.
5. **Save & Grade** grades the code currently visible in the editor without
   regenerating it.

The model does not receive the reference code, expected output, grading result, hidden
tests, or original assignment text. Grading compares result values and multiplicity,
not exact code text.

## Tested model and supported modes

The Fall 2026 user study used OpenAI `gpt-4.1-mini` through an OpenAI-compatible
asynchronous proxy. The included examples and assessment demonstrate the SQL mode.
The implementation also contains a pandas adapter.

> **Known limitation:** The Polars adapter does not work and is not supported in this
> release. Do not author questions with `output-mode="polars"`. Installing the Polars
> package alone does not make this adapter functional.

## Requirements

- Docker with Docker Compose
- An OpenAI-compatible generation proxy that implements the job API expected by the
  element
- A private proxy token
- Outbound HTTPS from the PrairieLearn container to the proxy

The proxy holds the OpenAI credential and enforces generation limits. The browser
communicates only with PrairieLearn and never receives the OpenAI key or proxy token.
This repository does not require a separate autograder container.

## Run the example course

Copy the environment template and insert your own proxy URL and token:

```bash
cp .devcontainer/.env.example .devcontainer/.env
```

Keep the tested model unless you intentionally want to evaluate another model:

```text
ENGLISH_TO_SQL_PROXY_URL=https://YOUR_PROXY_HOST
ENGLISH_TO_SQL_PROXY_TOKEN=replace-with-your-private-token
ENGLISH_TO_SQL_MODEL=gpt-4.1-mini
```

Start PrairieLearn from the repository root:

```bash
docker compose --env-file .devcontainer/.env \
  -f .devcontainer/docker-compose.yml up
```

Open <http://localhost:3000>, select the **English to Code Examples** course instance,
and open the example assessment. Stop PrairieLearn with:

```bash
docker compose --env-file .devcontainer/.env \
  -f .devcontainer/docker-compose.yml down
```

Never commit `.devcontainer/.env`, `llm_config.json`, an OpenAI API key, or a proxy
token. If hosted PrairieLearn cannot pass environment variables to question code, copy
`llm_config.json.example` to `llm_config.json` inside the question's
`serverFilesQuestion` directory and provide the same values there. Keep that populated
file private and outside this public repository.

## Authoring a question

Copy `questions/english-to-sql-transactions` and give the new directory a descriptive
name and a fresh question UUID. Each question supplies:

1. One or more CSV files in `serverFilesQuestion/`.
2. `database_schema.json`, describing the tables, columns, and CSV sources.
3. `canonical_dictionary.yml`, defining allowed operations and modifiers.
4. `query_intents.yml`, defining question-specific interpretations and controlled
   failures.
5. A server-side reference implementation in `server.py`.

Use the element in `question.html`:

```html
<pl-intent-console-dictionary
  answers-name="customer_count"
  database-schema="database_schema.json"
  input-modes="english"
  output-mode="sql"
  dictionary="canonical_dictionary.yml"
  intent-spec="query_intents.yml"
  reference-name="reference_sql"
  generated-code-editable="true"
  max-runs="10"
  row-limit="20"
  weight="1">
</pl-intent-console-dictionary>
```

Answer names must be unique within a question. For pandas questions, set
`output-mode="pandas"`, preload tables through the same schema mechanism, and make the
reference program assign its final DataFrame to `result`. Do not use the nonfunctional
Polars mode.

## Model boundary

The dictionary-mapping stage receives only the canonical dictionary and the student's
plan. The code-generation stage receives only:

- the configured schema;
- the selected output mode;
- the instructor intent specification; and
- the validated normalized plan and recognized operations and modifiers.

The translator should preserve the student's expressed logic rather than repairing it
from grading information. Keep reference code, expected results, hidden tests, original
question text, and grading feedback outside both model requests.

## Execution, grading, and safety

- SQL is limited to `SELECT` and `WITH` queries in an in-memory SQLite database.
- SQLite authorizer callbacks reject writes and other non-read operations.
- Query length, instruction, column, result-row, and preview limits constrain
  execution.
- pandas runs through a restricted AST evaluator that rejects imports, arbitrary
  calls, callbacks, file access, and network access.
- Student and reference results are compared by row values and multiplicity. Column
  labels and row order are currently ignored.
- Preview limits are independent from grading limits.

The element writes diagnostic events to `/tmp/pl-intent-console-dictionary.log` by
default. Logs exclude credentials, authorization headers, system prompts, reference
code, and reference rows, but they can contain student plans, dictionary mappings, and
generated code. Apply the institution's student-data access and retention policy.

## Repository contents

- `elements/pl-intent-console-dictionary/`: element controller, template, JavaScript,
  CSS, and PrairieLearn registration.
- `questions/english-to-sql-transactions/`: complete CSV-backed SQL example.
- `questions/english-to-sql-cook-county-housing/`: nested-aggregation housing example
  with two configurable task variants.
- `courseInstances/Example/`: an assessment containing every packaged example.
- `.devcontainer/`: reproducible local PrairieLearn configuration.

The example's reference result is `6`. An incorrect row-level filter produces `2`, so
the bundled data distinguishes filtering transactions from aggregating spending per
customer.
