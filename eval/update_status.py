"""Write explicit execution status, including failures, for the demo runner."""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

p = argparse.ArgumentParser()
p.add_argument("stage")
p.add_argument("status")
a = p.parse_args()
path = Path("demo/run_status.json")
data = json.loads(path.read_text()) if path.exists() else {}
data[a.stage] = a.status
data["updated_at"] = datetime.now(timezone.utc).isoformat()
data["api_cloud_spend_usd"] = 0
path.parent.mkdir(exist_ok=True)
path.write_text(json.dumps(data, indent=2) + "\n")
