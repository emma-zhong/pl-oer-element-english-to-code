# English to Code

English to Code is a PrairieLearn element that turns a student's English data-analysis
plan into generated code and a result preview. Students can review the code before it
is graded by its output.

This project was developed at the University of California, Berkeley through the STAR
Assessments for Mastery Learning course. Go Bears 🐻

- [STAR project slide deck](https://docs.google.com/presentation/d/1KWZ33PbI-q3BZpCrBtLpXyHHr3IE2aNnRuWfWk1xBgE/edit?usp=sharing)
- Element: `elements/english-to-code`
- Course instance: **Examples**
- Assessment: **Example Questions**

![Customer-spending example](questions/english-to-sql-transactions/screenshot0.png)

## How it works

1. The student writes an English analysis plan.
2. **Generate SQL** maps the plan to an instructor-authored dictionary and generates
   code.
3. PrairieLearn displays the generated code and a result preview.
4. Generating again replaces the previous code. **Save & Grade** grades the code that
   is currently visible without regenerating it.

The model never receives the reference answer, expected result, grading feedback,
hidden tests, or original question text.

## Included questions

- `questions/english-to-sql-transactions`: customer-spending tutorial and editable SQL.
- `questions/english-to-sql-cook-county-housing`: nested aggregation over Cook County
  property sales, with `task_a` and `task_b` variants and read-only generated SQL.

## Current support

The Fall 2026 user study used OpenAI `gpt-4.1-mini` through a separately deployed
asynchronous job proxy. This proxy is not a standard OpenAI-compatible provider
endpoint. SQL is the primary tested mode. A pandas adapter is also included.

> **Polars is not supported.** The Polars adapter does not currently work, even when
> the package is installed. Do not use `output-mode="polars"`.

## Run locally

Requirements:

- Docker with Docker Compose
- A deployed asynchronous job proxy and a token issued by that proxy
- Outbound HTTPS access from PrairieLearn to the proxy

This repository does not include or start the proxy. The proxy must be deployed
separately and be reachable from PrairieLearn, typically through a cloud-hosted URL
in production. Standard provider endpoints such as `https://api.openai.com/v1` and
`https://api.anthropic.com/v1/` are not drop-in replacements: the element submits and
polls jobs through the proxy's `/v1/jobs/...` API. Provider API keys belong in the
proxy deployment, not in PrairieLearn's environment file.

No separate autograder container is required.

Create a private environment file:

```bash
cp .devcontainer/.env.example .devcontainer/.env
```

Set these values in `.devcontainer/.env`:

```text
ENGLISH_TO_SQL_PROXY_URL=https://YOUR_PROXY_HOST
ENGLISH_TO_SQL_PROXY_TOKEN=replace-with-your-private-token
ENGLISH_TO_SQL_MODEL=gpt-4.1-mini
```

Start PrairieLearn:

```bash
docker compose --env-file .devcontainer/.env \
  -f .devcontainer/docker-compose.yml up
```

Open <http://localhost:3000>, select **Examples**, and open **Example Questions**.
Stop PrairieLearn with the same command, replacing `up` with `down`.

If the element reports `Code generation is not configured`, PrairieLearn did not
receive a nonempty `ENGLISH_TO_SQL_PROXY_URL` or `ENGLISH_TO_SQL_PROXY_TOKEN`.
Check those exact variable names and recreate the container after changing `.env`:

```bash
docker compose --env-file .devcontainer/.env \
  -f .devcontainer/docker-compose.yml up -d --force-recreate
```

Never commit `.devcontainer/.env`, `llm_config.json`, an API key, or a proxy token.

## Create a question

Copy one of the example question directories and give it a descriptive name and a
fresh UUID. Each question provides:

- CSV data in `serverFilesQuestion/`
- `database_schema.json` for tables and columns
- `canonical_dictionary.yml` for supported operations and modifiers
- `query_intents.yml` for question-specific interpretation rules
- a reference implementation in `server.py`

Add the element to `question.html`:

```html
<english-to-code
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
</english-to-code>
```

Answer names must be unique within a question.

## Safety and grading

- Only SQLite `SELECT` and `WITH` queries are accepted.
- SQLite authorizer callbacks reject writes and other non-read operations.
- Execution, query-size, result-row, and preview limits are enforced.
- pandas runs through a restricted interpreter that rejects imports, arbitrary calls,
  file access, and network access.
- Grading compares result values and multiplicity rather than exact code text. Row
  order and column names are ignored.
- Logs may contain student plans and generated code, so instructors should follow
  their institution's student-data policies.
