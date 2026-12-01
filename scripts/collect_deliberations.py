"""Collect raw HTML of municipal council decisions on deliberations.be.

Design: .scratch/conception-technique-v0/issues/01-conception-collecte.md
and docs/adr/0001-collecte-html-brut-ingestion-separee.md.

The script stores raw HTML only, never interprets content beyond the few
navigation links it needs. Each commune has its own folder with the same
layout (sessions, _decouverte/, collecte.jsonl, bilan.json). Every request
goes to the commune journal (JSONL), which is also the manifest and the
resume base: rerunning the script skips every URL already fetched with
HTTP 200 and re-reads it from disk instead.

Communes are collected one after the other: the 120 s delay applies to the
whole site, never per commune. Never run two copies at the same time, even
on two machines.

Usage:
    uv run python scripts/collect_deliberations.py --commune hannut --seance "22 Janvier 2026"
    uv run python scripts/collect_deliberations.py --commune hannut --commune helecine --persist
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
import unicodedata
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from pathlib import Path
from urllib.parse import urlencode, urlsplit

import httpx
from bs4 import BeautifulSoup

BASE = "https://www.deliberations.be"
ROBOTS_URL = f"{BASE}/robots.txt"
USER_AGENT = "SeancePublique-collecte/0.1 (projet de formation; contact: benjamin@lemin.be)"
MIN_DELAY_S = 120
MAX_RETRY_PASSES = 2
# With --persist, transient failures (network, 5xx) are then retried forever,
# waiting longer each time (the last value repeats).
PERSIST_BACKOFF_S = (600, 1800, 3600)
DEFAULT_ROOT = Path("data/raw/deliberations")
# Scope decided on 29 Nov 2026: sessions since November 2025 (as announced to iMio).
DEFAULT_SINCE = date(2025, 11, 1)

COMMUNE_RE = re.compile(r"^[a-z0-9-]+$")
# Paths robots.txt forbids (Disallow: /*?b_start* and /*@@get_item*), also after a '&'.
FORBIDDEN_RE = re.compile(r"b_start|@@get_item")

FRENCH_MONTHS = {
    "janvier": 1,
    "fevrier": 2,
    "mars": 3,
    "avril": 4,
    "mai": 5,
    "juin": 6,
    "juillet": 7,
    "aout": 8,
    "septembre": 9,
    "octobre": 10,
    "novembre": 11,
    "decembre": 12,
}


class StopCollection(Exception):
    """Stops the whole collection: the site pushes back, or our request budget is spent."""

    def __init__(self, message: str, site_refused: bool):
        super().__init__(message)
        # True on 429, 403 or a longer Crawl-delay: later runs refuse to start
        # until a human has looked (see --resume-after-refusal).
        self.site_refused = site_refused


class FetchFailed(Exception):
    """Raised on a network error or an unexpected HTTP status."""

    def __init__(self, message: str, transient: bool):
        super().__init__(message)
        self.transient = transient  # network error or 5xx: worth retrying later


def decisions_url(commune: str) -> str:
    return f"{BASE}/{commune}/decisions"


# ---------------------------------------------------------------------------
# Parsing (pure functions, tested without network)
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class Session:
    uid: str
    label: str  # e.g. "22 Janvier 2026 (19:45) — Décision"
    # Points count of the select option. Only present in the JS-rendered page,
    # the raw HTML has none: the agenda count of the point pages is the reference.
    announced: int | None

    @property
    def date(self) -> date | None:
        return session_date(self.label)


@dataclass(frozen=True)
class PointNav:
    number: int | None
    count: int | None
    next_url: str | None


def session_date(label: str) -> date | None:
    """Date of a session label such as "1er Août 2026 (19:45) — Décision"."""
    plain = unicodedata.normalize("NFKD", label).encode("ascii", "ignore").decode().lower()
    m = re.search(r"\b(\d{1,2})(?:er)?\s+([a-z]+)\s+(\d{4})\b", plain)
    if m is None or m.group(2) not in FRENCH_MONTHS:
        return None
    try:
        return date(int(m.group(3)), FRENCH_MONTHS[m.group(2)], int(m.group(1)))
    except ValueError:
        return None


def parse_sessions(html: str) -> list[Session]:
    """Read the sessions from the <select name="seance"> of the decisions page."""
    soup = BeautifulSoup(html, "html.parser")
    select = soup.find("select", attrs={"name": "seance"})
    if select is None:
        raise ValueError("No <select name='seance'> found on the decisions page")
    sessions = []
    for option in select.find_all("option"):
        uid = option.get("value", "")
        if not uid:
            continue  # the "Tous (317)" option
        m = re.search(r"\((\d+)\)\s*$", option.get_text(strip=True))
        sessions.append(
            Session(
                uid=uid,
                label=option.get("title", "").strip(),
                announced=int(m.group(1)) if m else None,
            )
        )
    return sessions


def point_location(url: str, commune: str) -> tuple[str, str] | None:
    """(session_slug, point_slug) of a point URL of this commune, or None if it is not one."""
    parts = urlsplit(url)
    if f"{parts.scheme}://{parts.netloc}" != BASE:
        return None
    m = re.match(rf"^/{re.escape(commune)}/decisions/([^/]+)/([^/?#@]+)$", parts.path)
    return (m.group(1), m.group(2)) if m else None


def first_point_url(listing_html: str, commune: str) -> str | None:
    """First point link of a session listing (the listing is sorted by number)."""
    soup = BeautifulSoup(listing_html, "html.parser")
    for a in soup.find_all("a", href=True):
        if point_location(a["href"], commune) is not None:
            return a["href"]
    return None


def parse_point_nav(html: str) -> PointNav:
    """Point number, agenda size and "Suivant" link of a point page."""
    soup = BeautifulSoup(html, "html.parser")
    number = None
    box = soup.select_one(".meeting-item-number")
    if box is not None:
        m = re.search(r"\d+", box.get_text(" ", strip=True))
        number = int(m.group(0)) if m else None
    count = None
    agenda = soup.find("x-meeting-agenda")
    if agenda is not None and str(agenda.get("count", "")).isdigit():
        count = int(agenda["count"])
    nxt = soup.find("a", id="query-nextprev-next", href=True)
    return PointNav(number=number, count=count, next_url=nxt["href"] if nxt else None)


def safe_filename(slug: str) -> str:
    """Keep file names under the 255-byte limit of most filesystems."""
    if len(slug.encode()) <= 200:
        return f"{slug}.html"
    digest = hashlib.sha1(slug.encode()).hexdigest()[:10]
    return f"{slug[:180]}-{digest}.html"


# ---------------------------------------------------------------------------
# Polite fetching: one throttle for the site, one journal per commune
# ---------------------------------------------------------------------------


class Throttle:
    """Delay between two requests and request budget, shared by all communes."""

    def __init__(self, delay_s: float, max_requests: int | None):
        self.delay_s = delay_s
        self.max_requests = max_requests
        self.requests_done = 0
        # A run killed abruptly may have sent one last request without journaling
        # it. Waiting a full delay at start-up keeps the 120 s rule in that case too.
        self.last_request_at = time.time()

    def acquire(self) -> None:
        if self.max_requests is not None and self.requests_done >= self.max_requests:
            raise StopCollection(f"--max-requests {self.max_requests} reached", site_refused=False)
        wait = self.last_request_at + self.delay_s - time.time()
        if wait > 0:
            print(f"  ... waiting {wait:.0f} s", flush=True)
            time.sleep(wait)
        self.requests_done += 1
        self.last_request_at = time.time()


class Collector:
    """Fetches the pages of one commune and keeps its journal."""

    def __init__(self, root: Path, throttle: Throttle, client: httpx.Client):
        self.root = root
        self.journal_path = root / "collecte.jsonl"
        self.throttle = throttle
        self.client = client
        self.ok: dict[str, Path] = {}  # url -> stored file, for every 200 in the journal
        self._load_journal()

    def _load_journal(self) -> None:
        if not self.journal_path.exists():
            return
        for line in self.journal_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                datetime.fromisoformat(entry["timestamp"])
            except ValueError, KeyError:
                # Last line cut by a power loss: ignore it, the page is fetched again.
                print(f"  !! ignoring damaged journal line: {line[:80]!r}", flush=True)
                continue
            if entry.get("status") == 200 and entry.get("path"):
                path = self.root / entry["path"]
                # After a power loss the journal line may be on disk while the page
                # itself is empty or truncated: trust the file only if its hash matches.
                if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == entry.get(
                    "sha256"
                ):
                    self.ok[entry["url"]] = path
                elif entry["url"] not in self.ok:
                    print(
                        f"  !! damaged or missing file, will refetch: {entry['path']}", flush=True
                    )

    def _log(self, **entry) -> None:
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        with self.journal_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def get(self, url: str, rel_path: str, progress: str = "") -> str:
        """Return the page HTML, from disk if already collected, else fetch it."""
        if url in self.ok:
            return self.ok[url].read_text(encoding="utf-8")
        if FORBIDDEN_RE.search(url):
            raise ValueError(f"URL forbidden by robots.txt: {url}")

        self.throttle.acquire()
        print(f"GET {progress}{url}", flush=True)
        stamp = datetime.now(UTC).isoformat(timespec="seconds")
        try:
            resp = self.client.get(url)
        except httpx.HTTPError as exc:
            self._log(
                url=url, status=None, timestamp=stamp, path=None, sha256=None, error=repr(exc)
            )
            raise FetchFailed(f"{url}: {exc!r}", transient=True) from exc

        if resp.status_code != 200:
            self._log(url=url, status=resp.status_code, timestamp=stamp, path=None, sha256=None)
            if resp.status_code in (403, 429):
                raise StopCollection(f"HTTP {resp.status_code} on {url}", site_refused=True)
            raise FetchFailed(
                f"HTTP {resp.status_code} on {url}", transient=resp.status_code >= 500
            )

        # Store the bytes exactly as received; decode only to navigate.
        path = self.root / rel_path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(resp.content)
        self._log(
            url=url,
            status=200,
            timestamp=stamp,
            path=rel_path,
            sha256=hashlib.sha256(resp.content).hexdigest(),
        )
        self.ok[url] = path
        return resp.text


# ---------------------------------------------------------------------------
# Collection
# ---------------------------------------------------------------------------


def check_robots(collector: Collector) -> None:
    """Refuse to run if robots.txt now asks for a longer delay than ours."""
    text = collector.get(ROBOTS_URL, "_decouverte/robots.txt")
    delays = [int(m) for m in re.findall(r"(?im)^\s*crawl-delay\s*:\s*(\d+)", text)]
    if delays and max(delays) > collector.throttle.delay_s:
        raise StopCollection(
            f"robots.txt asks Crawl-delay {max(delays)} > {collector.throttle.delay_s}",
            site_refused=True,
        )


def collect_session(
    collector: Collector, commune: str, session: Session, position: str = ""
) -> dict:
    """Walk one session: listing -> point 1 -> "Suivant" links until N of N."""
    listing_url = f"{decisions_url(commune)}/@@faceted_query?{urlencode({'seance[]': session.uid})}"
    listing = collector.get(listing_url, f"_decouverte/listing-{session.uid}.html")
    url = first_point_url(listing, commune)
    report = {"label": session.label, "agenda_count": None, "collected": 0, "problems": []}
    seen: set[str] = set()
    session_slug = None

    while url is not None:
        loc = point_location(url, commune)
        if loc is None:
            report["problems"].append(f"not a {commune} point URL: {url}")
            break
        if session_slug is None:
            session_slug = loc[0]
        elif loc[0] != session_slug:
            break  # "Suivant" left the session
        if url in seen:
            report["problems"].append(f"navigation loop at {url}")
            break
        seen.add(url)

        total = report["agenda_count"] or "?"  # known once point 1 is read
        progress = f"[{position}point {report['collected'] + 1}/{total}] "
        html = collector.get(url, f"{loc[0]}/{safe_filename(loc[1])}", progress)
        nav = parse_point_nav(html)
        report["collected"] += 1
        if report["agenda_count"] is None:
            report["agenda_count"] = nav.count
        if report["collected"] == 1 and nav.number != 1:
            report["problems"].append(f"first point is number {nav.number}, not 1")
        if nav.number is not None and nav.count is not None and nav.number >= nav.count:
            break
        url = nav.next_url

    report["session_slug"] = session_slug
    if url is None and report["collected"] == 0:
        report["problems"].append("no point link in the listing")
    expected = report["agenda_count"]
    if expected is None:
        report["problems"].append("no agenda count found on the point pages")
    elif report["collected"] != expected:
        report["problems"].append(f"collected {report['collected']} points, agenda has {expected}")
    if session.announced is not None and expected is not None and session.announced != expected:
        report["problems"].append(f"select announces {session.announced}, agenda has {expected}")
    report["complete"] = not report["problems"]
    return report


@dataclass
class CommuneRun:
    """State of one commune across retry passes."""

    slug: str
    collector: Collector
    sessions: list[Session] | None = None  # None until the decisions page is read
    reports: dict[str, dict] = field(default_factory=dict)  # session uid -> report
    problems: list[str] = field(default_factory=list)  # commune-level (discovery, scope)
    # What the last pass could not fetch, and whether it is worth retrying later.
    discovery_failure: bool | None = None  # None: no failure; else "transient?"
    failed: dict[str, bool] = field(default_factory=dict)  # session uid -> transient?


def select_sessions(
    sessions: list[Session], seance_filter: str | None, since: date | None
) -> tuple[list[Session], list[str]]:
    """Sessions in scope, plus a note for each session whose date cannot be read."""
    notes = []
    kept = []
    for s in sessions:
        if seance_filter and seance_filter.lower() not in s.label.lower():
            continue
        if since is not None:
            if s.date is None:
                # Never drop data silently: collect it and flag it.
                notes.append(f"unreadable date, collected anyway: {s.label!r}")
            elif s.date < since:
                continue
        kept.append(s)
    return kept, notes


def collect_pass(
    runs: list[CommuneRun], seance_filter: str | None, since: date | None, transient_only: bool
) -> bool:
    """One pass over every commune; returns True if something still failed."""
    for i, run_ in enumerate(runs):
        tag = f"{run_.slug} {i + 1}/{len(runs)}"
        if run_.sessions is None:
            if transient_only and run_.discovery_failure is False:
                continue
            print(f"#### {tag}: discovery", flush=True)
            try:
                check_robots(run_.collector)
                found = parse_sessions(
                    run_.collector.get(decisions_url(run_.slug), "_decouverte/decisions.html")
                )
            except FetchFailed as exc:
                print(f"  !! {exc} (retry later)", flush=True)
                run_.problems = [f"discovery failed: {exc}"]
                run_.discovery_failure = exc.transient
                _write_bilan(run_, "running")
                continue
            run_.sessions, run_.problems = select_sessions(found, seance_filter, since)
            run_.discovery_failure = None
            if not run_.sessions:
                run_.problems.append("no session in scope")

        for j, session in enumerate(run_.sessions):
            if session.uid in run_.reports and session.uid not in run_.failed:
                continue  # done, or a problem that a new request would not fix
            if transient_only and run_.failed.get(session.uid) is False:
                continue
            position = f"{tag} · séance {j + 1}/{len(run_.sessions)} · "
            print(f"== {session.label} ({position.rstrip(' ·')})", flush=True)
            try:
                run_.reports[session.uid] = collect_session(
                    run_.collector, run_.slug, session, position
                )
                run_.failed.pop(session.uid, None)
            except FetchFailed as exc:
                print(f"  !! {exc} (retry later)", flush=True)
                run_.reports[session.uid] = {
                    "label": session.label,
                    "complete": False,
                    "problems": [f"fetch failed: {exc}"],
                }
                run_.failed[session.uid] = exc.transient
            _write_bilan(run_, "running")
    return any(r.discovery_failure is not None or r.failed for r in runs)


def run(
    root: Path,
    communes: list[str],
    seance_filter: str | None,
    since: date | None,
    max_requests: int | None,
    delay_s: float,
    persist: bool = False,
    resume_after_refusal: bool = False,
) -> int:
    """Exit code: 0 all complete, 1 problems or stopped, 2 no session matched.

    With persist (unattended, e.g. Docker restart: on-failure) every normal end
    returns 0, so that only a crash makes the container restart; bilan.json
    tells what happened.
    """
    code = _run(
        root, communes, seance_filter, since, max_requests, delay_s, persist, resume_after_refusal
    )
    return 0 if persist else code


def _run(
    root, communes, seance_filter, since, max_requests, delay_s, persist, resume_after_refusal
) -> int:
    for c in communes:
        if not COMMUNE_RE.match(c):
            raise ValueError(f"Invalid commune slug: {c!r}")
    if not resume_after_refusal:
        refused = [c for c in communes if _previous_refusal(root / c)]
        if refused:
            print(
                f"REFUSED TO START: the site refused a previous run for {refused}. "
                "Check bilan.json, then rerun with --resume-after-refusal.",
                file=sys.stderr,
            )
            return 1
    throttle = Throttle(delay_s, max_requests)
    client = httpx.Client(headers={"User-Agent": USER_AGENT}, timeout=60, follow_redirects=False)
    runs = [CommuneRun(c, Collector(root / c, throttle, client)) for c in communes]
    # "running" stays in bilan.json if the run is killed: with no process alive,
    # that means "interrupted, just run the script again".
    for r in runs:
        _write_bilan(r, "running")
    try:
        # Pass 0 plus MAX_RETRY_PASSES immediate retry passes, then (--persist)
        # transient failures only, with a growing wait. Each pass replays the
        # walk; pages already in the journal cost no request.
        attempt = 0
        while collect_pass(runs, seance_filter, since, transient_only=attempt > MAX_RETRY_PASSES):
            attempt += 1
            if attempt > MAX_RETRY_PASSES:
                transient_left = any(r.discovery_failure or any(r.failed.values()) for r in runs)
                if not (persist and transient_left):
                    break
                wait = PERSIST_BACKOFF_S[
                    min(attempt - MAX_RETRY_PASSES - 1, len(PERSIST_BACKOFF_S) - 1)
                ]
                print(f"  ... transient failures left, next pass in {wait} s", flush=True)
                time.sleep(wait)
    except BaseException as exc:
        # Anything unforeseen (parsing error, full disk, Ctrl-C...): never leave a
        # stale bilan.json from a previous run behind, then let the traceback show.
        if not isinstance(exc, StopCollection):
            _write_all(runs, "crashed", detail=repr(exc))
            raise
        print(f"STOPPED: {exc}", file=sys.stderr)
        _write_all(runs, "stopped", detail=str(exc), site_refused=exc.site_refused)
        return 1
    finally:
        client.close()

    if seance_filter and not any(r.sessions for r in runs):
        print(f"No session matches {seance_filter!r}", file=sys.stderr)
        _write_all(runs, "done")
        return 2
    _write_all(runs, "done")
    ok = all(
        not r.problems and all(rep.get("complete") for rep in r.reports.values()) for r in runs
    )
    return 0 if ok else 1


def _previous_refusal(commune_root: Path) -> bool:
    try:
        return bool(
            json.loads((commune_root / "bilan.json").read_text(encoding="utf-8")).get(
                "site_refused"
            )
        )
    except OSError, ValueError:
        return False


def _write_bilan(
    run_: CommuneRun, state: str, detail: str | None = None, site_refused: bool = False
) -> None:
    """Write <commune>/bilan.json atomically: a power loss leaves the old or the new one, never half."""
    summary = {
        "generated_at": datetime.now(UTC).isoformat(timespec="seconds"),
        "state": state,  # running | done | stopped | crashed
        "detail": detail,
        "site_refused": site_refused,
        "commune": run_.slug,
        "problems": run_.problems,
        "sessions": list(run_.reports.values()),
    }
    root = run_.collector.root
    root.mkdir(parents=True, exist_ok=True)
    tmp = root / "bilan.json.tmp"
    tmp.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, root / "bilan.json")


def _write_all(
    runs: list[CommuneRun], state: str, detail: str | None = None, site_refused: bool = False
) -> None:
    print(f"STATE: {state}" + (f" ({detail})" if detail else ""), flush=True)
    for run_ in runs:
        _write_bilan(run_, state, detail, site_refused)
        points = sum(r.get("collected", 0) for r in run_.reports.values())
        print(f"## {run_.slug}: {len(run_.reports)} sessions, {points} points {run_.problems}")
        for r in run_.reports.values():
            status = "OK " if r.get("complete") else "INCOMPLETE"
            print(
                f"{status} {r['label']}: {r.get('collected', '?')}/{r.get('agenda_count', '?')} {r['problems']}"
            )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--commune",
        action="append",
        required=True,
        help="commune slug as in the site URLs (repeat for several)",
    )
    parser.add_argument("--seance", help="only sessions whose label contains this text")
    parser.add_argument(
        "--since",
        type=date.fromisoformat,
        default=DEFAULT_SINCE,
        help=f"only sessions on or after this date (default {DEFAULT_SINCE})",
    )
    parser.add_argument("--all-dates", action="store_true", help="ignore --since")
    parser.add_argument("--max-requests", type=int, help="stop after this many HTTP requests")
    parser.add_argument(
        "--persist",
        action="store_true",
        help="unattended server: retry network errors and 5xx forever; "
        "exit 0 on every normal end, non-zero only on a crash",
    )
    parser.add_argument(
        "--resume-after-refusal",
        action="store_true",
        help="start even if the site refused (429/403) a previous run",
    )
    parser.add_argument(
        "--root", type=Path, default=DEFAULT_ROOT, help="one sub-folder per commune"
    )
    args = parser.parse_args(argv)
    since = None if args.all_dates else args.since
    return run(
        args.root,
        args.commune,
        args.seance,
        since,
        args.max_requests,
        MIN_DELAY_S,
        args.persist,
        args.resume_after_refusal,
    )


if __name__ == "__main__":
    sys.exit(main())
