# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
"""Damaged files next to the tool (configuration, own identifier names, plan, result record) are answered, never with an unhandled error."""
import pytest

import tester_config
import tester_plan
import tester_result_record

DAMAGED = ["[" * 200_000, '{"a": ' + "9" * 5000 + "}"]
IDS = ["deep", "long-number"]


@pytest.mark.parametrize("text", DAMAGED, ids=IDS)
def test_a_damaged_configuration_and_id_list_are_read_as_empty(tmp_path, monkeypatch, text):
    path = tmp_path / "damaged.json"
    path.write_text(text, encoding="utf-8")
    monkeypatch.setattr(tester_config, "CONFIG_PATH", str(path))
    monkeypatch.setattr(tester_config, "CUSTOM_IDS_PATH", str(path))
    assert tester_config.load_config() == {}
    assert tester_config._load_custom_id_names() == {}


@pytest.mark.parametrize("text", DAMAGED, ids=IDS)
def test_a_damaged_plan_and_result_record_are_refused(tmp_path, text):
    path = tmp_path / "damaged.json"
    path.write_text(text, encoding="utf-8")
    with pytest.raises(tester_plan.PlanError):
        tester_plan.load_plan(path)
    with pytest.raises(tester_result_record.RecordError):
        tester_result_record.load_record(path)
