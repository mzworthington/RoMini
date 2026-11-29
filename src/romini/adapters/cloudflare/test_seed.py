import sys
from pathlib import Path

import pytest


def test_seed_sql_stores_the_catalog_in_settings() -> None:
    from romini.adapters.cloudflare.seed import seed_statements

    sql = seed_statements("tracks:\n  - path: frog.mp3\n    title: Frog's day\n", play_mode="presence")

    assert "DELETE FROM settings WHERE key IN ('catalog', 'play_mode')" in sql
    assert "INSERT INTO settings (key, value) VALUES ('catalog', 'tracks:" in sql
    assert "Frog''s day" in sql
    assert "('play_mode', 'presence')" in sql


def test_seed_refuses_catalog_paths_that_escape_the_root(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    from romini.adapters.cloudflare.seed import main

    root = tmp_path / "repo"
    catalog = root / "catalog.yaml"
    catalog.parent.mkdir()
    catalog.write_text("tracks:\n  - path: frog.mp3\n    title: Frog's day\n")
    secret = tmp_path / "secret.yaml"
    secret.write_text("tracks: []\n")
    link = root / "linked.yaml"
    link.symlink_to(secret)
    monkeypatch.chdir(root)
    monkeypatch.setenv("ROMINI_SEED_ROOT", str(root))

    monkeypatch.setattr(sys, "argv", ["seed", "catalog.yaml"])
    main()
    assert "Frog''s day" in capsys.readouterr().out

    for raw in (str(secret), "../secret.yaml", str(link)):
        monkeypatch.setattr(sys, "argv", ["seed", raw])
        with pytest.raises(SystemExit, match="escapes"):
            main()
        assert capsys.readouterr().out == ""

    monkeypatch.delenv("ROMINI_SEED_ROOT", raising=False)
    monkeypatch.setattr(sys, "argv", ["seed", str(secret)])
    with pytest.raises(SystemExit, match="escapes"):
        main()
