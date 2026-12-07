import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Annotated, Literal
from zoneinfo import ZoneInfo

import yaml
from loguru import logger
from rich import print
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from typer import Option, Typer

from photoalbum.utils.config import build_config
from photoalbum.utils.files import Files
from photoalbum.utils.models import (
    Config,
    DateTimeFormatName,
    DateTimeFormatString,
    ResultFormat,
)
from photoalbum.utils.rename import Rename
from photoalbum.utils.xmp import create_xmp_file

cli = Typer(name="Photoalbum")

default_conf = Config()


@cli.command(name="formats")
def formats():
    """
    Show available datetime formats
    """
    dt = datetime(year=2025, month=12, day=24, hour=13, minute=37, second=0)
    print(Panel.fit(f"Example date: [bold]'{dt.isoformat()}'[/]"))

    c = Console()
    t = Table("Format", "strftime", "Example")

    for f in DateTimeFormatName:
        s = getattr(DateTimeFormatString, f)
        e = dt.strftime(s)

        t.add_row(f, s, e)

    c.print(t)


@cli.command(name="run")
def run(
    config_file: Annotated[
        str,
        Option("-i", "--file", help="Path to the configuration file"),
    ] = Path("config.yaml").resolve(),
    config_directory: Annotated[
        str | None,
        Option(
            "-g",
            "--config",
            help="Directory, where the config files will be saved",
            show_default=str(default_conf.config_directory),
        ),
    ] = None,
    copy_files: Annotated[
        bool | None,
        Option(
            "-c/-m",
            "--copy/--move",
            help="Copy files from src_directory (--copy) or move them (--move)",
            show_default=str(default_conf.copy_files),
        ),
    ] = None,
    create_xmp_sidecar: Annotated[
        bool | None,
        Option(
            "-x",
            "--xmp/--no-xmp",
            help="If enabled, it will create a XMP file next to the saved files (useful for immich)",
            show_default=str(default_conf.create_xmp_sidecar),
        ),
    ] = None,
    datetime_format: Annotated[
        DateTimeFormatName | None,
        Option(
            "-f",
            "--format",
            help="The datetime format that will be used (run 'photoalbum formats' for available formats)",
            show_default=str(default_conf.datetime_format),
        ),
    ] = None,
    dry_run: Annotated[
        bool | None,
        Option(
            "--dry/--no-dry",
            help="Print out the results, but do not run the sorting process",
            show_default=str(default_conf.dry_run),
        ),
    ] = None,
    dst_directory: Annotated[
        str | None,
        Option(
            "-d",
            "--dst",
            help="Directory, where the images will saved after processing",
            show_default=str(default_conf.dst_directory),
        ),
    ] = None,
    output_directory: Annotated[
        str | None,
        Option(
            "-o",
            "--out",
            help="Alternate directory, where the images will be saved.",
            show_default=str(default_conf.output_directory),
        ),
    ] = None,
    result_format: Annotated[
        ResultFormat | None,
        Option(
            "-r",
            "--result",
            help="In what language the result report is saved.",
            show_default=str(default_conf.result_format),
        ),
    ] = None,
    src_directory: Annotated[
        str | None,
        Option(
            "-s",
            "--src",
            help="Directory of images, that will be processed",
            show_default=str(default_conf.src_directory),
        ),
    ] = None,
    suffix_numbering_length: Annotated[
        int | None,
        Option(
            "-z",
            "--zeros",
            help="The leading zero length at the end of the formatted image",
            show_default=str(default_conf.suffix_numbering_length),
        ),
    ] = None,
    timezone: Annotated[
        str | None,
        Option(
            "-t",
            "--timezone",
            help="Timezone that will be used to format the timestamp",
            show_default=str(default_conf.timezone),
        ),
    ] = None,
    use_output_directory: Annotated[
        bool | None,
        Option(
            "--use-out/--use-dst",
            help="Where the formatted files will be saved",
            show_default=str(default_conf.use_output_directory),
        ),
    ] = None,
):
    """
    Sort images, by there timestamp.
    """

    def __count_images(
        dict: dict,
        config: Config,
        status: Console.status,
        count_time: Literal["start", "end"],
    ) -> dict:
        """
        Count the images in all directories for statistical output
        """

        status.update(
            f"[bold]Count photos in '{config.src_directory}', '{config.dst_directory}' and '{config.output_directory}'[/]"
        )

        dict["img_count_src_" + count_time] = len(
            Files(config.src_directory).list_files
        )
        result_dict["img_count_dst_" + count_time] = len(
            Files(config.dst_directory).list_files
        )
        result_dict["img_count_output_" + count_time] = len(
            Files(config.output_directory).list_files
        )

        return dict

    # Remove logger
    logger.remove()

    config = build_config(
        config_file=Path(config_file),
        config_directory=config_directory,
        copy_files=copy_files,
        create_xmp_sidecar=create_xmp_sidecar,
        datetime_format=datetime_format,
        dry_run=dry_run,
        dst_directory=dst_directory,
        output_directory=output_directory,
        result_format=result_format,
        src_directory=src_directory,
        suffix_numbering_length=suffix_numbering_length,
        timezone=timezone,
        use_output_directory=use_output_directory,
    )

    # Create the config directory and the log file
    config.config_directory.mkdir(parents=True, exist_ok=True)
    logger.add(config.config_directory / "photoalbum.log", level="DEBUG")

    now = datetime.now(ZoneInfo(config.timezone))
    now_str = now.strftime(DateTimeFormatString.iso_timestamp)

    result_dict = {
        "time": now_str,
        "dry_run": config.dry_run,
        "passed": [],
        "failed": [],
    }

    result_file = Path.joinpath(
        config.config_directory,
        "results_" + now_str + "." + config.result_format,
    )

    console = Console()

    with console.status("[bold]Processing Photos...[/]") as status:
        result_dict = __count_images(
            dict=result_dict, config=config, status=status, count_time="start"
        )

        src_photos = Files(config.src_directory).list_decoded_photos(
            config.timezone
        )

        for src_p in src_photos:
            status.update(f"[bold]Process [yellow]{src_p.org_file.name}[/]")

            # Make sure to not copy/move photos where the datetime could not be
            # decoded and therefore will return a datetime from the current
            # time. If the datetime is between +-1 hour from now, do not process
            # them and add them to the fail list.
            now_min = now - timedelta(hours=1)
            now_max = now + timedelta(hours=1)

            if (
                now_min
                < src_p.datetime.astimezone(tz=ZoneInfo(config.timezone))
                < now_max
            ):
                result_rename = False
            else:
                result_rename = Rename(src_p, config).safe_rename_file

            # If not dry run and the renaming process failed, copy the file
            # into a dedicated failed folder in the output folder
            if not result_rename and not config.dry_run:
                failed_dir = Path.joinpath(
                    config.output_directory, "0000_failed"
                )
                failed_dir.mkdir(parents=True, exist_ok=True)

                failed_file = Path.joinpath(failed_dir, src_p.org_file.name)

                src_p.org_file.copy(failed_file)

            proc = "Copied" if config.copy_files else "Moved"

            sym = (
                "[green]:heavy_check_mark:[/]"
                if result_rename
                else "[red]:cross_mark:[/]"
            )

            console.log(
                f"[bold] [{sym}] {proc}[/]: '{src_p.org_file}' => '{src_p.new_file}'"
            )

            key = "passed" if result_rename else "failed"

            result_dict[key].append(
                {
                    "org_file": str(src_p.org_file.resolve()),
                    "new_file": str(src_p.new_file.resolve()),
                }
            )

            if config.create_xmp_sidecar and result_rename:
                result_xmp = create_xmp_file(src_p, config.dry_run)

                sym = (
                    "[green]:heavy_check_mark:[/]"
                    if result_xmp
                    else "[red]:cross_mark:[/]"
                )

                console.log(
                    f"[bold] [{sym}] Created[/]: '{src_p.new_file}.xmp'"
                )

                key = "passed" if result_xmp else "failed"

                result_dict[key].append(f"{src_p.new_file}.xmp")

        result_dict = __count_images(
            dict=result_dict, config=config, status=status, count_time="end"
        )

        status.update(f"[bold]Create result file [yellow]{result_file.name}[/]")

        with result_file.open("w") as f:
            if config.result_format == ResultFormat.yaml:
                yaml.dump(result_dict, f)

            elif config.result_format == result_format.json:
                json.dump(result_dict, f)

        console.log(f"[bold]Created result file '{result_file.name}'[/]")
