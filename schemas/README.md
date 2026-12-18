# Actor input and output schemas

One folder per DataEngine Actor. The files match the Actor's current published build.

- `input_schema.json` is what the Input tab in Apify Console shows.
- `output_schema.json` lists the records a successful run stores, such as `OUTPUT` or `results.csv`.
- `dataset_schema.json`, where present, describes the single manifest row in the default dataset.
- `validation_schema.json`, where present, is the stricter schema the Actor applies to every input. It documents the exact keys inside array items, such as `companies[]`, `products[]`, `imports[]` and `apps[]`, and the allowed values, such as the `focus` categories. An input must satisfy both schemas.

Validate your own input before you start a paid run:

```bash
pip install jsonschema
python -c "import json,jsonschema,sys; s=json.load(open(sys.argv[1])); jsonschema.validate(json.load(open(sys.argv[2])), s); print('ok')" \
  schemas/b2b-hiring-intent-finder/validation_schema.json my-input.json
```
