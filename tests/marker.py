from pytest import mark

from photoalbum.utils.models import (
    DateTimeFormatString,
    DateTimeType,
    ImageType,
)

not_implemented = mark.skip(reason="Test not implemented")

no_pre_or_suf = mark.parametrize(
    ["prefix", "suffix"], [["", ""]], ids=["no_pre_or_suf"]
)

iso_timestamp = mark.parametrize(
    ["datetime_type", "strftime", "prefix", "suffix"],
    [
        [
            DateTimeType.timestamp.value,
            DateTimeFormatString.iso_timestamp.value,
            "",
            "",
        ]
    ],
    ids=["iso_timestamp"],
)

config_default = mark.parametrize(
    ["copy_files", "use_output_directory"],
    [[True, True]],
    ids=["config_default"],
)

png = mark.parametrize("image_type", [ImageType.png], ids=["png"])
jpeg = mark.parametrize("image_type", [ImageType.jpeg], ids=["jpeg"])
jpg = mark.parametrize("image_type", [ImageType.jpg], ids=["jpg"])
mp4 = mark.parametrize("image_type", [ImageType.mp4], ids=["mp4"])

copy_files = mark.parametrize("copy_files", [True], ids=["copy_files"])

move_files = mark.parametrize("copy_files", [False], ids=["move_files"])

use_output = mark.parametrize(
    "use_output_directory", [True], ids=["use_output"]
)

use_dst = mark.parametrize("use_output_directory", [False], ids=["use_dst"])
