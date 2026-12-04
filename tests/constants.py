from pathlib import Path

from photoalbum.utils.models import Config, DateTimeFormatName, ResultFormat

ASSETS_DIR = Path.joinpath(Path(__file__).parent, "assets")
DATA_DIR = Path.joinpath(ASSETS_DIR, "data")
CONFIG_DIR = Path.joinpath(DATA_DIR, "config")

CONFIG_KWARGS_DEFAULT = {
    "config_directory": "./.config",
    "copy_files": True,
    "create_xmp_sidecar": True,
    "dst_directory": "./dst",
    "output_directory": "./output",
    "result_format": "yaml",
    "src_directory": "./src",
    "suffix_numbering_length": 5,
    "timezone": "Europe/Vienna",
    "use_output_directory": True,
    "datetime_format": "iso_timestamp",
    "dry_run": False,
}

CONFIG_KWARGS_NOT_DEFAULT = {
    "config_directory": "/tmp/.config",
    "copy_files": False,
    "create_xmp_sidecar": False,
    "dst_directory": "/tmp/dst",
    "output_directory": "/tmp/output",
    "result_format": "json",
    "src_directory": "/tmp/src",
    "suffix_numbering_length": 3,
    "timezone": "UTC",
    "use_output_directory": False,
    "datetime_format": "iso_date",
    "dry_run": True,
}

__CONFIG_KWARGS_NOT_DEFAULT_COPY = CONFIG_KWARGS_NOT_DEFAULT.copy()
for k in (
    "config_directory",
    "dst_directory",
    "output_directory",
    "result_format",
    "src_directory",
    "datetime_format",
):
    del __CONFIG_KWARGS_NOT_DEFAULT_COPY[k]

CONFIG_NOT_DEFAULT = Config(
    **__CONFIG_KWARGS_NOT_DEFAULT_COPY,
    config_directory=Path("/tmp/.config"),
    dst_directory=Path("/tmp/dst"),
    output_directory=Path("/tmp/output"),
    result_format=ResultFormat.json,
    src_directory=Path("/tmp/src"),
    datetime_format=DateTimeFormatName.iso_date,
)
