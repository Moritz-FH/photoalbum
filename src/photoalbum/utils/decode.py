import re
from datetime import datetime
from zoneinfo import ZoneInfo, available_timezones

from loguru import logger

from photoalbum.utils.models import (
    DateTimeFormatPattern,
    DateTimeFormatString,
    Photo,
)


class Decode:
    """
    Decode the filename of the given image and create a new `Photo` object with
    the updated `datetime` parameter.

    :param Photo photo: Photo that will be decoded
    :param str timezone: Timezone that will be used to create the datetime object
    """

    def __init__(self, photo: Photo, timezone: str = "UTC") -> None:
        self.photo = photo
        self.file_name = photo.org_file.stem

        if timezone in available_timezones():
            self.timezone = ZoneInfo(timezone)
        else:
            self.timezone = ZoneInfo("UTC")
            logger.error("Timezone '{}' is not valid change to 'UTC'", timezone)

    def __compact_date(self) -> None:
        """
        YYYYMMDD
        """
        logger.debug("Found Compact Date: {}", self.file_name)

        dt_pattern = re.findall(
            DateTimeFormatPattern.compact_date, self.file_name
        )[0]

        self.photo.datetime = datetime(
            year=int(dt_pattern[0:4]),
            month=int(dt_pattern[4:6]),
            day=int(dt_pattern[6:8]),
            tzinfo=self.timezone,
        )

    def __compact_timestamp(self) -> None:
        """
        YYYYMMDDHHMMSS
        """
        logger.debug("Found Compact Timestamp: {}", self.file_name)

        dt_pattern = re.findall(
            DateTimeFormatPattern.compact_timestamp, self.file_name
        )[0]

        self.photo.datetime = datetime(
            year=int(dt_pattern[0:4]),
            month=int(dt_pattern[4:6]),
            day=int(dt_pattern[6:8]),
            hour=int(dt_pattern[8:10]),
            minute=int(dt_pattern[10:12]),
            second=int(dt_pattern[12:14]),
            tzinfo=self.timezone,
        )

    def __compact_hyphenated_timestamp(self) -> None:
        """
        YYYYMMDD_HHMMSS
        """
        logger.debug("Found Compact Hyphenated Timestamp:  {}", self.file_name)

        dt_pattern = re.findall(
            DateTimeFormatPattern.compact_hyphenated_timestamp,
            self.file_name,
        )[0]

        date, time = dt_pattern.split("_")

        self.photo.datetime = datetime(
            year=int(date[0:4]),
            month=int(date[4:6]),
            day=int(date[6:8]),
            hour=int(time[0:2]),
            minute=int(time[2:4]),
            second=int(time[4:6]),
            tzinfo=self.timezone,
        )

    def __iso_date(self) -> None:
        """
        YYYY-MM-DD
        """
        logger.debug("Found ISO Date: {}", self.file_name)

        dt_pattern = re.findall(DateTimeFormatPattern.iso_date, self.file_name)[
            0
        ]

        year, month, day = dt_pattern.split("-")

        self.photo.datetime = datetime(
            year=int(year), month=int(month), day=int(day), tzinfo=self.timezone
        )

    def __iso_timestamp(self) -> None:
        """
        YYYY-MM-DD_HH-MM-SS
        """
        logger.debug("Found ISO Timestamp:  {}", self.file_name)

        dt_pattern = re.findall(
            DateTimeFormatPattern.iso_timestamp, self.file_name
        )[0]

        date, time = dt_pattern.split("_")
        year, month, day = date.split("-")
        hour, minute, second = time.split("-")

        self.photo.datetime = datetime(
            year=int(year),
            month=int(month),
            day=int(day),
            hour=int(hour),
            minute=int(minute),
            second=int(second),
            tzinfo=self.timezone,
        )

    def __iso_derived_timestamp(self) -> None:
        """
        YYYY-MM-DD_HHMMSS
        """
        logger.debug("Found ISO Derived Timestamp: {}", self.file_name)

        dt_pattern = re.findall(
            DateTimeFormatPattern.iso_derived_timestamp, self.file_name
        )[0]

        date, time = dt_pattern.split("_")
        year, month, day = date.split("-")

        self.photo.datetime = datetime(
            year=int(year),
            month=int(month),
            day=int(day),
            hour=int(time[0:2]),
            minute=int(time[2:4]),
            second=int(time[4:6]),
            tzinfo=self.timezone,
        )

    def __iso_hyphen_timestamp(self) -> None:
        """
        YYYY-m-d-H-M-S
        """
        logger.debug("Found ISO hyphen Timestamp: {}", self.file_name)

        dt_pattern = re.findall(
            DateTimeFormatPattern.iso_hyphen_timestamp, self.file_name
        )[0]

        self.photo.datetime = datetime.strptime(
            dt_pattern, DateTimeFormatString.iso_hyphen_timestamp
        ).replace(tzinfo=self.timezone)

    def __dot_separated_timestamp(self) -> None:
        """
        YYYY.m.d - H.M.S
        """
        logger.debug("Found Dot Separated Timestamp: {}", self.file_name)

        dt_pattern = re.findall(
            DateTimeFormatPattern.dot_separated_timestamp, self.file_name
        )[0]
        logger.critical(dt_pattern)
        self.photo.datetime = (
            datetime.strptime(
                dt_pattern, DateTimeFormatString.dot_separated_timestamp
            )
            .replace(microsecond=0)
            .replace(tzinfo=self.timezone)
        )

    def decode(self) -> Photo:
        """
        Decode the filename
        """
        try:
            if re.search(DateTimeFormatPattern.compact_date, self.file_name):
                if re.search(
                    DateTimeFormatPattern.compact_timestamp,
                    self.file_name,
                ):
                    self.__compact_timestamp()

                elif re.search(
                    DateTimeFormatPattern.compact_hyphenated_timestamp,
                    self.file_name,
                ):
                    self.__compact_hyphenated_timestamp()

                else:
                    self.__compact_date()

            elif re.search(
                DateTimeFormatPattern.iso_hyphen_timestamp,
                self.file_name,
            ):
                self.__iso_hyphen_timestamp()

            elif re.search(DateTimeFormatPattern.iso_date, self.file_name):
                if re.search(
                    DateTimeFormatPattern.iso_timestamp, self.file_name
                ):
                    self.__iso_timestamp()

                elif re.search(
                    DateTimeFormatPattern.iso_derived_timestamp,
                    self.file_name,
                ):
                    self.__iso_derived_timestamp()

                else:
                    self.__iso_date()

            elif re.search(
                DateTimeFormatPattern.dot_separated_timestamp, self.file_name
            ):
                self.__dot_separated_timestamp()

            else:
                logger.error(
                    "Unable to find supported datetime format from '{}'",
                    self.photo.org_file.resolve(),
                )

        except ValueError:
            logger.error(
                "Unable to decode the file '{}'", self.photo.org_file.resolve()
            )

        logger.info(
            "Decoded photo '{}'",
            self.photo,
        )

        return self.photo
