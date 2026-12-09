from dataclasses import dataclass
from datetime import datetime
from enum import StrEnum
from pathlib import Path


class BaseStrEnum(StrEnum):
    def __str__(self):
        return self.value

    def __repr__(self):
        return repr(self.value)


class ImageType(BaseStrEnum):
    png = "png"
    jpeg = "jpeg"
    jpg = "jpg"
    mp4 = "mp4"


class ConfigFileFormat(BaseStrEnum):
    yaml = "yaml"
    json = "json"


class ResultFormat(BaseStrEnum):
    yaml = "yaml"
    json = "json"


class DateTimeType(BaseStrEnum):
    date = "date"
    timestamp = "timestamp"


class DateTimeFormatName(BaseStrEnum):
    compact_date = "compact_date"
    compact_timestamp = "compact_timestamp"
    compact_hyphenated_timestamp = "compact_hyphenated_timestamp"
    iso_date = "iso_date"
    iso_timestamp = "iso_timestamp"
    iso_derived_timestamp = "iso_derived_timestamp"
    iso_hyphen_timestamp = "iso_hyphen_timestamp"
    iso_hyphen_dot_timestamp = "iso_hyphen_dot_timestamp"
    dot_separated_timestamp = "dot_separated_timestamp"


class DateTimeFormatString(BaseStrEnum):
    compact_date = "%Y%m%d"
    compact_timestamp = "%Y%m%d%H%M%S"
    compact_hyphenated_timestamp = "%Y%m%d_%H%M%S"
    iso_date = "%Y-%m-%d"
    iso_timestamp = "%Y-%m-%d_%H-%M-%S"
    iso_derived_timestamp = "%Y-%m-%d_%H%M%S"
    iso_hyphen_timestamp = "%Y-%m-%d-%H-%M-%S"
    iso_hyphen_dot_timestamp = "%Y-%m-%d %H.%M.%S"
    dot_separated_timestamp = "%Y.%m.%d - %H.%M.%S"


class DateTimeFormatPattern(BaseStrEnum):
    compact_date = r"\d{8}"
    compact_timestamp = r"\d{14}"
    compact_hyphenated_timestamp = r"\d{8}_\d{6}"
    iso_date = r"\d{4}-\d{2}-\d{2}"
    iso_timestamp = r"\d{4}-\d{2}-\d{2}_\d{2}-\d{2}-\d{2}"
    iso_derived_timestamp = r"\d{4}-\d{2}-\d{2}_\d{6}"
    iso_hyphen_timestamp = r"\d{4}-\d{1,2}-\d{1,2}-\d{1,2}-\d{1,2}-\d{1,2}"
    iso_hyphen_dot_timestamp = r"\d{4}-\d{2}-\d{2} \d{2}.\d{2}.\d{2}"
    dot_separated_timestamp = r"\d{4}\.\d{2}\.\d{2} - \d{2}\.\d{2}\.\d{2}"


@dataclass
class Photo:
    datetime: datetime
    org_file: Path
    new_file: Path


src = Path("src").resolve()
dst = Path("dst").resolve()
output = Path("output").resolve()
config = Path(".config").resolve()


@dataclass
class Config:
    config_directory: Path = config
    copy_files: bool = True
    create_xmp_sidecar: bool = True
    datetime_format: DateTimeFormatName = DateTimeFormatName.iso_timestamp
    dry_run: bool = False
    dst_directory: Path = dst
    output_directory: Path = output
    result_format: ResultFormat = ResultFormat.yaml
    src_directory: Path = src
    suffix_numbering_length: int = 5
    timezone: str = "Europe/Vienna"
    use_output_directory: bool = True
