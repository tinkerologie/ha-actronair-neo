"""Tests for the HA Next Home Assistant package constraints helper and workflow."""

from __future__ import annotations

import importlib.machinery
import importlib.util
import io
import sys
from pathlib import Path
from typing import TYPE_CHECKING

import pytest
import yaml

if TYPE_CHECKING:
    from types import ModuleType

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPT = REPO_ROOT / "script" / "ha-next" / "package_constraints.py"
WORKFLOW = REPO_ROOT / ".github" / "workflows" / "ha-next.yml"


@pytest.fixture
def constraints_module(monkeypatch: pytest.MonkeyPatch) -> ModuleType:
    """Load the standalone package_constraints script."""
    spec = importlib.util.spec_from_file_location("ha_next_package_constraints", SCRIPT)
    assert spec is not None
    assert spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


def test_find_package_constraints_returns_installed_file(
    constraints_module: ModuleType,
) -> None:
    path = constraints_module.find_package_constraints()

    assert path is not None
    assert path.name == "package_constraints.txt"
    assert path.is_file()
    assert "habluetooth==" in path.read_text(encoding="utf-8")


def test_find_package_constraints_without_importing_homeassistant(
    constraints_module: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    pkg_dir = tmp_path / "homeassistant"
    pkg_dir.mkdir()
    init_file = pkg_dir / "__init__.py"
    init_file.write_text("raise RuntimeError('must not execute')\n", encoding="utf-8")
    constraints = pkg_dir / "package_constraints.txt"
    constraints.write_text("habluetooth==7.2.1\n", encoding="utf-8")

    fake_spec = importlib.machinery.ModuleSpec(
        "homeassistant", loader=None, origin=str(init_file)
    )
    monkeypatch.setattr(
        constraints_module.importlib.util, "find_spec", lambda _name: fake_spec
    )

    assert constraints_module.find_package_constraints() == constraints.resolve()


@pytest.mark.parametrize(
    "spec",
    [
        None,
        importlib.machinery.ModuleSpec("homeassistant", loader=None, origin=None),
    ],
)
def test_find_package_constraints_missing_spec_or_origin(
    constraints_module: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    spec: importlib.machinery.ModuleSpec | None,
) -> None:
    monkeypatch.setattr(
        constraints_module.importlib.util, "find_spec", lambda _name: spec
    )

    assert constraints_module.find_package_constraints() is None


def test_find_package_constraints_missing_file_returns_none(
    constraints_module: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    pkg_dir = tmp_path / "homeassistant"
    pkg_dir.mkdir()
    init_file = pkg_dir / "__init__.py"
    init_file.write_text("", encoding="utf-8")
    fake_spec = importlib.machinery.ModuleSpec(
        "homeassistant", loader=None, origin=str(init_file)
    )
    monkeypatch.setattr(
        constraints_module.importlib.util, "find_spec", lambda _name: fake_spec
    )

    assert constraints_module.find_package_constraints() is None


def test_find_package_constraints_rejects_symlink_escape(
    constraints_module: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    pkg_dir = tmp_path / "homeassistant"
    pkg_dir.mkdir()
    init_file = pkg_dir / "__init__.py"
    init_file.write_text("", encoding="utf-8")
    outside = tmp_path / "outside.txt"
    outside.write_text("habluetooth==999.0.0\n", encoding="utf-8")
    (pkg_dir / "package_constraints.txt").symlink_to(outside)

    fake_spec = importlib.machinery.ModuleSpec(
        "homeassistant", loader=None, origin=str(init_file)
    )
    monkeypatch.setattr(
        constraints_module.importlib.util, "find_spec", lambda _name: fake_spec
    )

    assert constraints_module.find_package_constraints() is None


def test_main_prints_path_and_writes_github_output(
    constraints_module: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    expected = tmp_path / "package_constraints.txt"
    monkeypatch.setattr(
        constraints_module, "find_package_constraints", lambda: expected
    )
    github_output = tmp_path / "github_output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(github_output))
    stdout = io.StringIO()
    monkeypatch.setattr(sys, "stdout", stdout)

    assert constraints_module.main() == 0
    assert stdout.getvalue() == f"{expected}\n"
    assert github_output.read_text(encoding="utf-8") == f"constraints_file={expected}\n"


def test_main_handles_absent_constraints_file(
    constraints_module: ModuleType,
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
) -> None:
    monkeypatch.setattr(constraints_module, "find_package_constraints", lambda: None)
    github_output = tmp_path / "github_output"
    monkeypatch.setenv("GITHUB_OUTPUT", str(github_output))
    stdout = io.StringIO()
    monkeypatch.setattr(sys, "stdout", stdout)

    assert constraints_module.main() == 0
    assert stdout.getvalue() == ""
    assert github_output.read_text(encoding="utf-8") == "constraints_file=\n"


def test_ha_next_workflow_applies_homeassistant_package_constraints() -> None:
    workflow = yaml.safe_load(WORKFLOW.read_text(encoding="utf-8"))
    steps = {
        step["id"]: step for step in workflow["jobs"]["check"]["steps"] if "id" in step
    }

    install_run = steps["install"]["run"]
    assert "script/ha-next/package_constraints.py" in install_run
    assert "--no-deps" in install_run
    assert "-c" in install_run

    tests_step = steps["tests"]
    assert (
        tests_step["env"]["HA_CONSTRAINTS"]
        == "${{ steps.install.outputs.constraints_file }}"
    )
    assert "-c" in tests_step["run"]
