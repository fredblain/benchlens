"""Discovery feeds (P2.6): new papers, models and board changes to look at. Never data.

Feeds are Sources with kind "feed". They are fetched politely (landscape/fetch/http.py)
but not snapshotted: they change constantly and are not evidence for any number.
"""

import json
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.error import HTTPError, URLError

from landscape.fetch import FetchError, http

ATOM = "{http://www.w3.org/2005/Atom}"


@dataclass(frozen=True)
class Item:
    id: str
    title: str
    link: str
    date: str  # YYYY-MM-DD when known
    summary: str = ""
    categories: tuple[str, ...] = ()

    def text(self) -> str:
        """What a feed's `match` searches: title, summary and categories."""
        cats = " ".join(f"category:{c}" for c in self.categories)
        return f"{self.title} {self.summary} {cats}"


def _rss_date(value: str | None) -> str:
    if not value:
        return ""
    try:
        return parsedate_to_datetime(value).date().isoformat()
    except (TypeError, ValueError):
        return value[:10]


def _text(element, tag: str) -> str:
    return (element.findtext(tag) or "").strip()


def parse_items(content: bytes) -> list[Item]:
    """Items from RSS 2.0, Atom, or a GitHub REST API commit list."""
    if content.lstrip()[:1] == b"[":
        return [
            Item(
                id=c["sha"],
                title=c["commit"]["message"].splitlines()[0],
                link=c["html_url"],
                date=c["commit"]["author"]["date"][:10],
            )
            for c in json.loads(content)
        ]
    root = ET.fromstring(content)
    items = []
    for it in root.iter("item"):  # RSS 2.0
        link = _text(it, "link")
        items.append(
            Item(
                id=_text(it, "guid") or link,
                title=_text(it, "title"),
                link=link,
                date=_rss_date(it.findtext("pubDate")),
                summary=_text(it, "description"),
                categories=tuple(
                    c.text.strip() for c in it.findall("category") if c.text
                ),
            )
        )
    for entry in root.iter(f"{ATOM}entry"):  # Atom
        link_el = entry.find(f"{ATOM}link")
        link = link_el.get("href", "") if link_el is not None else ""
        updated = _text(entry, f"{ATOM}updated") or _text(entry, f"{ATOM}published")
        items.append(
            Item(
                id=_text(entry, f"{ATOM}id") or link,
                title=_text(entry, f"{ATOM}title"),
                link=link,
                date=updated[:10],
                summary=_text(entry, f"{ATOM}summary"),
                categories=tuple(
                    c.get("term", "") for c in entry.findall(f"{ATOM}category")
                ),
            )
        )
    return items


def new_items(source, seen: set[str]) -> tuple[list[Item], list[str]]:
    """Return (new items that match the feed's filter, ids of every item in the feed)."""
    url = str(source.url)
    try:
        _, content, _ = http.get(url)
        items = parse_items(content)
    except http.Blocked as e:
        raise FetchError(f"{source.id}: {url}: {e}") from None
    except HTTPError as e:
        raise FetchError(f"{source.id}: {url}: HTTP {e.code}") from None
    except (URLError, TimeoutError) as e:
        raise FetchError(f"{source.id}: {url}: {getattr(e, 'reason', e)}") from None
    except (ET.ParseError, ValueError, KeyError) as e:
        raise FetchError(f"{source.id}: {url}: not a readable feed ({e})") from None
    if source.match:
        pattern = re.compile(source.match, re.IGNORECASE)
        matching = [i for i in items if pattern.search(i.text())]
    else:
        matching = items
    return [i for i in matching if i.id not in seen], [i.id for i in items]


def load_seen(path: Path) -> dict[str, list[str]]:
    return json.loads(path.read_text()) if path.exists() else {}


def save_seen(path: Path, seen: dict[str, list[str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(seen, indent=1, sort_keys=True) + "\n")


INBOX_HEADER = (
    "# To look at\n\n"
    "New items from the discovery feeds, newest run first. "
    "Delete a section once you have reviewed it.\n"
)


def recent(items: list[Item], since: str) -> list[Item]:
    """Items dated on or after `since` (YYYY-MM-DD); undated items count as old."""
    return [i for i in items if i.date and i.date >= since]


def add_to_inbox(path: Path, day: str, found: dict[str, list[Item]]) -> None:
    """Put this run's new items at the top of the inbox; older sections stay below."""
    lines = [f"## Run of {day}", ""]
    for feed, items in found.items():
        if items:
            lines += [f"### {feed} ({len(items)} new)", ""]
            lines += [f"- {i.date} [{i.title}]({i.link})" for i in items]
            lines.append("")
    old = path.read_text() if path.exists() else INBOX_HEADER
    rest = old.removeprefix(INBOX_HEADER).lstrip("\n")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        INBOX_HEADER + "\n" + "\n".join(lines) + ("\n" + rest if rest else "")
    )
