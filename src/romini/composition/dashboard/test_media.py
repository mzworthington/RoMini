from fastapi.responses import RedirectResponse
from starlette.requests import Request

from romini.composition.dashboard.media import remember_hidden_track


def _request(scheme: str) -> Request:
    return Request(
        {
            "type": "http",
            "http_version": "1.1",
            "method": "POST",
            "scheme": scheme,
            "path": "/library/delete",
            "raw_path": b"/library/delete",
            "query_string": b"",
            "headers": [],
            "client": ("127.0.0.1", 50000),
            "server": ("romini.local", 443 if scheme == "https" else 80),
        }
    )


def test_hidden_track_cookie_is_secure_only_on_https() -> None:
    https = RedirectResponse("/library", status_code=303)
    remember_hidden_track(https, _request("https"), "frog.mp3")
    http = RedirectResponse("/library", status_code=303)
    remember_hidden_track(http, _request("http"), "frog.mp3")

    https_parts = https.headers["set-cookie"].split("; ")
    http_parts = http.headers["set-cookie"].split("; ")
    assert "Secure" in https_parts
    assert "HttpOnly" in https_parts
    assert "Secure" not in http_parts
    assert "HttpOnly" in http_parts
