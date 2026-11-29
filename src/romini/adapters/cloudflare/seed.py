import os
import sys
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[4]


def seed_statements(catalog: str, *, play_mode: str) -> str:
    return (
        "DELETE FROM settings WHERE key IN ('catalog', 'play_mode');\n"
        f"INSERT INTO settings (key, value) VALUES ('catalog', '{_quote(catalog)}');\n"
        f"INSERT INTO settings (key, value) VALUES ('play_mode', '{_quote(play_mode)}');\n"
    )


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(
            "usage: python -m romini.adapters.cloudflare.seed catalog.yaml\n"
            "The catalog must stay inside ROMINI_SEED_ROOT (default: this repository)."
        )
    catalog = _catalog_path(sys.argv[1], root=_seed_root())
    sys.stdout.write(seed_statements(catalog.read_text(), play_mode="presence"))


def _seed_root() -> Path:
    override = os.environ.get("ROMINI_SEED_ROOT", "").strip()
    if override:
        return Path(override).expanduser().resolve()
    return _REPO_ROOT


def _catalog_path(raw: str, *, root: Path) -> Path:
    base = root.expanduser().resolve()
    candidate = Path(raw).expanduser()
    resolved = candidate.resolve() if candidate.is_absolute() else (Path.cwd() / candidate).resolve()
    try:
        resolved.relative_to(base)
    except ValueError as exc:
        raise SystemExit(f"catalog path escapes {base}: {raw}") from exc
    if not resolved.is_file():
        raise SystemExit(f"catalog not found: {resolved}")
    return resolved


def _quote(value: str) -> str:
    return value.replace("'", "''")


if __name__ == "__main__":
    main()
