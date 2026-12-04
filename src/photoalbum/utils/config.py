import json
from dataclasses import replace
from pathlib import Path

import yaml
from loguru import logger

from photoalbum.utils.models import (
    Config,
    ConfigFileFormat,
    DateTimeFormatName,
    ResultFormat,
)


def load_config_file(conf_file: Path) -> Config:
    """
    Load the configuration file

    :param Path conf_file: Path object of the configuration file
    """

    try:
        if conf_file.is_file():
            try:
                suffix = conf_file.suffix.replace(".", "")

            except AttributeError:
                suffix = conf_file.suffix

            if suffix in [member for member in ConfigFileFormat]:
                with conf_file.open("r") as f:
                    if suffix == ConfigFileFormat.json:
                        content: dict = json.load(f)

                    elif suffix == ConfigFileFormat.yaml:
                        content: dict = yaml.safe_load(f)

                for key in (
                    "src_directory",
                    "dst_directory",
                    "config_directory",
                    "output_directory",
                ):
                    try:
                        content[key] = Path(content[key]).resolve()

                    except KeyError:
                        pass

                try:
                    content["datetime_format"] = getattr(
                        DateTimeFormatName, content["datetime_format"]
                    )

                except KeyError:
                    pass

                try:
                    content["result_format"] = getattr(
                        ResultFormat, content["result_format"]
                    )
                except KeyError:
                    pass

                try:
                    config = Config(**content)
                    logger.info("Configuration is: {}", config)

                    return config

                except TypeError as e:
                    logger.error(
                        "Unable to create configuration from '{}': {}",
                        conf_file.resolve(),
                        e,
                    )

                    return Config()

            else:
                logger.warning("Config file format not supported: {}", suffix)
                return Config()

        else:
            logger.warning(
                "File {} does not exist or is not a file",
                conf_file.resolve(),
            )
            return Config()

    except AttributeError as e:
        logger.error(
            "Unable to get the configuration from '{}': {}", conf_file, e
        )
        return Config()


def build_config(config_file: Path | None = None, **flag_overrides) -> Config:
    """
    Build the Config object by loading a config file or applying any CLI flag
    overrides.

    :param str config_file: Path to the configuration file
    :param flag_overrides: Optional overrides for any Config field; None values are ignored
    """
    file_config = (
        load_config_file(config_file) if config_file is not None else Config()
    )

    # convert directory flags to Path objects
    for d in (
        "src_directory",
        "dst_directory",
        "output_directory",
        "config_directory",
    ):
        if d in flag_overrides and flag_overrides[d] is not None:
            flag_overrides[d] = Path(flag_overrides[d]).resolve()

    overrides = {k: v for k, v in flag_overrides.items() if v is not None}

    try:
        config = replace(file_config, **overrides)
        logger.debug("Adjusted Config from flags is: {}", config)

        return config

    except TypeError as e:
        logger.error(
            "Unable to apply config changes from flags '{}', return config from file: {}",
            e,
            file_config,
        )
        return file_config
