from __future__ import annotations

import os

import uvicorn


def main() -> None:
    port = int(os.environ.get("HA_MOCK_PORT", "8123"))
    uvicorn.run("fake_homeassistant_v2.app:create_app", host="127.0.0.1", port=port, reload=False, factory=True)


if __name__ == "__main__":
    main()
