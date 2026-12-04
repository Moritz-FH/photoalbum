from pathlib import Path

from photoalbum.utils.xmp import create_xmp_file
from tests.marker import move_files, png, use_dst


@move_files
@use_dst
@png
def test_create_xmp_file_pass(photos_mock, config_mock):
    _, dst_photos = photos_mock

    for p in dst_photos:
        xmp_file = Path(f"{p.org_file.resolve()}.xmp")
        result = create_xmp_file(p, config_mock.dry_run)

        assert result
        assert xmp_file.is_file()

        exif = f'exif:DateTimeOriginal="{p.datetime.isoformat()}"'
        xmp = f'xmp:CreateDate="{p.datetime.isoformat()}"'
        photoshop = f'photoshop:DateCreated="{p.datetime.isoformat()}"'

        with xmp_file.open("r") as f:
            c = f.read()
            for r in [exif, xmp, photoshop]:
                assert r in c
