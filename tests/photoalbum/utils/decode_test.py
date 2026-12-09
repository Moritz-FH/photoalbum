from dataclasses import replace
from datetime import datetime
from zoneinfo import ZoneInfo

from pytest import mark

from photoalbum.utils.decode import Decode
from photoalbum.utils.models import DateTimeFormatString, DateTimeType
from tests.marker import iso_timestamp, move_files, png, use_dst


@move_files
@use_dst
@png
@mark.parametrize(
    ["datetime_type", "strftime"],
    [
        [
            DateTimeType.date,
            DateTimeFormatString.compact_date,
        ],
        [
            DateTimeType.timestamp,
            DateTimeFormatString.compact_timestamp,
        ],
        [
            DateTimeType.timestamp,
            DateTimeFormatString.compact_hyphenated_timestamp,
        ],
        [
            DateTimeType.date,
            DateTimeFormatString.iso_date,
        ],
        [
            DateTimeType.timestamp,
            DateTimeFormatString.iso_timestamp,
        ],
        [
            DateTimeType.timestamp,
            DateTimeFormatString.iso_derived_timestamp,
        ],
        [
            DateTimeType.timestamp,
            DateTimeFormatString.iso_hyphen_timestamp,
        ],
        [
            DateTimeType.timestamp,
            DateTimeFormatString.iso_hyphen_dot_timestamp,
        ],
        [
            DateTimeType.timestamp,
            DateTimeFormatString.dot_separated_timestamp,
        ],
    ],
    ids=[
        "compact_date",
        "compact_timestamp",
        "compact_hyphenated_timestamp",
        "iso_date",
        "iso_timestamp",
        "iso_derived_timestamp",
        "iso_hyphen_timestamp",
        "iso_hyphen_dot_timestamp",
        "dot_separated_timestamp",
    ],
)
class TestDecode:
    @mark.parametrize(
        ["prefix", "suffix"],
        [
            ["", ""],
            ["IMG_", ""],
            ["", "_00001"],
            ["IMG_", "_00001"],
        ],
        ids=["none", "prefix", "suffix", "both"],
    )
    class TestPreSuf:
        def test_decode_correct(self, decode_mock, photo_mock, config_mock):
            """
            Check if the decode functions are working correctly
            """
            new_datetime = datetime.now()

            # create copy of photo_mock
            changed_photo_mock = replace(photo_mock, datetime=new_datetime)

            assert changed_photo_mock is not photo_mock
            assert changed_photo_mock.datetime != photo_mock.datetime
            assert changed_photo_mock.datetime == new_datetime

            new_photo = Decode(
                photo=changed_photo_mock, timezone=config_mock.timezone
            ).decode_file_name()

            assert photo_mock.datetime.year == new_photo.datetime.year
            assert photo_mock.datetime.month == new_photo.datetime.month
            assert photo_mock.datetime.day == new_photo.datetime.day
            assert photo_mock.datetime.hour == new_photo.datetime.hour
            assert photo_mock.datetime.minute == new_photo.datetime.minute
            assert photo_mock.datetime.second == new_photo.datetime.second

            assert photo_mock.org_file == new_photo.org_file
            assert photo_mock.new_file == new_photo.new_file


@move_files
@use_dst
@iso_timestamp
@png
def test_timezones_fail(photo_mock):
    """
    Check if a incorrect timezone changes to "UTC"
    """
    assert Decode(photo=photo_mock, timezone="NA").timezone == ZoneInfo("UTC")
