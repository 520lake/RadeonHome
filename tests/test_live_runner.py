from pathlib import Path

import pytest

from radeon_home import live_runner


def test_unknown_run_is_explicit() -> None:
    with pytest.raises(KeyError):
        live_runner.describe_run("missing")


def test_physical_instruction_selects_semantically_matching_seed() -> None:
    seed, object_id = live_runner.physical_task_for_instruction("把垃圾扔进垃圾桶")
    assert seed == live_runner.PHYSICAL_SEED_BY_OBJECT["trash"]
    assert object_id == "trash"


def test_artifact_rejects_path_traversal(monkeypatch, tmp_path: Path) -> None:
    run_dir = tmp_path / "run-a"
    run_dir.mkdir()
    (run_dir / "ok.txt").write_text("ok")
    monkeypatch.setattr(live_runner, "_runs", {"run-a": {"output_dir": run_dir}})
    assert live_runner.resolve_artifact("run-a", "ok.txt").read_text() == "ok"
    with pytest.raises(KeyError):
        live_runner.resolve_artifact("run-a", "../ok.txt")
