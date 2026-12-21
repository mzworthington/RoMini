"""Bake the public PostHog config for romini.party."""

from __future__ import annotations

import json
import os
import sys
from collections.abc import Mapping
from pathlib import Path

DEFAULT_HOST = "https://a.mzworthington.co.uk"


def bake(*, token: str, host: str, dest: Path) -> None:
    dest.write_text(
        json.dumps({"enabled": True, "apiKey": token.strip(), "apiHost": host}) + "\n",
        encoding="utf-8",
    )


def main(env: Mapping[str, str] | None = None, dest: Path | None = None) -> int:
    values = os.environ if env is None else env
    token = values.get("POSTHOG_TOKEN", "").strip()
    if not token:
        print("::warning::POSTHOG_TOKEN is unset. romini.party will skip PostHog until the secret exists.")
        return 0
    host = values.get("POSTHOG_HOST", "").strip() or DEFAULT_HOST
    target = dest or Path("public/posthog-config.json")
    bake(token=token, host=host, dest=target)
    return 0


if __name__ == "__main__":
    sys.exit(main())
