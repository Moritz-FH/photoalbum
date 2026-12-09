import re
from datetime import datetime
from zoneinfo import ZoneInfo, available_timezones

from loguru import logger

from photoalbum.utils.models import (
    DateTimeFormatName,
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

    def decode_file_name(self) -> Photo:
        """
        Decode the filename
        """
        format_name = None

        try:
            if re.search(
                DateTimeFormatPattern.compact_hyphenated_timestamp,
                self.file_name,
            ):
                format_name = DateTimeFormatName.compact_hyphenated_timestamp

            elif re.search(
                DateTimeFormatPattern.compact_timestamp, self.file_name
            ):
                format_name = DateTimeFormatName.compact_timestamp

            elif re.search(DateTimeFormatPattern.compact_date, self.file_name):
                format_name = DateTimeFormatName.compact_date

            elif re.search(
                DateTimeFormatPattern.iso_hyphen_dot_timestamp, self.file_name
            ):
                format_name = DateTimeFormatName.iso_hyphen_dot_timestamp

            elif re.search(
                DateTimeFormatPattern.iso_hyphen_timestamp, self.file_name
            ):
                format_name = DateTimeFormatName.iso_hyphen_timestamp

            elif re.search(DateTimeFormatPattern.iso_timestamp, self.file_name):
                format_name = DateTimeFormatName.iso_timestamp

            elif re.search(
                DateTimeFormatPattern.iso_derived_timestamp, self.file_name
            ):
                format_name = DateTimeFormatName.iso_derived_timestamp

            elif re.search(DateTimeFormatPattern.iso_date, self.file_name):
                format_name = DateTimeFormatName.iso_date

            elif re.search(
                DateTimeFormatPattern.dot_separated_timestamp, self.file_name
            ):
                format_name = DateTimeFormatName.dot_separated_timestamp

            else:
                logger.error(
                    "Unable to find supported datetime format from '{}'",
                    self.photo.org_file.resolve(),
                )

        except ValueError:
            logger.error(
                "Unable to decode the file '{}'", self.photo.org_file.resolve()
            )

        if format_name is not None and format_name in [
            member for member in DateTimeFormatName
        ]:
            logger.debug(
                "Found {}: {}", format_name.replace("_", " "), self.file_name
            )

            dt_pattern = re.findall(
                getattr(DateTimeFormatPattern, format_name), self.file_name
            )[0]

            self.photo.datetime = (
                datetime.strptime(
                    dt_pattern, getattr(DateTimeFormatString, format_name)
                )
                .replace(microsecond=0)
                .replace(tzinfo=self.timezone)
            )

        logger.info(
            "Decoded photo '{}'",
            self.photo,
        )

        return self.photo
