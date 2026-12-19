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

The first configuration found is used as a complete configuration; values are not
merged across locations.

### Model-service configuration parameters

| Parameter | Type and requirement | Description |
| --- | --- | --- |
| `transport` | string (optional; inferred) | `openai_compatible` or `job_proxy`. Inferred from the matching URL or credential fields when omitted. |
| `model` | string (direct: required; proxy default: `"gpt-4.1-mini"`) | Model name sent to the service. |
| `api_url` | URL (direct: required unless `base_url` is set) | Exact chat-completions endpoint. |
| `base_url` | URL (direct: required unless `api_url` is set) | API base URL; `/chat/completions` is appended. |
| `api_key` | string (direct: required) | Bearer credential for the direct endpoint. |
| `proxy_url` | URL (proxy: required) | Proxy base URL; `/v1/jobs/{job_key}` is appended. |
| `token` | string (proxy: required) | Bearer credential issued by the proxy. |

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

### Local environment variables

Docker Compose maps these provider variables to the corresponding configuration fields:

| Environment variable | Required or default | `llm_config.json` field |
| --- | --- | --- |
| `ENGLISH_TO_SQL_TRANSPORT` | optional; inferred when omitted | `transport` |
| `ENGLISH_TO_SQL_MODEL` | default: `gpt-4.1-mini` in Docker Compose | `model` |
| `ENGLISH_TO_SQL_API_URL` | required for direct mode unless `ENGLISH_TO_SQL_BASE_URL` is set | `api_url` |
| `ENGLISH_TO_SQL_BASE_URL` | required for direct mode unless `ENGLISH_TO_SQL_API_URL` is set | `base_url` |
| `ENGLISH_TO_SQL_API_KEY` | required for direct mode | `api_key` |
| `ENGLISH_TO_SQL_PROXY_URL` | required for proxy mode | `proxy_url` |
| `ENGLISH_TO_SQL_PROXY_TOKEN` | required for proxy mode | `token` |
| `ENGLISH_TO_CODE_LOG_FILE` | optional; default: `/tmp/english-to-code.log` | Server log path; not part of `llm_config.json`. |

## Create a question

Copy an example question, give it a fresh UUID, and add the element to `question.html`:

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

### Element attributes

| Attribute | Type and requirement | Description |
| --- | --- | --- |
| `answers-name` | string (required) | Unique answer name; prefixes the element's saved state and telemetry. |
| `input-modes` | string (required; only `"english"`) | Student input mode. |
| `output-mode` | string (required): `"sql"`, `"pandas"`, or `"polars"` | Generated language. Polars is accepted but currently unsupported. |
| `dictionary` | string (required) | Canonical dictionary path in `serverFilesQuestion`. |
| `intent-spec` | string (required) | Instructor rule file path in `serverFilesQuestion`. |
| `data-source` | string (required unless `database-schema` is set) | Single CSV path; its basename becomes the table name. |
| `database-schema` | string (required unless `data-source` is set) | JSON schema path for one or more CSV-backed tables. |
| `reference-name` | string (optional; default: none) | Key in `data["correct_answers"]`. Without it, preview works but grading and the answer reference are disabled. |
| `generated-code-editable` | boolean (optional; default: `false`) | Lets students edit generated code. |
| `row-limit` | positive integer (optional; default: `20`) | Preview row limit; grading is capped separately at 10,000 rows. |
| `max-runs` | positive integer (optional; default: `10`) | Generation limit. Direct mode tracks it in params; proxy mode tracks it in the proxy. |
| `time-limit-minutes` | nonnegative integer (optional; default: `0`) | Countdown and telemetry limit; `0` disables it. It does not currently affect scoring. |
| `weight` | integer (optional; default: `1`) | PrairieLearn partial-score weight when grading is enabled. |
| `input-label` | string (optional; default: `"Describe your analysis plan in English"`) | Plan-input label. |
| `code-label` | string (optional; mode default) | Generated-code label; defaults to `<mode> (generated, editable)`. |

### Referenced files and server data

| Input | Requirement | Description |
| --- | --- | --- |
| CSV data | required through `data-source` or table `source` | Needs a nonempty, case-insensitively unique header. Types are inferred unless declared. |
| Canonical dictionary | required by `dictionary` | YAML `operations:` and/or `modifiers:` entries mapping unique phrases to descriptions. At least one entry is required. |
| Intent specification | required by `intent-spec` | Question-specific interpretation and output rules for the second model call. |
| Reference program | optional through `reference-name` | Set in `data["correct_answers"]`; grading compares result rows, not code text. |

### `database-schema` JSON parameters

The schema needs a nonempty `tables` array. Each table reads a CSV in
`serverFilesQuestion`.

| Parameter | Type and requirement | Description |
| --- | --- | --- |
| `tables` | array (required, nonempty) | Table objects with case-insensitively unique names. |
| `tables[].name` | string (required) | SQLite table/DataFrame name; Python modes require a safe identifier. |
| `tables[].source` | string (required) | CSV path in `serverFilesQuestion`. |
| `tables[].description` | string (optional; default: empty) | Table description supplied to the model. |
| `tables[].columns` | array (optional) | Metadata for every CSV header, in exact order. |
| `tables[].columns[].name` | string (required with `columns`) | Exact CSV header. |
| `tables[].columns[].type` | string (optional; inferred) | `INTEGER`, `REAL`, or `TEXT`. |
| `tables[].columns[].description` | string (optional; default: empty) | Column description supplied to the model. |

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
