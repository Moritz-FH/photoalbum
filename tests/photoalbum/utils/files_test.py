from dataclasses import replace
from pathlib import Path

from pytest import mark

from photoalbum.utils.files import Files
from tests.marker import config_default
from tests.utils import check_dataclass


@config_default
class TestFiles:
    class TestDecoded:
        @mark.parametrize(
            "image_type",
            ["png", "jpeg", "jpg", "mp4"],
            ids=["png", "jpeg", "jpg", "mp4"],
        )
        def test_list_decoded_photos_pass(self, photos_mock, config_mock):
            src_list, _ = photos_mock

            ls = Files(config_mock.src_directory).list_decoded_photos(
                config_mock.timezone
            )

            assert len(src_list) == len(ls)

            for p in ls:
                assert p in src_list

                for src in src_list:
                    if src.org_file == p.org_file:
                        check_dataclass(src, p)

        def test_list_decoded_photos_fail(self, config_mock):
            f = Path(f"{config_mock.src_directory}/file.png")
            new_config = replace(config_mock, src_directory=f)

            assert (
                Files(new_config.src_directory).list_decoded_photos(
                    config_mock.timezone
                )
                == []
            )

        def test_list_decoded_photos_directory_mock(
            self, directory_mock, config_mock
        ):
            new_config = replace(config_mock, src_directory=directory_mock)

            assert (
                Files(new_config.src_directory).list_decoded_photos(
                    config_mock.timezone
                )
                == []
            )
