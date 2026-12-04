from dataclasses import replace

from photoalbum.utils.files import Files
from photoalbum.utils.models import Config, DateTimeFormatString, Photo
from photoalbum.utils.rename import Rename
from tests.marker import copy_files, move_files, png, use_dst, use_output


@move_files
class TestRenameMove:
    def __check_datetime_in_file_name(self, photo: Photo, config: Config):
        dt_format_str = getattr(DateTimeFormatString, config.datetime_format)
        dt_str = photo.datetime.strftime(dt_format_str)

        assert dt_str in str(photo.new_file.resolve())

    def __check_org_file_in_content(self, photo: Photo, config: Config):
        with photo.new_file.open() as f:
            content = f.read()

        assert str(photo.org_file.resolve()) in content

    @use_dst
    @png
    def test_safe_rename_file_move_dst_pass(
        self, photos_decode_mock, config_mock
    ):
        src_photos, dst_photos = photos_decode_mock

        for src_p in src_photos:
            src_r = Rename(src_p, config_mock)

            assert src_r.safe_rename_file

            assert src_p.new_file.exists()

            self.__check_org_file_in_content(src_p, config_mock)

            self.__check_datetime_in_file_name(src_p, config_mock)

        new_dst_photos = Files(config_mock.dst_directory).list_files
        assert len(src_photos + dst_photos) == len(new_dst_photos)

    @use_output
    @png
    def test_safe_rename_file_move_output_pass(
        self, photos_decode_mock, config_mock
    ):
        src_photos, dst_photos = photos_decode_mock

        for src_p in src_photos:
            src_r = Rename(photo=src_p, config=config_mock)

            assert src_r.safe_rename_file

            assert src_p.new_file.exists()

            self.__check_org_file_in_content(src_p, config_mock)

            self.__check_datetime_in_file_name(src_p, config_mock)

        output_photos = Files(config_mock.output_directory).list_files
        assert len(src_photos) == len(output_photos)

        new_dst_photos = Files(config_mock.dst_directory).list_files
        assert len(dst_photos) == len(new_dst_photos)


@copy_files
class TestRenameCopy:
    def __check_datetime_in_file_name(self, photo: Photo, config: Config):
        dt_format_str = getattr(DateTimeFormatString, config.datetime_format)
        dt_str = photo.datetime.strftime(dt_format_str)

        assert dt_str in str(photo.new_file.resolve())

    def __check_org_file_in_content(self, photo: Photo, config: Config):
        with photo.new_file.open() as f:
            content = f.read()

        assert str(photo.org_file.resolve()) in content

    @use_dst
    @png
    def test_safe_rename_file_copy_dst_pass(
        self, photos_decode_mock, config_mock
    ):
        src_photos, dst_photos = photos_decode_mock

        for src_p in src_photos:
            src_r = Rename(src_p, config_mock)

            assert src_r.safe_rename_file

            assert src_p.new_file.exists()

            self.__check_org_file_in_content(src_p, config_mock)

            self.__check_datetime_in_file_name(src_p, config_mock)

        new_dst_photos = Files(config_mock.dst_directory).list_files
        assert len(src_photos + dst_photos) == len(new_dst_photos)

        new_src_photos = Files(config_mock.src_directory).list_files
        assert len(src_photos) == len(new_src_photos)

    @use_output
    @png
    def test_safe_rename_file_copy_output_pass(
        self, photos_decode_mock, config_mock
    ):
        src_photos, dst_photos = photos_decode_mock

        for src_p in src_photos:
            src_r = Rename(photo=src_p, config=config_mock)

            assert src_r.safe_rename_file

            assert src_p.new_file.exists()

            self.__check_org_file_in_content(src_p, config_mock)

            self.__check_datetime_in_file_name(src_p, config_mock)

        output_photos = Files(config_mock.output_directory).list_files
        assert len(src_photos) == len(output_photos)

        new_src_photos = Files(config_mock.src_directory).list_files
        assert len(src_photos) == len(new_src_photos)

        new_dst_photos = Files(config_mock.dst_directory).list_files
        assert len(dst_photos) == len(new_dst_photos)


@use_dst
@copy_files
@png
def test_safe_rename_file_dry_run(photos_decode_mock, config_mock):
    config = replace(config_mock, dry_run=True)
    src_photos, dst_photos = photos_decode_mock

    for src_p in src_photos:
        src_r = Rename(photo=src_p, config=config)

        assert src_r.safe_rename_file

        assert not src_p.new_file.exists()

    assert len(Files(config_mock.output_directory).list_files) == 0

    new_src_photos = Files(config_mock.src_directory).list_files
    assert len(src_photos) == len(new_src_photos)

    new_dst_photos = Files(config_mock.dst_directory).list_files
    assert len(dst_photos) == len(new_dst_photos)
