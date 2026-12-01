import importlib.util
import os

import pytest

HERE = os.path.dirname(__file__)
spec = importlib.util.spec_from_file_location("run_extension", os.path.join(HERE, "..", "scripts", "run_extension.py"))
run_extension = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_extension)


def test_cohort_excludes_exposed_seeds():
    assert not set(run_extension.SEEDS) & {0, 1, 99}
    assert len(run_extension.SEEDS) == 7


def test_preflight_refuses_bad_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: ["changed: x"])
    with pytest.raises(SystemExit):
        run_extension.preflight()


def test_preflight_refuses_existing_output(tmp_path, monkeypatch):
    monkeypatch.setattr(run_extension.integrity, "check_seal", lambda pkg: [])
    monkeypatch.setattr(run_extension, "OUT", str(tmp_path))
    with pytest.raises(SystemExit):
        run_extension.preflight()
