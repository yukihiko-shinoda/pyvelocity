# SPDX-FileCopyrightText: Copyright (c) 2025 Yukihiko Shinoda
# SPDX-License-Identifier: MIT
"""Tests for zip-safe-false check."""

import pytest

from pyvelocity.checks.zip_safe_false import ZipSafeFalse
from pyvelocity.configurations.aggregation import Configurations
from pyvelocity.configurations.files.aggregation import ConfigurationFiles


class TestZipSafeFalse:
    """Test for ZipSafeFalse check."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_message", "expect_is_ok"),
        [
            pytest.param(
                {"tool.setuptools": ('zip-safe = "false"',)},
                "",
                True,
                id="zip-safe-false",
            ),
            pytest.param(
                {"tool.setuptools": ('zip-safe = "true"',)},
                (
                    "zip-safe should be \"false\", but found 'true' "
                    "in [tool.setuptools] section of pyproject.toml. "
                    "New users of setuptools should not attempt to create egg files "
                    "using the deprecated build_egg command."
                ),
                False,
                id="zip-safe-true",
            ),
            pytest.param(
                {"tool.setuptools": ()},
                "zip-safe field is missing in [tool.setuptools] section of pyproject.toml",
                False,
                id="zip-safe-missing",
            ),
            pytest.param(
                {"project": ()},
                "[tool.setuptools] section is missing in pyproject.toml",
                False,
                id="setuptools-missing",
            ),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_zip_safe_false_check(
        configuration_files: ConfigurationFiles,
        configurations: Configurations,
        expect_message: str,
        *,
        expect_is_ok: bool,
    ) -> None:
        """Tests zip-safe-false check scenarios."""
        zip_safe_false_check = ZipSafeFalse(configuration_files, configurations)
        result = zip_safe_false_check.execute()
        assert result.message == expect_message
        assert result.is_ok == expect_is_ok

    @staticmethod
    @pytest.mark.usefixtures("ch_tmp_path")
    def test_no_pyproject_toml(configuration_files: ConfigurationFiles, configurations: Configurations) -> None:
        """Tests case when no pyproject.toml exists."""
        zip_safe_false_check = ZipSafeFalse(configuration_files, configurations)
        result = zip_safe_false_check.execute()
        assert result.message == "pyproject.toml is required for zip-safe-false check"
        assert result.is_ok is False


class TestZipSafeFalseValueHandling:
    """Test value handling logic for ZipSafeFalse."""

    @staticmethod
    # usefixtures sets the fixture up before configuration_files, which reads pyproject.toml when created.
    @pytest.mark.usefixtures("sections_py_project_toml")
    @pytest.mark.parametrize(
        ("sections_py_project_toml", "expect_is_ok"),
        [
            pytest.param({"tool.setuptools": ("zip-safe = false",)}, True, id="false"),
            pytest.param({"tool.setuptools": ('zip-safe = "false"',)}, True, id="false-string"),
            pytest.param({"tool.setuptools": ('zip-safe = "False"',)}, True, id="false-capitalized"),
            pytest.param({"tool.setuptools": ('zip-safe = "FALSE"',)}, True, id="false-uppercase"),
            pytest.param({"tool.setuptools": ("zip-safe = true",)}, False, id="true"),
            pytest.param({"tool.setuptools": ('zip-safe = "True"',)}, False, id="true-capitalized"),
            pytest.param({"tool.setuptools": ('zip-safe = "TRUE"',)}, False, id="true-uppercase"),
            pytest.param({"tool.setuptools": ('zip-safe = "1"',)}, False, id="one"),
            pytest.param({"tool.setuptools": ('zip-safe = "0"',)}, False, id="zero"),
            pytest.param({"tool.setuptools": ('zip-safe = "yes"',)}, False, id="yes"),
            pytest.param({"tool.setuptools": ('zip-safe = "no"',)}, False, id="no"),
        ],
        indirect=["sections_py_project_toml"],
    )
    def test_value(configuration_files: ConfigurationFiles, *, expect_is_ok: bool) -> None:
        """Test that only false is accepted, as a boolean or a string in any case."""
        result = ZipSafeFalse(configuration_files, Configurations(configuration_files)).execute()
        assert result.is_ok is expect_is_ok
        assert ("deprecated build_egg command" in result.message) is not expect_is_ok
