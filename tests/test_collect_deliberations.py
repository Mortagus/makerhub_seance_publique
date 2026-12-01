import json

import collect_deliberations as cd
import httpx
import pytest

REAL_CLIENT = httpx.Client

SESSION = "22-janvier-2026-19-45"
POINT = f"{cd.BASE}/hannut/decisions/{SESSION}/point-{{n}}"
DECISIONS_URL = cd.decisions_url("hannut")
HANNUT = "hannut"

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


def listing_html(point: str = POINT) -> str:
    links = "".join(f'<a href="{point.format(n=n)}">p{n}</a>' for n in (1, 2, 3))
    return f'<a href="{cd.BASE}/hannut/decisions/RSS">rss</a>{links}'


def test_parse_sessions_skips_all_option_and_reads_counts():
    sessions = cd.parse_sessions(DECISIONS_HTML)
    assert [(s.uid, s.announced) for s in sessions] == [("uid-jan", 3), ("uid-nov", 33)]
    assert sessions[0].label == "22 Janvier 2026 (19:45) — Décision"


def test_parse_sessions_without_counts_as_in_raw_html():
    raw = '<select name="seance"><option value="u" title="T">T</option></select>'
    assert cd.parse_sessions(raw)[0].announced is None


def test_first_point_url_ignores_non_point_links():
    assert cd.first_point_url(listing_html(), HANNUT) == POINT.format(n=1)
    assert cd.first_point_url(listing_html(), "helecine") is None


def test_parse_point_nav():
    nav = cd.parse_point_nav(point_html(2, next_url=POINT.format(n=3)))
    assert nav == cd.PointNav(number=2, count=3, next_url=POINT.format(n=3))
    assert cd.parse_point_nav(point_html(3)).next_url is None


def test_point_location_rejects_other_hosts_and_paths():
    assert cd.point_location(POINT.format(n=1), HANNUT) == (SESSION, "point-1")
    assert cd.point_location(POINT.format(n=1), "helecine") is None
    assert cd.point_location("https://evil.example/hannut/decisions/a/b", HANNUT) is None
    assert cd.point_location(f"{cd.BASE}/hannut/decisions/RSS", HANNUT) is None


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


def site_pages(point3_status: int = 200, commune: str = HANNUT) -> dict[str, tuple[int, str]]:
    point = f"{cd.BASE}/{commune}/decisions/{SESSION}/point-{{n}}"
    decisions = cd.decisions_url(commune)
    listing = f"{decisions}/@@faceted_query?seance%5B%5D=uid-jan"
    return {
        cd.ROBOTS_URL: (200, "User-agent: *\nCrawl-delay: 0\n"),
        decisions: (200, DECISIONS_HTML),
        listing: (200, listing_html(point)),
        point.format(n=1): (200, point_html(1, next_url=point.format(n=2))),
        point.format(n=2): (200, point_html(2, next_url=point.format(n=3))),
        point.format(n=3): (point3_status, point_html(3)),
    }


def run_with(monkeypatch, tmp_path, pages, calls, **kwargs):
    monkeypatch.setattr(
        cd.httpx, "Client", lambda **kw: REAL_CLIENT(transport=fake_site(pages, calls), **kw)
    )
    return cd.run(
        tmp_path,
        kwargs.get("communes", [HANNUT]),
        kwargs.get("seance", "janvier"),
        kwargs.get("since"),
        kwargs.get("max_requests"),
        0,
        kwargs.get("persist", False),
        kwargs.get("resume_after_refusal", False),
    )


def test_full_walk_stores_raw_html_and_journal(monkeypatch, tmp_path):
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, site_pages(), calls) == 0
    assert (tmp_path / HANNUT / SESSION / "point-3.html").exists()
    journal = [
        json.loads(l) for l in (tmp_path / HANNUT / "collecte.jsonl").read_text().splitlines()
    ]
    assert len(journal) == 6 and all(e["status"] == 200 and e["sha256"] for e in journal)
    bilan = json.loads((tmp_path / HANNUT / "bilan.json").read_text())
    assert bilan["sessions"][0]["complete"] is True and bilan["state"] == "done"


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
    bilan = json.loads((tmp_path / HANNUT / "bilan.json").read_text())
    assert (
        bilan["state"] == "stopped" and "429" in bilan["detail"] and bilan["site_refused"] is True
    )


def test_unexpected_crash_overwrites_previous_bilan(monkeypatch, tmp_path):
    (tmp_path / HANNUT).mkdir()
    (tmp_path / HANNUT / "bilan.json").write_text('{"state": "done", "sessions": []}')
    pages = site_pages()
    pages[DECISIONS_URL] = (200, "<html>no select here</html>")
    with pytest.raises(ValueError):
        run_with(monkeypatch, tmp_path, pages, [])
    assert json.loads((tmp_path / HANNUT / "bilan.json").read_text())["state"] == "crashed"


def test_forbidden_urls_are_never_requested(tmp_path):
    collector = cd.Collector(tmp_path, cd.Throttle(0, None), REAL_CLIENT())
    with pytest.raises(ValueError):
        collector.get(f"{DECISIONS_URL}?a=1&b_start:int=20", "x.html")


# --- abrupt interruptions (power loss, kill -9) ----------------------------


def test_truncated_page_with_journal_line_is_fetched_again(monkeypatch, tmp_path):
    run_with(monkeypatch, tmp_path, site_pages(), [])
    (tmp_path / HANNUT / SESSION / "point-2.html").write_bytes(b"<html>cut")  # data lost on disk
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, site_pages(), calls) == 0
    assert calls == [POINT.format(n=2)]


def test_cut_last_journal_line_is_ignored(monkeypatch, tmp_path):
    run_with(monkeypatch, tmp_path, site_pages(), [])
    journal = tmp_path / HANNUT / "collecte.jsonl"
    lines = journal.read_text().splitlines()
    journal.write_text("\n".join(lines[:-1]) + "\n" + lines[-1][:30])  # point 3 line cut
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, site_pages(), calls) == 0
    assert calls == [POINT.format(n=3)]


def test_restart_waits_a_full_delay_before_first_request(tmp_path, monkeypatch):
    slept: list[float] = []
    monkeypatch.setattr(cd.time, "sleep", slept.append)
    cd.Throttle(120, None).acquire()  # fresh start: nothing recorded
    assert slept and slept[0] > 119


def test_bilan_says_running_while_collecting(monkeypatch, tmp_path):
    states = []
    real_write = cd._write_bilan
    monkeypatch.setattr(
        cd, "_write_bilan", lambda r, state, *a: (states.append(state), real_write(r, state, *a))
    )
    run_with(monkeypatch, tmp_path, site_pages(), [])
    assert states[0] == "running" and states[-1] == "done"


# --- several communes, date scope, unattended mode -------------------------


def test_session_date_reads_french_labels():
    assert cd.session_date("22 Janvier 2026 (19:45) — Décision") == cd.date(2026, 1, 22)
    assert cd.session_date("1er Août 2026 (19:45) — Décision") == cd.date(2026, 8, 1)
    assert cd.session_date("16 Décembre 2025 (19:45) — Projet de décision") == cd.date(2025, 12, 16)
    assert cd.session_date("Séance extraordinaire") is None


def test_select_sessions_by_date_keeps_unreadable_dates():
    sessions = [
        cd.Session("old", "16 Octobre 2025 (19:45) — Décision", None),
        cd.Session("new", "20 Novembre 2025 (19:45) — Décision", None),
        cd.Session("odd", "Séance extraordinaire", None),
    ]
    kept, notes = cd.select_sessions(sessions, None, cd.date(2025, 11, 1))
    assert [s.uid for s in kept] == ["new", "odd"] and len(notes) == 1


def test_since_excludes_older_sessions(monkeypatch, tmp_path):
    calls: list[str] = []
    run_with(monkeypatch, tmp_path, site_pages(), calls, seance=None, since=cd.date(2026, 2, 1))
    # Only the November 2026 session is in scope: January is never requested.
    assert not any("uid-jan" in c for c in calls) and any("uid-nov" in c for c in calls)


def test_two_communes_get_separate_folders_and_journals(monkeypatch, tmp_path):
    pages = {**site_pages(), **site_pages(commune="helecine")}
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, pages, calls, communes=[HANNUT, "helecine"]) == 0
    for commune in (HANNUT, "helecine"):
        assert (tmp_path / commune / SESSION / "point-3.html").exists()
        bilan = json.loads((tmp_path / commune / "bilan.json").read_text())
        assert bilan["commune"] == commune and bilan["state"] == "done"
        assert len((tmp_path / commune / "collecte.jsonl").read_text().splitlines()) == 6


def test_invalid_commune_slug_is_refused(tmp_path):
    with pytest.raises(ValueError):
        cd.run(tmp_path, ["../etc"], None, None, None, 0)


def test_persist_retries_transient_errors_until_success(monkeypatch, tmp_path):
    pages = site_pages()
    point3 = POINT.format(n=3)
    failures = {"left": cd.MAX_RETRY_PASSES + 3}

    def flaky(request):
        url = str(request.url)
        if url == point3 and failures["left"]:
            failures["left"] -= 1
            return httpx.Response(503, text="busy")
        status, body = pages.get(url, (404, "not found"))
        return httpx.Response(status, text=body)

    slept: list[float] = []
    monkeypatch.setattr(cd.time, "sleep", slept.append)
    monkeypatch.setattr(
        cd.httpx, "Client", lambda **kw: REAL_CLIENT(transport=httpx.MockTransport(flaky), **kw)
    )
    assert cd.run(tmp_path, [HANNUT], "janvier", None, None, 0, persist=True) == 0
    assert slept == [600, 1800, 3600]


def test_persist_does_not_retry_permanent_errors_forever(monkeypatch, tmp_path):
    calls: list[str] = []
    monkeypatch.setattr(cd.time, "sleep", lambda s: pytest.fail("should not wait"))
    assert run_with(monkeypatch, tmp_path, site_pages(point3_status=404), calls, persist=True) == 0
    assert calls.count(POINT.format(n=3)) == 1 + cd.MAX_RETRY_PASSES
    bilan = json.loads((tmp_path / HANNUT / "bilan.json").read_text())
    assert bilan["state"] == "done" and bilan["sessions"][0]["complete"] is False


def test_after_site_refusal_next_run_refuses_to_start(monkeypatch, tmp_path):
    run_with(monkeypatch, tmp_path, site_pages(point3_status=429), [])
    calls: list[str] = []
    assert run_with(monkeypatch, tmp_path, site_pages(), calls) == 1
    assert calls == []
    assert run_with(monkeypatch, tmp_path, site_pages(), calls, resume_after_refusal=True) == 0
    assert calls == [POINT.format(n=3)]


def test_request_budget_stop_is_not_a_site_refusal(monkeypatch, tmp_path):
    run_with(monkeypatch, tmp_path, site_pages(), [], max_requests=2)
    bilan = json.loads((tmp_path / HANNUT / "bilan.json").read_text())
    assert bilan["state"] == "stopped" and bilan["site_refused"] is False
    assert run_with(monkeypatch, tmp_path, site_pages(), []) == 0


def test_persist_exits_zero_on_normal_ends_so_docker_does_not_restart(monkeypatch, tmp_path):
    monkeypatch.setattr(cd.time, "sleep", lambda s: None)
    assert (
        run_with(monkeypatch, tmp_path / "a", site_pages(point3_status=429), [], persist=True) == 0
    )
    assert (
        run_with(monkeypatch, tmp_path / "a", site_pages(), [], persist=True) == 0
    )  # refuses, quietly
    assert (
        run_with(monkeypatch, tmp_path / "b", site_pages(point3_status=404), [], persist=True) == 0
    )
