from app.main import live, ready
assert live() == {"status": "alive", "control_enabled": False}
assert ready().status_code == 503
