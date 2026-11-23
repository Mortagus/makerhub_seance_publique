import json

import httpx
import pytest

import collect_deliberations as cd

REAL_CLIENT = httpx.Client

SESSION = "22-janvier-2026-19-45"
POINT = f"{cd.BASE}/hannut/decisions/{SESSION}/point-{{n}}"

DECISIONS_HTML = """
<select class="form-select" name="seance" id="seance">
  <option title="Tous" value="">Tous (317)</option>
  <option value="uid-jan" title="22 Janvier 2026 (19:45) — Décision">22 Janvier 2026 (19:45) — Décision (3)</option>
  <option value="uid-nov" title="19 Novembre 2026 (19:45) — Projet de décision">19 Novembre 2026 (19:45) — Projet de décision (33)</option>
</select>
"""


def point_html(n: int, count: int = 3, next_url: str | None = None) -> str:
    nxt = f'<a id="query-nextprev-next" href="{next_url}">Suivant</a>' if next_url else ""
    return f"""
    <div class="meeting-item-number"><span class="">Point N°</span><span>{n}</span></div>
    {nxt}
    <x-meeting-agenda count="{count}" meeting-url="x"></x-meeting-agenda>
    """


def listing_html() -> str:
    links = "".join(f'<a href="{POINT.format(n=n)}">p{n}</a>' for n in (1, 2, 3))
    return f'<a href="{cd.BASE}/hannut/decisions/RSS">rss</a>{links}'


def test_parse_sessions_skips_all_option_and_reads_counts():
    sessions = cd.parse_sessions(DECISIONS_HTML)
    assert [(s.uid, s.announced) for s in sessions] == [("uid-jan", 3), ("uid-nov", 33)]
    assert sessions[0].label == "22 Janvier 2026 (19:45) — Décision"


def test_parse_sessions_without_counts_as_in_raw_html():
    raw = '<select name="seance"><option value="u" title="T">T</option></select>'
    assert cd.parse_sessions(raw)[0].announced is None


def test_first_point_url_ignores_non_point_links():
    assert cd.first_point_url(listing_html()) == POINT.format(n=1)


def test_parse_point_nav():
    nav = cd.parse_point_nav(point_html(2, next_url=POINT.format(n=3)))
    assert nav == cd.PointNav(number=2, count=3, next_url=POINT.format(n=3))
    assert cd.parse_point_nav(point_html(3)).next_url is None


def test_point_location_rejects_other_hosts_and_paths():
    assert cd.point_location(POINT.format(n=1)) == (SESSION, "point-1")
    assert cd.point_location("https://evil.example/hannut/decisions/a/b") is None
    assert cd.point_location(f"{cd.BASE}/hannut/decisions/RSS") is None


def test_safe_filename_truncates_long_slugs():
    name = cd.safe_filename("x" * 300)
    assert len(name.encode()) < 255 and name.endswith(".html")
    assert cd.safe_filename("short") == "short.html"


# --- walk with a fake site ------------------------------------------------


def fake_site(pages: dict[str, tuple[int, str]], calls: list[str]):
    def handler(request: httpx.Request) -> httpx.Response:
        url = str(request.url)
        calls.append(url)
        status, body = pages.get(url, (404, "not found"))
        return httpx.Response(status, text=body)

    return httpx.MockTransport(handler)


def site_pages(point3_status: int = 200) -> dict[str, tuple[int, str]]:
    listing = f"{cd.DECISIONS_URL}/@@faceted_query?seance%5B%5D=uid-jan"
    return {
        cd.ROBOTS_URL: (200, "User-agent: *\nCrawl-delay: 0\n"),
        cd.DECISIONS_URL: (200, DECISIONS_HTML),
        listing: (200, listing_html()),
        POINT.format(n=1): (200, point_html(1, next_url=POINT.format(n=2))),
        POINT.format(n=2): (200, point_html(2, next_url=POINT.format(n=3))),
        POINT.format(n=3): (point3_status, point_html(3)),
    }


def run_with(monkeypatch, tmp_path, pages, calls, **kwargs):
    monkeypatch.setattr(
        cd.httpx, "Client", lambda **kw: REAL_CLIENT(transport=fake_site(pages, calls), **kw)
    )
    return cd.run(tmp_path, kwargs.get("seance", "janvier"), kwargs.get("max_requests"), 0)


def test_full_walk_stores_raw_html_and_journal(monkeypatch, tmp_path):
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, site_pages(), calls) == 0
    assert (tmp_path / SESSION / "point-3.html").exists()
    journal = [json.loads(l) for l in (tmp_path / "collecte.jsonl").read_text().splitlines()]
    assert len(journal) == 6 and all(e["status"] == 200 and e["sha256"] for e in journal)
    bilan = json.loads((tmp_path / "bilan.json").read_text())
    assert bilan["sessions"][0]["complete"] is True


def test_rerun_makes_no_request(monkeypatch, tmp_path):
    run_with(monkeypatch, tmp_path, site_pages(), [])
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, site_pages(), calls) == 0
    assert calls == []


def test_server_error_is_retried_then_reported(monkeypatch, tmp_path):
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, site_pages(point3_status=503), calls) == 1
    assert calls.count(POINT.format(n=3)) == 1 + cd.MAX_RETRY_PASSES


def test_429_stops_everything(monkeypatch, tmp_path):
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, site_pages(point3_status=429), calls) == 1
    assert calls.count(POINT.format(n=3)) == 1
    assert "429" in json.loads((tmp_path / "bilan.json").read_text())["stopped"]


def test_unexpected_crash_overwrites_previous_bilan(monkeypatch, tmp_path):
    (tmp_path / "bilan.json").write_text('{"stopped": null, "sessions": []}')
    pages = site_pages()
    pages[cd.DECISIONS_URL] = (200, "<html>no select here</html>")
    with pytest.raises(ValueError):
        run_with(monkeypatch, tmp_path, pages, [])
    assert "CRASHED" in json.loads((tmp_path / "bilan.json").read_text())["stopped"]


def test_forbidden_urls_are_never_requested(tmp_path):
    collector = cd.Collector(tmp_path, 0, None)
    with pytest.raises(ValueError):
        collector.get(f"{cd.DECISIONS_URL}?a=1&b_start:int=20", "x.html")
