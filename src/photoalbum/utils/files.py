from datetime import datetime
from pathlib import Path

from loguru import logger

from photoalbum.utils.decode import Decode
from photoalbum.utils.models import (
    ImageType,
    Photo,
)


class Files:
    """
    List files or photos of given `directory`.

    :param Path directory: Directory which will be scanned
    """

    def __init__(self, directory: Path) -> None:
        self.directory = directory

    @property
    def list_files(self) -> list[Path]:
        """
        List all files in the `directory` as `Path` objects.
        """
        if self.directory.exists():
            try:
                return [
                    f
                    for f in self.directory.rglob("**/*")
                    if f.is_file()
                    and f.suffix.lower()
                    in ["." + member for member in ImageType]
                ]

            except OSError as e:
                logger.error(
                    "Unable to get files from '{}': {}",
                    self.directory.resolve(),
                    e,
                )
                return []

        else:
            logger.warning(
                "Given directory is not a directory: {}",
                self.directory.resolve(),
            )
            return []

    def list_decoded_photos(self, timezone: str) -> list[Photo]:
        """
        List all files in the `directory` as `Photo` objects. The `datetime`
        parameter of the `Photos` object is already decoded.

        :param str timezone: Timezone which will be used to create the
        `datetime` object
        """
        photos = []

        files = self.list_files

        for f in files:
            photo = Photo(
                org_file=f.resolve(),
                new_file=f.resolve(),
                datetime=datetime.now(),
            )

            new_photo = Decode(photo, timezone).decode_file_name()

            photos.append(new_photo)

        logger.debug(
            "Photos in '{}': {}", self.directory.resolve(), len(photos)
        )

        return photos
