from rebug.adapters import load_events_json
from rebug.replay import ReplayConfig, replay_events
from rebug.fingerprint import fingerprint_state


def test_same_input_same_hash(tmp_path):
    events_path = tmp_path / "events.json"
    events_path.write_text(
        '[{"timestamp":"t","type":"A","payload":{}},{"timestamp":"t2","type":"A","payload":{}}]',
        encoding="utf-8",
    )

    events = load_events_json(events_path)
    cfg = ReplayConfig(emit_cycle_hashes=False)

    r1 = replay_events(events, cfg)
    r2 = replay_events(events, cfg)

    assert fingerprint_state(r1.state) == fingerprint_state(r2.state)
