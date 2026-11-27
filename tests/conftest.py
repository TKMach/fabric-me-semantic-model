import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from me_model.runner import Model  # noqa: E402


@pytest.fixture(scope="session")
def dataset(tmp_path_factory):
    out = tmp_path_factory.mktemp("data")
    subprocess.run([sys.executable, str(ROOT / "scripts" / "generate_synthetic_data.py"), "--out", str(out), "--seed", "7"], check=True)
    return out, json.loads((out / "manifest.json").read_text())["expected"]


@pytest.fixture(scope="session")
def built(dataset):
    data_dir, _ = dataset
    m = Model()
    m.build(data_dir)
    return m


@pytest.fixture()
def fresh(dataset):
    """A private model for tests that tamper with tables."""
    data_dir, _ = dataset
    m = Model()
    m.build(data_dir)
    return m
