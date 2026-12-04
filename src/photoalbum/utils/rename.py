from pathlib import Path

from loguru import logger

from photoalbum.utils.files import Files
from photoalbum.utils.models import (
    Config,
    DateTimeFormatString,
    Photo,
)


class Rename:
    """
    Rename the given photo to the set parameter `new_file`

    :param Photo photo: Photo that will be renamed
    :param Config config: Configuration for the rename process
    """

    def __init__(self, photo: Photo, config: Config) -> None:
        self.photo = photo
        self.config = config

    @property
    def __formated_filename(self) -> str:
        """
        Formatted file name in given datetime string format
        """
        return self.photo.datetime.strftime(
            getattr(DateTimeFormatString, self.config.datetime_format)
        )

    @property
    def __datetime_dirs_list(self) -> list[str]:
        """
        List with the year, month and day as string.
        """
        return [
            str(self.photo.datetime.year).zfill(4),
            str(self.photo.datetime.month).zfill(2),
            str(self.photo.datetime.day).zfill(2),
        ]

    @property
    def __count_same_datetime_files(self) -> int:
        """
        Count all files in the `dst` (and `output` if enabled) directory and
        return the number of files
        """
        dirs = []

        dirs.append(
            Path.joinpath(self.config.dst_directory, *self.__datetime_dirs_list)
        )

        if self.config.use_output_directory:
            dirs.append(
                Path.joinpath(
                    self.config.output_directory, *self.__datetime_dirs_list
                )
            )

        count = 0

        for d in dirs:
            files = Files(d).list_files
            for f in files:
                if self.__formated_filename in str(f.resolve()):
                    count += 1

        logger.debug("Files with same datetime: {}", count)

        return count

    def __update_new_file_param(self) -> None:
        """
        Update the `new_file` parameter in the Photo object with the formatted
        filename and the datetime directories
        """
        path_join = []

        if self.config.use_output_directory:
            path_join.append(self.config.output_directory)

        else:
            path_join.append(self.config.dst_directory)

        for i in self.__datetime_dirs_list:
            path_join.append(i)  # noqa: PERF402

        self.photo.new_file = Path.joinpath(
            *path_join,
            self.__formated_filename
            + "_"
            + str(self.__count_same_datetime_files + 1).zfill(
                self.config.suffix_numbering_length
            )
            + self.photo.org_file.suffix,
        )

        logger.info("Updated the new_file parameter: {}", self.photo)

    @property
    def safe_rename_file(self) -> bool:
        """
        Safely rename the photo.
        """
        self.__update_new_file_param()

        if self.photo.new_file.exists():
            logger.error(
                "Image '{}' already exists, do not rename the file '{}'",
                self.photo.new_file.resolve(),
                self.photo.org_file.resolve(),
            )
            return False

        else:
            if not self.config.dry_run:
                try:
                    self.photo.new_file.parent.mkdir(
                        parents=True, exist_ok=True
                    )

                    if self.config.copy_files:
                        self.photo.org_file.copy(self.photo.new_file)
                    else:
                        self.photo.org_file.rename(self.photo.new_file)

                except OSError as e:
                    logger.error(
                        "Unable to rename file '{}' to '{}': {}",
                        self.photo.org_file,
                        self.photo.new_file,
                        e,
                    )

                if self.photo.new_file.exists():
                    logger.info(
                        "Successfully renamed '{}' to '{}'",
                        self.photo.org_file.resolve(),
                        self.photo.new_file.resolve(),
                    )
                    return True

                else:
                    logger.error(
                        "Unable to rename file '{}' to '{}'",
                        self.photo.org_file,
                        self.photo.new_file,
                    )
                    return False
            else:
                logger.warning(
                    "Dry run activated! Did not renamted '{}' to '{}'",
                    self.photo.org_file,
                    self.photo.new_file,
                )
                return True
