# simple_bug example

This example demonstrates `run` and `compare`.

## Run

```bash
rebug run events.json
```

## Compare

```bash
rebug compare events_prod.json events_local.json
```

Expected: `DRIFT` (last event payload differs).
