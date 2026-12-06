set script-interpreter := ['uv', 'run', '--script']

alias c := cli
alias d := docker-build
alias f := formats
alias l := lint
alias t := test
alias u := uv-build

_default:
    @just --list

# Run the client with uv
[group("production")]
cli *ARGS:
    @uv run photoalbum {{ ARGS }}

# Show supported datetime formats
[group("production")]
formats:
    @uv run photoalbum formats

# Push tag to GitHub
[group("production")]
tag TAG:
    @git tag {{ TAG }}
    @git push origin {{ TAG }}

# Lint the files
[group("development")]
lint:
    @uv run pre-commit run --all-files

# Run the unit tests
[group("development")]
test *ARGS:
    @uv run pytest {{ ARGS }}

# Build the tool with uv
[group("development")]
uv-build:
    @uv build

# Build the docker image
[group("development")]
docker-build TAG="latest":
    @docker build . --no-cache --tag photoalbum:{{ TAG }}

# Run the github action locally (using act)
[group("development")]
action *args:
    @act --platform ubuntu-latest=node:20 --artifact-server-path /tmp/act-artifacts {{ args }}

# Create mock image files for manual testing
[group("development")]
[linux]
mock:
    @just _photo_tree
    @tree /tmp/photoalbum

# Create the mock photo tree
[group("development")]
[linux]
[script]
_photo_tree:
    # /// script
    # requires-python = ">=3.12"
    # ///
    from random import randint
    from datetime import MAXYEAR, MINYEAR, datetime
    from zoneinfo import ZoneInfo
    from pathlib import Path
    from shutil import rmtree

    def dt_gen() -> datetime:
        return datetime(
            year=randint(MINYEAR, datetime.now().year - 1),
            month=randint(1, 12),
            day=randint(1, 28),
            hour=randint(0, 23),
            minute=randint(0, 59),
            second=randint(0, 59),
            tzinfo=ZoneInfo("UTC"),
        )

    mkdir = {"parents": True, "exist_ok": True}

    root_dir = Path("/tmp/photoalbum")

    # Remove old files
    if root_dir.exists():
        rmtree(root_dir, ignore_errors=True)

    root_dir.mkdir(**mkdir)

    for d in "src", "dst", "output", ".config":
        Path.joinpath(root_dir, d).mkdir(**mkdir)

    for i in range(1, 4):
        dt = dt_gen()

        src = Path.joinpath(
            root_dir,
            "src",
            str(dt.year).zfill(4),
            str(dt.month).zfill(2),
            str(dt.day).zfill(2)
        )

        dst = Path.joinpath(
            root_dir,
            "dst",
            str(dt.year).zfill(4),
            str(dt.month).zfill(2),
            str(dt.day).zfill(2)
        )

        src.mkdir(**mkdir)
        dst.mkdir(**mkdir)

        for j in range(1, randint(2, 15)):
            src_p = Path.joinpath(
                src,
                dt.strftime("%Y-%m-%d_%H-%M-%S") + "_" + str(j).zfill(5) + ".png"
            )
            src_p.touch()
            with src_p.open("w") as f:
                f.writelines([str(src_p.resolve())])

        for k in range(1, randint(2, 15)):
            dst_p = Path.joinpath(
                dst,
                dt.strftime("%Y-%m-%d_%H-%M-%S") + "_" + str(k).zfill(5) + ".png"
            )
            dst_p.touch()
            with dst_p.open("w") as f:
                f.writelines([str(dst_p.resolve())])

    for j in range(1, randint(2, 15)):
        p = Path.joinpath(
            root_dir,
            "src",
            "foobar" + "_" + str(j).zfill(5) + ".png"
        )
        p.touch()
        with p.open("w") as f:
            f.writelines([str(p.resolve())])
