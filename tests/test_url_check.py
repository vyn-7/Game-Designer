import pytest

from tools import url_check


def test_stream_filter_matches_uppercase_files(tmp_path, monkeypatch):
    sources = tmp_path / "research" / "sources"
    sources.mkdir(parents=True)
    for name in ("REAL", "OTHER"):
        (sources / f"{name}.yaml").write_text(f"- url: https://example.org/{name}\n")
    monkeypatch.setattr(url_check, "ROOT", tmp_path)
    seen = []

    def check(url, timeout):
        seen.append(url)
        return True, "HTTP 200"

    monkeypatch.setattr(url_check, "check_url", check)
    assert url_check.main(["--stream", "real"]) == 0
    assert seen == ["https://example.org/REAL"]


def test_unknown_stream_fails_instead_of_checking_nothing():
    with pytest.raises(SystemExit) as exc:
        url_check.main(["--stream", "nonexistent-stream"])
    assert exc.value.code == 2
