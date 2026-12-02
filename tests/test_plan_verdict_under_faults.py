# =============================================================================
# URTC-TESTER - tests/test_plan_verdict_under_faults.py
# Copyright (C) 2026 JuanenRac (Electro Hobby 3D) <electrohobby3d@gmail.com>
# GPL-3.0-or-later - see LICENSE
# =============================================================================
"""A faulty bus can only make a verdict worse, never better: under generated bus scenarios a plan that passes did get its answers, and the outcome, the steps and the exit
status always agree.

The simulated head is run through seeded scenarios (frames lost, repeated, reordered, delayed, cut short, a silent head, a refused command). Whatever the scenario does:
the exit status is zero only for a plan that passed; a plan that passed has every step passed; a plan that passed has the answers of the head in its log (a verdict is never
given for a head that said nothing); and a plan that expects a head that is not there never passes. Simulation only: nothing here says how a real adapter behaves.
"""
from __future__ import annotations

import json
from pathlib import Path

import pytest

import tester_cli
from urtc_can import bus_scenario as bs

ROOT = Path(__file__).resolve().parents[1]
PLAN = str(ROOT / "plans" / "identify_and_selftest.json")
SEEDS = range(20)


def run_plan(capsys, tmp_path: Path, plan: str, seed: int, kinds):
    scenario = tmp_path / f"g{seed}.json"
    scenario.write_text(bs.generate(seed, kinds=kinds).to_json(), encoding="utf-8")
    code = tester_cli.main(["run-plan", plan, "--transport", "simulate", "--scenario", str(scenario), "--out", str(tmp_path / f"o{seed}"), "--json", "--timeout", "20"])
    return code, json.loads(capsys.readouterr().out)


@pytest.mark.parametrize("seed", SEEDS)
def test_outcome_steps_and_exit_status_agree_under_every_scenario(tmp_path, capsys, seed):
    code, result = run_plan(capsys, tmp_path, PLAN, seed, bs.GENERATED_KINDS + bs.NODE_PROFILES)
    outcomes = [step["outcome"] for step in result["steps"]]
    assert (code == 0) == (result["outcome"] == "pass"), f"seed {seed}: exit status {code} with outcome {result['outcome']}"
    if result["outcome"] == "pass":
        assert outcomes and all(outcome == "pass" for outcome in outcomes), f"seed {seed}: the plan passed with steps {outcomes}"
    else:
        assert any(outcome != "pass" for outcome in outcomes) or not outcomes, f"seed {seed}: the plan did not pass but every step did"


@pytest.mark.parametrize("seed", SEEDS)
def test_a_pass_always_has_the_answers_of_the_head_in_its_log(tmp_path, capsys, seed):
    code, result = run_plan(capsys, tmp_path, PLAN, seed, bs.GENERATED_KINDS)
    if result["outcome"] == "pass":
        assert "RX 0x" in Path(result["log"]).read_text(encoding="utf-8"), f"seed {seed}: the plan passed but the head never said anything"


@pytest.mark.parametrize("seed", SEEDS)
def test_a_head_that_is_not_there_never_passes_whatever_the_bus_does(tmp_path, capsys, seed):
    plan = tmp_path / "other_tool.json"
    plan.write_text(json.dumps({"format": 1, "name": "other-tool", "steps": [{"do": "query_version", "label": "answers", "min_version": "9.0.0"}]}), encoding="utf-8")
    code, result = run_plan(capsys, tmp_path, str(plan), seed, bs.GENERATED_KINDS + bs.NODE_PROFILES)
    assert code != 0 and result["outcome"] != "pass", f"seed {seed}: a version the head does not have was accepted"


def test_the_sweep_is_not_empty_some_scenarios_do_break_the_plan_and_some_do_not(tmp_path, capsys):
    outcomes = {run_plan(capsys, tmp_path, PLAN, seed, bs.GENERATED_KINDS + bs.NODE_PROFILES)[1]["outcome"] == "pass" for seed in SEEDS}
    assert outcomes == {True, False}
