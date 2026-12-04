import json
from pathlib import Path
from random import randint

import yaml
from pytest import fixture

from photoalbum.utils.decode import Decode
from photoalbum.utils.models import (
    Config,
    ConfigFileFormat,
    DateTimeType,
    ImageType,
    Photo,
)
from tests.utils import datetime_generator, photo_generator


@fixture
def config_kwargs(config_kwargs):
    """
    Default values for the config cli flags
    """
    return config_kwargs


@fixture
def config_file_mock(
    tmp_path, config_kwargs, config_file_format: ConfigFileFormat
):
    """
    Generate a config file with given `kwargs` and file `format`
    """
    file = Path.joinpath(tmp_path, "config." + config_file_format).resolve()

    with file.open("w") as f:
        if config_file_format == ConfigFileFormat.yaml:
            yaml.dump(config_kwargs, f)

        elif config_file_format == ConfigFileFormat.json:
            json.dump(config_kwargs, f)

    return file


@fixture
def config_mock(tmp_path, copy_files, use_output_directory) -> Config:
    """
    Default config
    """
    src = Path.joinpath(tmp_path, "src").resolve()
    dst = Path.joinpath(tmp_path, "dst").resolve()
    config = Path.joinpath(tmp_path, ".config").resolve()
    output = Path.joinpath(tmp_path, "output").resolve()

    for d in src, dst, config, output:
        d.mkdir(parents=True, exist_ok=True)

    return Config(
        src_directory=src,
        dst_directory=dst,
        config_directory=config,
        output_directory=output,
        copy_files=copy_files,
        use_output_directory=use_output_directory,
    )


@fixture
def directory_mock(tmp_path) -> Path:
    """
    Directory that does not exists
    """
    return Path.joinpath(tmp_path, "does", "not", "exist").resolve()


@fixture
def photo_mock(
    config_mock: Config,
    datetime_type: DateTimeType,
    strftime: str,
    prefix: str,
    suffix: str,
    image_type: ImageType,
) -> Photo:
    """
    Create `Photo` mock
    """
    return photo_generator(
        dir=config_mock.dst_directory,
        dt=datetime_generator(datetime_type=datetime_type),
        strftime=strftime,
        prefix=prefix,
        suffix=suffix,
        image_type=image_type,
    )


@fixture
def decode_mock(config_mock: Config, photo_mock: Photo) -> Photo:
    """
    Decode mock object
    """
    return Decode(photo=photo_mock, timezone=config_mock.timezone).decode()


@fixture
def photos_mock(
    config_mock: Config, image_type: ImageType
) -> tuple[list[Photo], list[Photo]]:
    """
    Create multiple fake `Photo` object in the `src` and `dst` directory
    """
    dt_ls = [datetime_generator(), datetime_generator(), datetime_generator()]
    rand_int_range = (2, 15)

    src_ls = []
    dst_ls = []

    for dt in dt_ls:
        for i in range(1, randint(*rand_int_range)):
            src_ls.append(
                photo_generator(
                    dir=config_mock.src_directory,
                    dt=dt,
                    suffix=str(
                        "_" + str(i).zfill(config_mock.suffix_numbering_length)
                    ),
                    image_type=image_type,
                )
            )

        for i in range(1, randint(*rand_int_range)):
            dst_ls.append(
                photo_generator(
                    dir=config_mock.dst_directory,
                    dt=dt,
                    suffix=str(
                        "_" + str(i).zfill(config_mock.suffix_numbering_length)
                    ),
                    image_type=image_type,
                )
            )

    return src_ls, dst_ls


@fixture
def photos_decode_mock(
    photos_mock, config_mock
) -> tuple[list[Photo], list[Photo]]:
    src_photos, dst_photos = photos_mock

    src_decode = []

    for p in src_photos:
        src_decode.append(
            Decode(photo=p, timezone=config_mock.timezone).decode()
        )

    return src_decode, dst_photos
