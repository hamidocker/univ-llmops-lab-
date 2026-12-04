import json
from pathlib import Path

cfg = json.loads(Path("config/settings.json").read_text())
passed = (
    cfg.get("enforce_acl") is True
    and cfg.get("exclude_archived") is True
    and Path(cfg.get("prompt_file", "")).is_file()
)
print("RELEASE GATE:", "APPROVED" if passed else "BLOCKED — Fix config/settings.json!")
raise SystemExit(0 if passed else 1)
