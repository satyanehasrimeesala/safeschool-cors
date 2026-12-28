"""Offline tests for tracker_db.py."""

from src.tracker_db import init_db, get_school_tasks, update_task_status, DEFAULT_ITEMS


def test_tracker_crud(tmp_path):
    db_file = tmp_path / "test_tracker.db"
    init_db(db_file)

    df = get_school_tasks(db_file, "SCH001")
    assert len(df) == len(DEFAULT_ITEMS)
    assert all(df["status"] == "Pending")

    update_task_status(db_file, "SCH001", "Drill held this term", "Done")
    updated = get_school_tasks(db_file, "SCH001")
    row = updated[updated["item_name"] == "Drill held this term"].iloc[0]
    assert row["status"] == "Done"
