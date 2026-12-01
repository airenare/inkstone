"""Server-side Obsidian Tasks plugin query engine.

Implements a subset of the Tasks plugin's query language for
```tasks fenced blocks:
  not done / done, due <date expr>, no/has due date,
  tags include / do not include, path includes / does not include,
  filename includes, description includes / does not include,
  priority is [above|below] <level>, sort by, limit, hide due date.

Only converters.py imports from this module.
"""
import re
from datetime import date, datetime, timedelta
from html import escape
from zoneinfo import ZoneInfo

from config import TIMEZONE

_TASK_RE = re.compile(r"^\s*[-*+] \[([^\]])\] (.*)$")
_DUE_RE = re.compile(r"\U0001F4C5\s*(\d{4}-\d{2}-\d{2})")
_DATE_FIELDS_RE = re.compile(
    r"\s*[\U0001F4C5\U0001F6EB⏳✅➕❌]\s*"
    r"\d{4}-\d{2}-\d{2}"
)
_TAG_RE = re.compile(r"(?<!\w)#([A-Za-z][\w/-]*)")
_PRIORITY = {
    "\U0001F53A": 0,  # highest
    "⏫": 1,      # high
    "\U0001F53C": 2,  # medium
    "": 3,            # none
    "\U0001F53D": 4,  # low
    "⏬": 5,      # lowest
}
_PRIORITY_NAMES = {
    "highest": 0, "high": 1, "medium": 2, "none": 3, "low": 4, "lowest": 5,
}
_WEEKDAYS = [
    "monday", "tuesday", "wednesday", "thursday", "friday",
    "saturday", "sunday",
]
_FENCE_OPEN = re.compile(r"^(`{3,}|~{3,})(\w*)")

# Render-date tracking: pages using relative dates ("due today") must be
# re-rendered when the calendar day changes.
_state = {"date": None, "relative": False}
try:
    _TZ = ZoneInfo(TIMEZONE) if TIMEZONE else None
except Exception:
    print(f"WARNING: invalid TIMEZONE '{TIMEZONE}'. Ignoring.")
    _TZ = None


def today():
    """Today's date in the configured timezone (server-local if unset)."""
    return datetime.now(_TZ).date()


def begin_render():
    """Call at the start of a full vault load."""
    _state["date"] = today()
    _state["relative"] = False


def date_rolled_over():
    """True if a relative-date query was rendered on an earlier day."""
    return _state["relative"] and _state["date"] != today()


def extract_tasks(md):
    """Return the checkbox tasks found in a note body (outside fences)."""
    tasks = []
    fence = None
    for line in md.split("\n"):
        stripped = line.lstrip()
        if fence is None:
            m = _FENCE_OPEN.match(stripped)
            if m:
                fence = m.group(1)
                continue
        else:
            if re.match(r"^" + re.escape(fence) + r"`*~*\s*$", stripped):
                fence = None
            continue
        m = _TASK_RE.match(line)
        if not m:
            continue
        status, text = m.groups()
        due_m = _DUE_RE.search(text)
        due = None
        if due_m:
            try:
                due = date.fromisoformat(due_m.group(1))
            except ValueError:
                due = None
        priority = 3
        for emoji, rank in _PRIORITY.items():
            if emoji and emoji in text:
                priority = rank
                break
        tasks.append({
            "text": text.strip(),
            "done": status.lower() == "x",
            "due": due,
            "priority": priority,
            "tags": sorted({t.lower() for t in _TAG_RE.findall(text)}),
        })
    return tasks


def _week_bounds(today):
    start = today - timedelta(days=today.weekday())
    return start, start + timedelta(days=6)


def _parse_date_expr(expr, today):
    """Return (start, end) inclusive for a date expression, or None."""
    expr = expr.strip().lower()
    if expr == "today":
        return today, today
    if expr == "tomorrow":
        d = today + timedelta(days=1)
        return d, d
    if expr == "yesterday":
        d = today - timedelta(days=1)
        return d, d
    if expr in ("this week", "next week", "last week"):
        shift = {"this week": 0, "next week": 7, "last week": -7}[expr]
        return _week_bounds(today + timedelta(days=shift))
    m = re.match(r"^(this|next|last) (\w+)$", expr)
    if m and m.group(2) in _WEEKDAYS:
        start, _ = _week_bounds(today)
        shift = {"this": 0, "next": 7, "last": -7}[m.group(1)]
        d = start + timedelta(days=_WEEKDAYS.index(m.group(2)) + shift)
        return d, d
    m = re.match(r"^in (\d+) days?$", expr)
    if m:
        d = today + timedelta(days=int(m.group(1)))
        return d, d
    try:
        d = date.fromisoformat(expr)
        return d, d
    except ValueError:
        return None


def _parse_query(text):
    """Parse query lines into (filters, sort_keys, limit, hide)."""
    filters = []
    sorts = []
    limit = None
    hide = set()
    for raw in text.split("\n"):
        line = raw.strip()
        low = line.lower()
        if not line or low.startswith("#"):
            continue
        if low == "not done":
            filters.append(lambda t, td: not t["done"])
        elif low == "done":
            filters.append(lambda t, td: t["done"])
        elif low == "no due date":
            filters.append(lambda t, td: t["due"] is None)
        elif low == "has due date":
            filters.append(lambda t, td: t["due"] is not None)
        elif low.startswith("due "):
            filters.append(_due_filter(low[4:]))
        elif low.startswith("sort by "):
            parts = low[8:].split()
            if parts:
                sorts.append((parts[0], "reverse" in parts[1:]))
        elif low.startswith("limit"):
            m = re.search(r"(\d+)", low)
            if m:
                limit = int(m.group(1))
        elif low.startswith("hide "):
            hide.add(low[5:].strip())
        else:
            f = _text_filter(line)
            if f:
                filters.append(f)
    return filters, sorts, limit, hide


def _due_filter(expr):
    m = re.match(r"^(before|after|on)?\s*(.+)$", expr)
    kind, rest = m.group(1), m.group(2)
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", rest.strip()):
        _state["relative"] = True

    def check(task, today):
        due = task["due"]
        if due is None:
            return False
        span = _parse_date_expr(rest, today)
        if span is None:
            return False
        start, end = span
        if kind == "before":
            return due < start
        if kind == "after":
            return due > end
        return start <= due <= end

    return check


def _text_filter(line):
    low = line.lower()
    m = re.match(
        r"^(tags?|path|filename|description) "
        r"(include|includes|do not include|does not include) (.+)$",
        low,
    )
    if m:
        field, op, needle = m.groups()
        negate = "not" in op
        needle = needle.strip().lstrip("#") if field.startswith("tag") \
            else needle.strip()

        def check(task, today):
            if field.startswith("tag"):
                hit = any(
                    t == needle or t.startswith(needle + "/")
                    for t in task["tags"]
                )
            elif field == "description":
                hit = needle in task["text"].lower()
            elif field == "filename":
                hit = needle in task["filename"].lower()
            else:
                hit = needle in task["path"].lower()
            return hit != negate

        return check
    m = re.match(r"^priority is (above |below )?(\w+)$", low)
    if m and m.group(2) in _PRIORITY_NAMES:
        rank = _PRIORITY_NAMES[m.group(2)]
        mode = (m.group(1) or "").strip()

        def check(task, today):
            if mode == "above":
                return task["priority"] < rank
            if mode == "below":
                return task["priority"] > rank
            return task["priority"] == rank

        return check
    return None


def _sort_key(name):
    far = date.max
    return {
        "due": lambda t: t["due"] or far,
        "priority": lambda t: t["priority"],
        "path": lambda t: t["path"].lower(),
        "description": lambda t: t["text"].lower(),
        "done": lambda t: t["done"],
    }.get(name)


def _render_task(task, hide_due):
    text = task["text"]
    if hide_due:
        text = _DATE_FIELDS_RE.sub(
            lambda m: m.group(0) if "\U0001F4C5" not in m.group(0) else "",
            text,
        ).strip()
    from obsidian_syntax import _render_inline
    checked = " checked" if task["done"] else ""
    return (
        f'<li><input type="checkbox" disabled{checked}> '
        f"{_render_inline(text)}</li>"
    )


def _run_query(query_text, dataview_index, today):
    filters, sorts, limit, hide = _parse_query(query_text)
    tasks = []
    for entry in dataview_index.values():
        path = entry["file"].get("path", "")
        for t in entry.get("tasks", []):
            tasks.append({
                **t,
                "path": path,
                "filename": path.rsplit("/", 1)[-1],
            })
    tasks = [t for t in tasks if all(f(t, today) for f in filters)]
    for name, rev in reversed(sorts):
        key = _sort_key(name)
        if key:
            tasks.sort(key=key, reverse=rev)
    if limit is not None:
        tasks = tasks[:limit]
    if not tasks:
        return '<p class="tasks-empty">0 tasks</p>'
    hide_due = "due date" in hide
    items = "\n".join(_render_task(t, hide_due) for t in tasks)
    return f'<ul class="checkbox-list tasks-list">\n{items}\n</ul>'


def convert_tasks(md, dataview_index, today=None):
    """Replace ```tasks ... ``` fenced blocks with rendered HTML.

    Blocks nested inside another fenced block are left as literal code.
    """
    today = today or globals()["today"]()
    lines = md.split("\n")
    output = []
    fence_marker = None
    i = 0
    while i < len(lines):
        line = lines[i]
        if fence_marker is None:
            m = _FENCE_OPEN.match(line)
            if m and m.group(2).lower() == "tasks":
                marker = m.group(1)
                i += 1
                buf = []
                while i < len(lines) and not lines[i].startswith(marker):
                    buf.append(lines[i])
                    i += 1
                try:
                    body = _run_query(
                        "\n".join(buf), dataview_index, today
                    )
                except Exception as e:
                    body = (
                        f'<div class="dataview-error">'
                        f"Tasks error: {escape(str(e))}</div>"
                    )
                output.append(f'<div class="tasks">\n{body}\n</div>')
            elif m:
                fence_marker = m.group(1)
                output.append(line)
            else:
                output.append(line)
        else:
            output.append(line)
            if re.match(
                r"^" + re.escape(fence_marker) + r"`*~*\s*$", line
            ):
                fence_marker = None
        i += 1
    return "\n".join(output)
