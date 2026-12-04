from pathlib import Path
from xml.sax.saxutils import escape

from loguru import logger

from photoalbum.utils.models import Photo


def create_xmp_file(photo: Photo, dry_run: False) -> bool:
    """
    Create an Immich-compatible XMP sidecar file next to `image_path`
    using `dt` as the capture timestamp.

    Returns the Path to the created .xmp file.
    """
    try:
        xmp_path = Path(f"{photo.new_file.resolve()}.xmp")

        iso_timestamp = escape(photo.datetime.isoformat())

        xmp_content = f"""<?xml version="1.0" encoding="UTF-8"?>
            <x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Python XMP Generator">
            <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
                <rdf:Description rdf:about=""
                    xmlns:exif="http://ns.adobe.com/exif/1.0/"
                    xmlns:xmp="http://ns.adobe.com/xap/1.0/"
                    xmlns:photoshop="http://ns.adobe.com/photoshop/1.0/"
                    exif:DateTimeOriginal="{iso_timestamp}"
                    xmp:CreateDate="{iso_timestamp}"
                    photoshop:DateCreated="{iso_timestamp}"/>
            </rdf:RDF>
            </x:xmpmeta>
        """
        if not dry_run:
            xmp_path.touch()

            with xmp_path.open("w") as f:
                f.write(xmp_content)

            logger.debug(
                "Created xmp '{}' for '{}'",
                xmp_path.resolve(),
                photo.new_file.resolve(),
            )

            return True

        else:
            logger.warning(
                "Dry run enabled! Did not created '{}'", xmp_path.resolve()
            )
            return True

    except OSError as e:
        logger.error(
            "Unable to create xmp file for '{}': {}", photo.new_file, e
        )

        return False
