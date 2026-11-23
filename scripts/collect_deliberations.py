"""Collect raw HTML of the Hannut council decisions on deliberations.be.

Design: .scratch/conception-technique-v0/issues/01-conception-collecte.md
and docs/adr/0001-collecte-html-brut-ingestion-separee.md.

The script stores raw HTML only, never interprets content beyond the few
navigation links it needs. Every request goes to the journal (JSONL), which
is also the manifest and the resume base: rerunning the script skips every
URL already fetched with HTTP 200 and re-reads it from disk instead.

Usage:
    uv run python scripts/collect_deliberations.py --seance "22 Janvier 2026"
    uv run python scripts/collect_deliberations.py            # all sessions
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode, urlsplit

import httpx
from bs4 import BeautifulSoup

BASE = "https://www.deliberations.be"
DECISIONS_URL = f"{BASE}/hannut/decisions"
ROBOTS_URL = f"{BASE}/robots.txt"
USER_AGENT = "SeancePublique-collecte/0.1 (projet de formation; contact: benjamin@lemin.be)"
MIN_DELAY_S = 120
MAX_RETRY_PASSES = 2
DEFAULT_ROOT = Path("data/raw/deliberations/hannut")

# A point URL: /hannut/decisions/<session-slug>/<point-slug>
POINT_PATH_RE = re.compile(r"^/hannut/decisions/([^/]+)/([^/?#@]+)$")
# Paths robots.txt forbids (Disallow: /*?b_start* and /*@@get_item*), also after a '&'.
FORBIDDEN_RE = re.compile(r"b_start|@@get_item")


class StopCollection(Exception):
    """Raised on 429 or 403: the site is pushing back, we stop entirely."""


class FetchFailed(Exception):
    """Raised on a network error or an unexpected HTTP status."""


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


@dataclass(frozen=True)
class PointNav:
    number: int | None
    count: int | None
    next_url: str | None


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
            Session(uid=uid, label=option.get("title", "").strip(), announced=int(m.group(1)) if m else None)
        )
    return sessions


def first_point_url(listing_html: str) -> str | None:
    """First point link of a session listing (the listing is sorted by number)."""
    soup = BeautifulSoup(listing_html, "html.parser")
    for a in soup.find_all("a", href=True):
        href = a["href"]
        if href.startswith(BASE) and POINT_PATH_RE.match(urlsplit(href).path):
            return href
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


def point_location(url: str) -> tuple[str, str] | None:
    """(session_slug, point_slug) of a point URL, or None if it is not one."""
    parts = urlsplit(url)
    if f"{parts.scheme}://{parts.netloc}" != BASE:
        return None
    m = POINT_PATH_RE.match(parts.path)
    return (m.group(1), m.group(2)) if m else None


def safe_filename(slug: str) -> str:
    """Keep file names under the 255-byte limit of most filesystems."""
    if len(slug.encode()) <= 200:
        return f"{slug}.html"
    digest = hashlib.sha1(slug.encode()).hexdigest()[:10]
    return f"{slug[:180]}-{digest}.html"


# ---------------------------------------------------------------------------
# Journal and polite fetching
# ---------------------------------------------------------------------------


class Collector:
    def __init__(self, root: Path, delay_s: float, max_requests: int | None):
        self.root = root
        self.journal_path = root / "collecte.jsonl"
        self.delay_s = delay_s
        self.max_requests = max_requests
        self.requests_done = 0
        self.ok: dict[str, Path] = {}  # url -> stored file, for every 200 in the journal
        self.last_request_at: float | None = None  # wall clock, survives restarts
        self._load_journal()
        # A run killed abruptly may have sent one last request without journaling
        # it. Waiting a full delay at start-up keeps the 120 s rule in that case too.
        self.last_request_at = max(self.last_request_at or 0.0, time.time())
        self.client = httpx.Client(
            headers={"User-Agent": USER_AGENT}, timeout=60, follow_redirects=False
        )

    def _load_journal(self) -> None:
        if not self.journal_path.exists():
            return
        for line in self.journal_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            try:
                entry = json.loads(line)
                ts = datetime.fromisoformat(entry["timestamp"]).timestamp()
            except (ValueError, KeyError):
                # Last line cut by a power loss: ignore it, the page is fetched again.
                print(f"  !! ignoring damaged journal line: {line[:80]!r}", flush=True)
                continue
            self.last_request_at = max(self.last_request_at or ts, ts)
            if entry.get("status") == 200 and entry.get("path"):
                path = self.root / entry["path"]
                # After a power loss the journal line may be on disk while the page
                # itself is empty or truncated: trust the file only if its hash matches.
                if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() == entry.get("sha256"):
                    self.ok[entry["url"]] = path
                elif entry["url"] not in self.ok:
                    print(f"  !! damaged or missing file, will refetch: {entry['path']}", flush=True)

    def _log(self, **entry) -> None:
        self.journal_path.parent.mkdir(parents=True, exist_ok=True)
        with self.journal_path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(entry, ensure_ascii=False) + "\n")

    def _wait_turn(self) -> None:
        if self.last_request_at is None:
            return
        wait = self.last_request_at + self.delay_s - time.time()
        if wait > 0:
            print(f"  ... waiting {wait:.0f} s", flush=True)
            time.sleep(wait)

    def get(self, url: str, rel_path: str, progress: str = "") -> str:
        """Return the page HTML, from disk if already collected, else fetch it."""
        if url in self.ok:
            return self.ok[url].read_text(encoding="utf-8")
        if FORBIDDEN_RE.search(url):
            raise ValueError(f"URL forbidden by robots.txt: {url}")
        if self.max_requests is not None and self.requests_done >= self.max_requests:
            raise StopCollection(f"--max-requests {self.max_requests} reached")

        self._wait_turn()
        print(f"GET {progress}{url}", flush=True)
        self.requests_done += 1
        self.last_request_at = time.time()
        stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
        try:
            resp = self.client.get(url)
        except httpx.HTTPError as exc:
            self._log(url=url, status=None, timestamp=stamp, path=None, sha256=None, error=repr(exc))
            raise FetchFailed(f"{url}: {exc!r}") from exc

        if resp.status_code != 200:
            self._log(url=url, status=resp.status_code, timestamp=stamp, path=None, sha256=None)
            if resp.status_code in (403, 429):
                raise StopCollection(f"HTTP {resp.status_code} on {url}")
            raise FetchFailed(f"HTTP {resp.status_code} on {url}")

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
    if delays and max(delays) > collector.delay_s:
        raise StopCollection(f"robots.txt asks Crawl-delay {max(delays)} > {collector.delay_s}")


def collect_session(collector: Collector, session: Session, position: str = "") -> dict:
    """Walk one session: listing -> point 1 -> "Suivant" links until N of N."""
    listing_url = f"{DECISIONS_URL}/@@faceted_query?{urlencode({'seance[]': session.uid})}"
    listing = collector.get(listing_url, f"_decouverte/listing-{session.uid}.html")
    url = first_point_url(listing)
    report = {"label": session.label, "agenda_count": None, "collected": 0, "problems": []}
    seen: set[str] = set()
    session_slug = None

    while url is not None:
        loc = point_location(url)
        if loc is None:
            report["problems"].append(f"not a Hannut point URL: {url}")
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


def run(root: Path, seance_filter: str | None, max_requests: int | None, delay_s: float) -> int:
    collector = Collector(root, delay_s, max_requests)
    reports: dict[str, dict] = {}
    # "running" stays in bilan.json if the run is killed: with no process alive,
    # that means "interrupted, just run the script again".
    _write_report(root, reports, state="running")
    try:
        check_robots(collector)
        sessions = parse_sessions(collector.get(DECISIONS_URL, "_decouverte/decisions.html"))
        if seance_filter:
            sessions = [s for s in sessions if seance_filter.lower() in s.label.lower()]
            if not sessions:
                print(f"No session matches {seance_filter!r}", file=sys.stderr)
                return 2

        # Pass 0 plus up to MAX_RETRY_PASSES retry passes. Each pass replays the
        # whole walk; pages already in the journal cost no request.
        pending = list(sessions)
        for attempt in range(MAX_RETRY_PASSES + 1):
            failed = []
            for session in pending:
                position = f"séance {sessions.index(session) + 1}/{len(sessions)} · "
                print(f"== {session.label} ({position.rstrip(' ·')})", flush=True)
                try:
                    reports[session.uid] = collect_session(collector, session, position)
                except FetchFailed as exc:
                    print(f"  !! {exc} (retry at end of pass)", flush=True)
                    reports[session.uid] = {"label": session.label, "complete": False,
                                            "problems": [f"fetch failed: {exc}"]}
                    failed.append(session)
                _write_report(root, reports, state="running")
            pending = failed
            if not pending:
                break
    except BaseException as exc:
        # Anything unforeseen (parsing error, full disk, Ctrl-C...): never leave a
        # stale bilan.json from a previous run behind, then let the traceback show.
        if not isinstance(exc, StopCollection):
            _write_report(root, reports, state="crashed", detail=repr(exc), show=True)
            raise
        print(f"STOPPED: {exc}", file=sys.stderr)
        _write_report(root, reports, state="stopped", detail=str(exc), show=True)
        return 1
    finally:
        collector.client.close()

    _write_report(root, reports, state="done", show=True)
    return 0 if all(r.get("complete") for r in reports.values()) else 1


def _write_report(
    root: Path, reports: dict, state: str, detail: str | None = None, show: bool = False
) -> None:
    """Write bilan.json atomically: a power loss leaves the old or the new one, never half."""
    summary = {
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "state": state,  # running | done | stopped | crashed
        "detail": detail,
        "sessions": list(reports.values()),
    }
    root.mkdir(parents=True, exist_ok=True)
    tmp = root / "bilan.json.tmp"
    tmp.write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, root / "bilan.json")
    if not show:
        return
    print(f"STATE: {state}" + (f" ({detail})" if detail else ""), flush=True)
    for r in reports.values():
        status = "OK " if r.get("complete") else "INCOMPLETE"
        print(f"{status} {r['label']}: {r.get('collected', '?')}/{r.get('agenda_count', '?')} {r['problems']}")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--seance", help="only sessions whose label contains this text")
    parser.add_argument("--max-requests", type=int, help="stop after this many HTTP requests")
    parser.add_argument("--root", type=Path, default=DEFAULT_ROOT)
    args = parser.parse_args(argv)
    return run(args.root, args.seance, args.max_requests, MIN_DELAY_S)


if __name__ == "__main__":
    sys.exit(main())
