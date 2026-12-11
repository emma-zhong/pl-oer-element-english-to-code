# Cook County housing example

This question uses Cook County property-sales data to demonstrate nested aggregation.
Students describe a grouped analysis, name the intermediate result, and count the rows
of that result. The generated SQL is visible but read-only in this example.

The question has two author-selectable variants:

- `task_a` counts property classes meeting garage, sale-count, and average-size
  conditions. Its bundled-data result is `4`.
- `task_b` counts neighborhoods meeting central-air, sale-count, and total-price
  conditions. Its bundled-data result is `10`.

Choose a variant through the `problem_variant` preference in `info.json` or in an
assessment question entry. To adapt the question, update `question.html`, the reference
queries in `server.py`, and the schema, canonical dictionary, intent specification, and
CSV under `serverFilesQuestion/`.
