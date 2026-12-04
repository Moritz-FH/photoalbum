from dataclasses import asdict
from datetime import MAXYEAR, MINYEAR, datetime
from pathlib import Path
from random import randint
from zoneinfo import ZoneInfo

from photoalbum.utils.models import (
    Config,
    DateTimeFormatString,
    DateTimeType,
    ImageType,
    Photo,
)


def check_dataclass(is_class, should_class):
    """
    Check if both dataclasses are the same.
    """
    is_dict = asdict(is_class)
    should_dict = asdict(should_class)

    for is_k in is_dict:
        assert is_dict[is_k] == should_dict[is_k]


def datetime_generator(
    datetime_type: DateTimeType = DateTimeType.timestamp.value,
    timezone: str = Config().timezone,
) -> datetime:
    """
    Create a datetime object with a radnom date
    """
    try:
        dt = datetime(
            year=randint(MINYEAR, MAXYEAR),
            month=randint(1, 12),
            day=randint(1, 28),
            hour=randint(0, 23),
            minute=randint(0, 59),
            second=randint(0, 59),
            tzinfo=ZoneInfo(timezone),
        )
    except ValueError:
        dt = datetime.now()

    if datetime_type == DateTimeType.date.value:
        dt = dt.replace(hour=0, minute=0, second=0)
        return dt
    elif datetime_type == DateTimeType.timestamp.value:
        return dt
    else:
        return dt


def photo_generator(
    dir: Path,
    dt: datetime,
    strftime: str = DateTimeFormatString.iso_timestamp.value,
    prefix: str = "",
    suffix: str = "",
    image_type: ImageType = ImageType.png,
) -> Photo:
    """
    Generate an image file and return the `Photo` object of it
    """
    d = Path.joinpath(
        dir, str(dt.year).zfill(4), str(dt.month).zfill(2), str(dt.day).zfill(2)
    )
    f = Path.joinpath(
        d, str(prefix + dt.strftime(strftime) + suffix + "." + image_type)
    )

    try:
        d.mkdir(parents=True, exist_ok=True)
        f.touch()
        with f.open(mode="w") as file:
            file.writelines([str(f.resolve())])

    except OSError:
        pass

    return Photo(org_file=f.resolve(), new_file=f.resolve(), datetime=dt)
