from pytest import mark

from photoalbum.utils.config import build_config, load_config_file
from photoalbum.utils.models import (
    Config,
    ConfigFileFormat,
)
from tests.constants import (
    CONFIG_KWARGS_DEFAULT,
    CONFIG_KWARGS_NOT_DEFAULT,
    CONFIG_NOT_DEFAULT,
)
from tests.utils import check_dataclass


@mark.parametrize(
    ["config_kwargs", "config_file_format", "config_class"],
    [
        [CONFIG_KWARGS_DEFAULT, ConfigFileFormat.yaml, Config()],
        [
            CONFIG_KWARGS_NOT_DEFAULT,
            ConfigFileFormat.yaml,
            CONFIG_NOT_DEFAULT,
        ],
        [{"key": "value"}, ConfigFileFormat.yaml, Config()],
        [CONFIG_KWARGS_DEFAULT, ConfigFileFormat.json, Config()],
        [
            CONFIG_KWARGS_NOT_DEFAULT,
            ConfigFileFormat.json,
            CONFIG_NOT_DEFAULT,
        ],
        [{"key": "value"}, ConfigFileFormat.json, Config()],
    ],
    ids=[
        "yaml_correct_default",
        "yaml_correct_not_default",
        "yaml_incorrect",
        "json_correct_default",
        "json_correct_not_default",
        "json_incorrect",
    ],
)
class TestConfigConfigFileVariations:
    def test_load_config_file(self, config_file_mock, config_class):
        """
        Load default, not default and wrong config files from all supported
        file formats
        """
        check_dataclass(load_config_file(config_file_mock), config_class)

    def test_build_config_default_flags(
        self, config_file_mock, config_kwargs, config_class
    ):
        """
        Check that default `flag_overwrites` are saved to the Config class
        """
        check_dataclass(
            build_config(config_file=config_file_mock, **CONFIG_KWARGS_DEFAULT),
            Config(),
        )

    def test_build_config_not_default_flags(
        self, config_file_mock, config_kwargs, config_class
    ):
        """
        Check that not default `flag_overwrites` are saved to the Config class
        """
        check_dataclass(
            build_config(
                config_file=config_file_mock,
                **CONFIG_KWARGS_NOT_DEFAULT,
            ),
            CONFIG_NOT_DEFAULT,
        )


@mark.parametrize("config_file", ["/not/a/file"], ids=["file_not_exists"])
class TestConfigFileNotExists:
    def test_load_config_file(self, config_file):
        check_dataclass(load_config_file(config_file), Config())

    def test_build_config(self, config_file):
        check_dataclass(build_config(config_file), Config())
