# SPDX-FileCopyrightText: Copyright (c) 2022 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Configuration of pytest."""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from types import MappingProxyType
from typing import TYPE_CHECKING

import pytest
from click.testing import CliRunner

from pyvelocity.checks import Result
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files import ConfigurationFile
from pyvelocity.configurations.files.aggregation import ConfigurationFiles
from pyvelocity.configurations.files.py_project_toml import PyProjectToml

if TYPE_CHECKING:
    from collections.abc import Callable
    from collections.abc import Generator
    from collections.abc import Mapping

    from pyvelocity.configurations.files.sections.setuptools import Setuptools


def _copy_project_files(resource_path_root: Path, files: list[str], directory: Path) -> None:
    """Copy the resources as pyproject.toml and, when the second one is given, README.md."""
    # The README.md is optional, so the lengths may differ.
    for file, name in zip(files, ("pyproject.toml", "README.md"), strict=False):
        shutil.copy(resource_path_root / file, directory / name)


@pytest.fixture
def configured_cli_runner(
    tmp_path: Path,
    resource_path_root: Path,
    files: list[str],
) -> Generator[CliRunner, None, None]:
    """Prepare CLI runner with pyproject.toml, and README.md if given, in temporary directory."""
    runner = CliRunner()
    with runner.isolated_filesystem(temp_dir=tmp_path) as temp_dir:
        _copy_project_files(resource_path_root, files, Path(temp_dir))
        yield runner


@pytest.fixture
# Reason: Using fixture. pylint: disable-next=redefined-outer-name
def cli_runner_with_setup_cfg(configured_cli_runner: CliRunner, request: pytest.FixtureRequest) -> CliRunner:
    """Add setup.cfg with the content given by indirect parametrization to the CLI runner's directory."""
    Path("setup.cfg").write_text(request.param, encoding="utf-8")
    return configured_cli_runner


@pytest.fixture
# Reason: Using fixture. pylint: disable-next=redefined-outer-name
def setup_cfg(ch_tmp_path: Path, request: pytest.FixtureRequest) -> Path:
    """Create setup.cfg with the content given by indirect parametrization in temporary directory."""
    path = ch_tmp_path / "setup.cfg"
    path.write_text(request.param, encoding="utf-8")
    return path


@pytest.fixture
def ch_tmp_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Change directory to temporary directory."""
    monkeypatch.chdir(tmp_path)
    return tmp_path


@pytest.fixture
# Reason: Using fixture. pylint: disable-next=redefined-outer-name
def configured_tmp_path(ch_tmp_path: Path, resource_path_root: Path, files: list[str]) -> Path:
    """Prepare pyproject.toml, and README.md if given, in temporary directory."""
    _copy_project_files(resource_path_root, files, ch_tmp_path)
    return ch_tmp_path


# Sections of pyproject.toml that pass every advice of the line-length check, each given as its lines.
LINE_LENGTH_SECTIONS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "tool.docformatter": ("wrap-descriptions = 119", "wrap-summaries = 119"),
        "tool.flake8": ("max_line_length = 109", 'extend_select = ["B9"]', 'extend_ignore = ["E501"]'),
        "tool.ruff": ("line-length = 119",),
        "tool.pylint": ('disable = ["line-too-long"]',),
    },
)


@pytest.fixture
# Reason: Pylint reports requesting the ch_tmp_path fixture by its argument name as redefining it:
# - redefined-outer-name / W0621 - Pylint documentation
#   https://pylint.readthedocs.io/en/stable/user_guide/messages/warning/redefined-outer-name.html
# pylint: disable-next=redefined-outer-name
def line_length_py_project_toml(ch_tmp_path: Path, request: pytest.FixtureRequest) -> Path:
    """Write pyproject.toml of `LINE_LENGTH_SECTIONS` with the sections given by indirect parametrization.

    Each given section replaces the one of the same name or is added, and a section given as None is removed, so that
    each test case states only the settings it is about.
    """
    return _write_py_project_toml(ch_tmp_path, LINE_LENGTH_SECTIONS, request.param)


# Sections of pyproject.toml that pass the ruff-external check while it applies, each given as its lines.
RUFF_EXTERNAL_SECTIONS: Mapping[str, tuple[str, ...]] = MappingProxyType(
    {
        "tool.flake8": ('extend_select = ["B9"]',),
        "tool.ruff.lint": ('select = ["ALL"]', 'external = ["B043", "B901", "B903", "B909", "B950", "DUO", "H"]'),
    },
)


@pytest.fixture
# Reason: Pylint reports requesting the ch_tmp_path fixture by its argument name as redefining it:
# - redefined-outer-name / W0621 - Pylint documentation
#   https://pylint.readthedocs.io/en/stable/user_guide/messages/warning/redefined-outer-name.html
# pylint: disable-next=redefined-outer-name
def ruff_external_py_project_toml(ch_tmp_path: Path, request: pytest.FixtureRequest) -> Path:
    """Write pyproject.toml of `RUFF_EXTERNAL_SECTIONS` with the sections given by indirect parametrization.

    The given sections are merged the same way as `line_length_py_project_toml`.
    """
    return _write_py_project_toml(ch_tmp_path, RUFF_EXTERNAL_SECTIONS, request.param)


@pytest.fixture
# Reason: Pylint reports requesting the ch_tmp_path fixture by its argument name as redefining it:
# - redefined-outer-name / W0621 - Pylint documentation
#   https://pylint.readthedocs.io/en/stable/user_guide/messages/warning/redefined-outer-name.html
# pylint: disable-next=redefined-outer-name
def sections_py_project_toml(ch_tmp_path: Path, request: pytest.FixtureRequest) -> Path:
    """Write pyproject.toml of only the sections given by indirect parametrization."""
    return _write_py_project_toml(ch_tmp_path, {}, request.param)


def _write_py_project_toml(
    directory: Path,
    default_sections: Mapping[str, tuple[str, ...]],
    given_sections: Mapping[str, tuple[str, ...] | None],
) -> Path:
    """Write pyproject.toml of the default sections, replaced, added, or removed (by None) by the given ones."""
    sections = {**default_sections, **given_sections}
    content = "\n".join(
        f"[{name}]\n" + "\n".join(lines) + "\n" for name, lines in sections.items() if lines is not None
    )
    path = directory / "pyproject.toml"
    path.write_text(content, encoding="utf-8")
    return path


def _create_temp_pyproject_toml(content: str) -> PyProjectToml:
    """Create a temporary pyproject.toml file with the given content and return PyProjectToml object."""
    with tempfile.NamedTemporaryFile(mode="w", suffix=".toml", delete=False) as f:
        f.write(content)
        temp_path = Path(f.name)

    try:
        return PyProjectToml(temp_path)
    finally:
        temp_path.unlink()  # Clean up the temporary file


@pytest.fixture
def configuration_files() -> ConfigurationFiles:
    """Fixture providing a ConfigurationFiles instance."""
    return ConfigurationFiles()


@pytest.fixture
# Reason: Using fixture. pylint: disable-next=redefined-outer-name
def configurations(configuration_files: ConfigurationFiles) -> Configurations:
    """Fixture providing a Configurations instance."""
    return Configurations(configuration_files)


@pytest.fixture
def failed_result() -> Result:
    """Fixture providing a failed Result for testing."""
    return Result("test", is_ok=False, message="Test failure message")


@pytest.fixture
def mock_setuptools() -> Setuptools:
    """Fixture providing a real Setuptools object for testing."""
    # Create a temporary pyproject.toml with setuptools configuration
    content = """[tool.setuptools]
zip-safe = "false"
package-data = {"*" = ["py.typed"]}
"""
    pyproject_toml = _create_temp_pyproject_toml(content)
    setuptools = pyproject_toml.setuptools

    # Ensure setuptools is not None (it should never be with valid config)
    if setuptools is None:
        msg = "Failed to create setuptools configuration"
        raise RuntimeError(msg)

    # Add packages attribute for typed check compatibility
    setuptools.packages = ["testpackage"]  # type: ignore[attr-defined]

    return setuptools


@pytest.fixture
def mock_setuptools_with_packages() -> Callable[[list[str]], Setuptools]:
    """Fixture providing a real Setuptools object factory with specific packages."""

    def _mock_setuptools_with_packages(packages: list[str]) -> Setuptools:
        # Create a temporary pyproject.toml with setuptools configuration
        content = """[tool.setuptools]
zip-safe = "false"
package-data = {"*" = ["py.typed"]}
"""
        pyproject_toml = _create_temp_pyproject_toml(content)
        setuptools = pyproject_toml.setuptools

        # Ensure setuptools is not None (it should never be with valid config)
        if setuptools is None:
            msg = "Failed to create setuptools configuration"
            raise RuntimeError(msg)

        # Set the specific packages for this instance
        setuptools.packages = packages  # type: ignore[attr-defined]

        return setuptools

    return _mock_setuptools_with_packages


@pytest.fixture
def mock_config_file() -> ConfigurationFile:
    """Fixture providing a mock ConfigurationFile for testing."""

    class MockConfigFile(ConfigurationFile):
        """Mock implementation of ConfigurationFile interface."""

        def __init__(self, name: str = "test.toml") -> None:
            self._name = name

        @property
        def name(self) -> str:
            return self._name

    return MockConfigFile()


@pytest.fixture
def temp_setup_py() -> Generator[Path, None, None]:
    """Fixture providing a temporary setup.py file for testing legacy file detection."""
    setup_py_path = Path("setup.py")

    # Create a minimal setup.py content
    setup_py_content = '''"""Setup script for testing legacy file detection."""

from setuptools import setup

setup(
    name="test-package",
    version="0.1.0",
    description="Test package for legacy file detection",
)
'''

    # Create the setup.py file
    setup_py_path.write_text(setup_py_content, encoding="utf-8")

    try:
        yield setup_py_path
    finally:
        # Clean up - remove the file after test
        if setup_py_path.exists():
            setup_py_path.unlink()


@pytest.fixture
def mock_py_project_toml_with_typing_classifier() -> PyProjectToml:
    """Fixture providing a real pyproject.toml with 'Typing :: Typed' classifier."""
    content = """[project]
name = "test"
version = "0.1.0"
description = "Test project"
readme = "README.md"
requires-python = ">=3.9"
classifiers = [
    "Development Status :: 4 - Beta",
    "Typing :: Typed"
]
"""
    return _create_temp_pyproject_toml(content)


@pytest.fixture
def mock_py_project_toml_without_typing_classifier() -> PyProjectToml:
    """Fixture providing a real pyproject.toml without 'Typing :: Typed' classifier."""
    content = """[project]
name = "test"
version = "0.1.0"
description = "Test project"
readme = "README.md"
requires-python = ">=3.9"
classifiers = [
    "Development Status :: 4 - Beta",
    "License :: OSI Approved"
]
"""
    return _create_temp_pyproject_toml(content)


@pytest.fixture
def mock_py_project_toml_empty_classifiers() -> PyProjectToml:
    """Fixture providing a real pyproject.toml with empty classifiers list."""
    content = """[project]
name = "test"
version = "0.1.0"
description = "Test project"
readme = "README.md"
requires-python = ">=3.9"
classifiers = []
"""
    return _create_temp_pyproject_toml(content)


@pytest.fixture
def mock_py_project_toml_non_list_classifiers() -> PyProjectToml:
    """Fixture providing a real pyproject.toml with non-list classifiers."""
    content = """[project]
name = "test"
version = "0.1.0"
description = "Test project"
readme = "README.md"
requires-python = ">=3.9"
classifiers = "not-a-list"
"""
    return _create_temp_pyproject_toml(content)


@pytest.fixture
def mock_py_project_toml_no_project() -> PyProjectToml:
    """Fixture providing a real pyproject.toml with no project section."""
    content = """[tool.setuptools]
zip-safe = "false"
"""
    return _create_temp_pyproject_toml(content)


@pytest.fixture
def mock_py_project_toml_no_classifiers() -> PyProjectToml:
    """Fixture providing a real pyproject.toml with no classifiers field."""
    content = """[project]
name = "test"
version = "0.1.0"
description = "Test project"
readme = "README.md"
requires-python = ">=3.9"
"""
    return _create_temp_pyproject_toml(content)
