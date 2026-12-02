"""Unit tests for tasks.py — Obsidian Tasks query blocks."""
from datetime import date

from tasks import convert_tasks, extract_tasks

TODAY = date(2026, 12, 1)


def _index(body, path="/vault/Tasks/Inbox.md"):
    return {path: {"file": {"path": path}, "tasks": extract_tasks(body)}}


def test_extract_skips_fences_and_reads_due():
    body = "- [ ] a #call 📅 2026-12-01\n```\n- [ ] no\n```\n- [x] b"
    tasks = extract_tasks(body)
    assert [t["text"] for t in tasks][0].startswith("a")
    assert len(tasks) == 2
    assert tasks[0]["due"] == TODAY and tasks[1]["done"]


def test_due_today_renders_task():
    idx = _index("- [ ] Call B&R 📅 2026-12-01\n- [ ] later 📅 2027-01-01")
    md = "```tasks\nnot done\ndue today\nsort by due\n```"
    out = convert_tasks(md, idx, today=TODAY)
    assert "Call B&amp;R" in out and "later" not in out
    assert "```" not in out


def test_empty_result_says_zero_tasks():
    idx = _index("- [x] done 📅 2026-12-01")
    out = convert_tasks("```tasks\nnot done\n```", idx, today=TODAY)
    assert "0 tasks" in out


def test_before_tags_path_filters():
    idx = _index("- [ ] old #waiting 📅 2026-11-01\n- [ ] new 📅 2026-12-09")
    q = "```tasks\nnot done\ndue before today\ntags include #waiting\n"
    q += "path includes Tasks/\n```"
    out = convert_tasks(q, idx, today=TODAY)
    assert "old" in out and "new" not in out


def test_nested_fence_left_literal():
    idx = _index("- [ ] x")
    md = "````md\n```tasks\nnot done\n```\n````"
    assert convert_tasks(md, idx, today=TODAY) == md


def test_rollover_only_for_relative_dates(monkeypatch):
    import tasks

    # Isolate module state so other tests never see a stale render date.
    monkeypatch.setattr(tasks, "_state", {"date": None, "relative": False})

    idx = _index("- [ ] x 📅 2026-12-01")
    monkeypatch.setattr(tasks, "today", lambda: date(2026, 12, 1))
    tasks.begin_render()
    convert_tasks("```tasks\ndue on 2026-12-01\n```", idx, today=TODAY)
    monkeypatch.setattr(tasks, "today", lambda: date(2026, 12, 2))
    assert not tasks.date_rolled_over()

    monkeypatch.setattr(tasks, "today", lambda: date(2026, 12, 1))
    tasks.begin_render()
    convert_tasks("```tasks\ndue today\n```", idx, today=TODAY)
    assert not tasks.date_rolled_over()
    monkeypatch.setattr(tasks, "today", lambda: date(2026, 12, 2))
    assert tasks.date_rolled_over()
