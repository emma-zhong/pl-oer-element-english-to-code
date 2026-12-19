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
asynchronous job proxy. The element now also supports direct OpenAI-compatible
chat-completions endpoints for local development or production. SQL is the primary
tested mode. A pandas adapter is also included.

> **Polars is not supported.** The Polars adapter does not currently work, even when
> the package is installed. Do not use `output-mode="polars"`.

## Run locally

Requirements:

- Docker with Docker Compose
- An OpenAI-compatible chat-completions endpoint and API key, or a deployed job proxy
- Outbound HTTPS access from PrairieLearn to the selected service

The direct transport sends standard `model` and `messages` fields to a configured
chat-completions URL. The job-proxy transport uses the existing asynchronous
`/v1/jobs/...` API and keeps provider credentials, rate limits, and generation limits
in a separately deployed service. This repository does not include or start that
proxy.

No separate autograder container is required.

Create a private environment file:

```bash
cp .devcontainer/.env.example .devcontainer/.env
```

The example file defaults to direct mode. Set its API URL, key, and model:

```text
ENGLISH_TO_SQL_TRANSPORT=openai_compatible
ENGLISH_TO_SQL_BASE_URL=https://api.openai.com/v1
ENGLISH_TO_SQL_API_KEY=replace-with-your-private-api-key
ENGLISH_TO_SQL_MODEL=gpt-4.1-mini
```

To use the asynchronous proxy locally instead, set `ENGLISH_TO_SQL_TRANSPORT` to
`job_proxy` and provide `ENGLISH_TO_SQL_PROXY_URL` and
`ENGLISH_TO_SQL_PROXY_TOKEN`.

Start PrairieLearn:

```bash
docker compose --env-file .devcontainer/.env \
  -f .devcontainer/docker-compose.yml up
```

Open <http://localhost:3000>, select **Examples**, and open **Example Questions**.
Stop PrairieLearn with the same command, replacing `up` with `down`.

After changing `.env`, recreate the container so it receives the new values:

```bash
docker compose --env-file .devcontainer/.env \
  -f .devcontainer/docker-compose.yml up -d --force-recreate
```

## Configure a hosted course

The element loads the first `llm_config.json` it finds in this order:

1. `serverFilesQuestion/llm_config.json`, for a question-specific override
2. `serverFilesCourse/llm_config.json`, for the course default
3. Environment variables, primarily for local Docker development

For a direct OpenAI-compatible endpoint, use:

```json
{
  "transport": "openai_compatible",
  "api_url": "https://api.openai.com/v1/chat/completions",
  "api_key": "replace-with-your-private-api-key",
  "model": "gpt-4.1-mini"
}
```

`base_url` can replace `api_url`; the element appends `/chat/completions` to it.

For the asynchronous job proxy, use:

```json
{
  "transport": "job_proxy",
  "proxy_url": "https://YOUR_PROXY_HOST",
  "token": "replace-with-your-private-proxy-token",
  "model": "gpt-4.1-mini"
}
```

The repository includes `serverFilesCourse/llm_config.json.example` and question-level
examples. Actual `llm_config.json` files and `.devcontainer/.env` are ignored here to
protect credentials. Supply an actual config only through a private course deployment,
and never commit an API key or proxy token to a public repository.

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
