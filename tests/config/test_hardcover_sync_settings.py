"""Tests for the Hardcover Sync settings tab registration and action buttons."""

import json

import pytest

import shelfmark.config.hardcover_sync_settings  # noqa: F401 - registers the tab
from shelfmark.core import settings_registry


def _field_map():
    tab = settings_registry.get_settings_tab("hardcover_sync")
    assert tab is not None
    return {field.key: field for field in tab.fields if hasattr(field, "key")}


def test_tab_is_registered():
    tab = settings_registry.get_settings_tab("hardcover_sync")

    assert tab is not None
    assert tab.display_name == "Hardcover Sync"


def test_everything_is_off_by_default():
    fields = _field_map()

    assert fields["HARDCOVER_SYNC_ENABLED"].default is False
    assert fields["AUTO_DOWNLOAD_ENABLED"].default is False


def test_schedule_and_content_type_defaults():
    fields = _field_map()

    assert fields["HARDCOVER_SYNC_INTERVAL"].default == 6
    assert fields["HARDCOVER_SYNC_INTERVAL"].min_value == 1
    assert fields["HARDCOVER_SYNC_INTERVAL_UNIT"].default == "hours"
    assert fields["HARDCOVER_SYNC_CONTENT_TYPE"].default == "audiobook"
    assert fields["HARDCOVER_SYNC_STATUSES"].default == ["1"]
    assert fields["AUTO_DOWNLOAD_SOURCE_PRIORITY"].default == []


def test_failed_downloads_are_retried_after_a_week_and_it_can_be_turned_off():
    field = _field_map()["AUTO_DOWNLOAD_RETRY_DAYS"]

    assert field.default == 7
    assert field.min_value == 0  # 0 is the off switch


def test_shelf_options_come_from_hardcover_statuses():
    options = _field_map()["HARDCOVER_SYNC_STATUSES"].options()

    assert {"value": "1", "label": "Want to Read"} in options


def _serialized_shelves():
    field = _field_map()["HARDCOVER_SYNC_STATUSES"]
    return settings_registry.serialize_field(field, "hardcover_sync")


@pytest.fixture
def config_file(tmp_path, monkeypatch):
    monkeypatch.setattr(settings_registry, "_get_config_dir", lambda: tmp_path)
    monkeypatch.delenv("HARDCOVER_SYNC_STATUSES", raising=False)
    path = tmp_path / "plugins" / "hardcover_sync.json"
    path.parent.mkdir()
    return path


def test_shelves_is_a_multi_select_dropdown():
    field = _serialized_shelves()

    assert field["type"] == "MultiSelectField"
    assert field["variant"] == "dropdown"
    assert field["placeholder"] == "Select shelves..."


@pytest.mark.parametrize(
    ("stored", "shown"),
    [
        (["1", "2"], ["1", "2"]),  # hand-edited list
        ("2", ["2"]),  # saved by the old single-choice dropdown
    ],
)
def test_existing_shelf_values_load(config_file, stored, shown):
    config_file.write_text(json.dumps({"HARDCOVER_SYNC_STATUSES": stored}))

    assert _serialized_shelves()["value"] == shown


def test_saving_shelves_stores_the_whole_list(config_file):
    config_file.write_text(json.dumps({"HARDCOVER_SYNC_STATUSES": "1"}))

    result = settings_registry.update_settings(
        "hardcover_sync", {"HARDCOVER_SYNC_STATUSES": ["1", "2", "5"]}
    )

    assert result["success"] is True
    assert json.loads(config_file.read_text())["HARDCOVER_SYNC_STATUSES"] == ["1", "2", "5"]
    assert _serialized_shelves()["value"] == ["1", "2", "5"]


def test_saving_other_settings_keeps_the_shelf_list(config_file):
    config_file.write_text(json.dumps({"HARDCOVER_SYNC_STATUSES": ["1", "2"]}))

    result = settings_registry.update_settings("hardcover_sync", {"HARDCOVER_SYNC_INTERVAL": 3})

    assert result["success"] is True
    assert json.loads(config_file.read_text())["HARDCOVER_SYNC_STATUSES"] == ["1", "2"]


def test_saving_no_shelves_is_refused(config_file):
    config_file.write_text(json.dumps({"HARDCOVER_SYNC_STATUSES": ["1", "2"]}))

    result = settings_registry.update_settings("hardcover_sync", {"HARDCOVER_SYNC_STATUSES": []})

    assert result["success"] is False
    assert "at least one shelf" in result["message"]
    assert json.loads(config_file.read_text())["HARDCOVER_SYNC_STATUSES"] == ["1", "2"]


def test_shelves_from_the_environment_are_comma_separated(monkeypatch):
    monkeypatch.setenv("HARDCOVER_SYNC_STATUSES", "1, 3")
    field = _field_map()["HARDCOVER_SYNC_STATUSES"]

    assert settings_registry.get_setting_value(field, "hardcover_sync") == ["1", "3"]


def test_action_buttons_are_registered():
    fields = _field_map()

    assert fields["sync_now"].callback is not None
    assert fields["sync_now_admin"].callback is not None
    assert fields["sync_now"].label == "Sync (all)"
    assert fields["sync_now_admin"].label == "Sync (admin)"


def test_sync_now_reports_busy_when_a_run_is_active(monkeypatch):
    monkeypatch.setattr("shelfmark.core.hardcover_scheduler.trigger_async", lambda **_: False)

    result = settings_registry.execute_action("hardcover_sync", "sync_now")

    assert result["success"] is False
    assert "already running" in result["message"]


def test_sync_now_starts_a_forced_run(monkeypatch):
    seen = []

    def _trigger(**kwargs):
        seen.append(kwargs)
        return True

    monkeypatch.setattr("shelfmark.core.hardcover_scheduler.trigger_async", _trigger)

    result = settings_registry.execute_action("hardcover_sync", "sync_now")

    assert result["success"] is True
    assert seen == [{"force": True, "scope": "all"}]


def test_sync_admin_starts_a_forced_admin_only_run(monkeypatch):
    seen = []

    def _trigger(**kwargs):
        seen.append(kwargs)
        return True

    monkeypatch.setattr("shelfmark.core.hardcover_scheduler.trigger_async", _trigger)

    result = settings_registry.execute_action("hardcover_sync", "sync_now_admin")

    assert result["success"] is True
    assert seen == [{"force": True, "scope": "admin"}]


def test_request_as_offers_both_and_ebook_sources_have_their_own_priority_list():
    fields = _field_map()
    options = fields["HARDCOVER_SYNC_CONTENT_TYPE"].options
    values = {o["value"] for o in (options() if callable(options) else options)}

    assert values == {"audiobook", "ebook", "both"}
    assert "AUTO_DOWNLOAD_EBOOK_SOURCE_PRIORITY" in fields
    assert fields["AUTO_DOWNLOAD_EBOOK_SOURCE_PRIORITY"].default == []
