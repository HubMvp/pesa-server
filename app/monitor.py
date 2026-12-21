"""Read-only, offline checks for the lab fixture. No device I/O."""
import json
from pathlib import Path

def summarize(msg):
    if msg.get("v") != 1 or type(msg["v"]) is not int:
        raise ValueError("unsupported version")
    points = {}
    for item in msg["points"]:
        key = (item["asset_id"], item["key"])
        if key in points:
            raise ValueError("duplicate point")
        points[key] = item
    p = points.get(("pcc", "grid_w"))
    if (p is None or p["q"] != "good" or type(p["age_ms"]) is not int
            or not 0 <= p["age_ms"] <= 3000 or type(p["value"]) is not int):
        return {"available": False, "direction": "unknown"}
    watts = p["value"]
    return {"available": True, "grid_w": watts,
            "direction": "import" if watts > 0 else "export" if watts < 0 else "idle"}

def fixture():
    path = Path(__file__).resolve().parents[1] / "contract/examples/telemetry.json"
    return json.loads(path.read_text())

if __name__ == "__main__":
    print(json.dumps(summarize(fixture())))
