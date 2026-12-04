# Photoalbum

Organize Photos by date using there file name (which must include the date) so
they can be used in project like **Immich**.


## Usage

The tool scans the `./src` directory for new files and compares them with
already formatted images in the `./dst` directory. Therefore the new images
are renamed (and numbered) correctly if the there is a file in the `./dst`
directory with the same file name.

By default the images from `./src` will only be copied and not moved. They will
also not be copied to `./dst` directly, but to the `./output` directory.
Therefore you can extra check if everything worked correctly.

Then you can import the new formatted images from `./output` to `./dst`

This behavior can be changed via the configuration.

### Run the client

#### Locally

The client is build with **uv**

```shell
# Run the client with the default configuration
uv run photoalbum run

# Run the client with the configurations from config.yaml
uv run photoalbum run -i config.yaml

# Run the client with the configurations from config.yaml and moves the files
uv run photoalbum run -i config.yaml --move

...
```

#### Container

I also included a `Dockerfile` that can be used to create a docker image with
the tool. This adds another layer of security to it.

By running the client with the `./src` and `./dst` directory mounted as
**read-only** into the container, it is impossible, that your images will be
corrupted (if something went wrong).

1. Build the docker image
   ```
   docker build . --no-cache --tag photoalbum:latest
   ```
2. Run the container
   Create a docker compose file

   ```yaml
   services:
     photoalbum:
       image: photoalbum:latest
       volumes:
         # Mount your folders
         - /tmp/photoalbum/src:/app/src:ro
         - /tmp/photoalbum/dst:/app/dst:ro
         - /tmp/photoalbum/output:/app/output
         - /tmp/photoalbum/config:/app/.config
   ```

   Run the client

   ```shell
   docker compose run --rm photoalbum:latest run
   ```

### Configuration

There are two ways to configure the tool:

- Via the config file
- Via the terminal client flags options

> [!IMPORTANT]
> The flag options will overwrite the config file

Both config file and client flags, have the same option. There is one extra
client flag for the config file.

#### File

The file can either be in **YAML** or in **JSON** format

The default config file looks like this

```yaml
# Path to the config directory
config_directory: ./.config
# If the files will be copied, if false they will be moved
copy_files: True
# Create a XMP file next to the image (useful for Immich)
create_xmp_sidecar: True
# The format the Images will be renamed
datetime_format: iso_timestamp
# Will run the tool, but will not change the files
dry_run: False
# Path to the destination directory
dst_directory: ./dst
# Path to the output directory
output_directory: ./output
# What the result file format will be
result_format: yaml
# Path to the source directory
src_directory: ./src
# How many zeros will be used for the numbering (e.g. *_00001.png)
suffix_numbering_length: 5
# Timezone, that will be used (mostly important for the XMP sidecar)
timezone: Europe/Vienna
# If you want to use the output directory of the destination directory
use_output_directory: True
```

### Results

At the end of each run there will be a results file (in **YAML** or **JSON**)
that summarizes, what was done. This file can be used to check the output or
even to redo the changes

## Supported file names

Each of the following file names are supported including their mutational
species with a prefix + underline (e.g `IMG_`) and underline + suffix (e.g.
`_00001`) or both combined of them.

|**Datetime name**|**Format**|
|-|-|
|*Compact Date*|`YYYYMMDD`|
|*Compact Timestamp*|`YYYYMMDDHHMMSS`|
|*Compact Hyphenated Timestamp*|`YYYYMMDD_HHMMSS`|
|*ISO Date*|`YYYY-MM-DD`|
|*ISO Timestamp*|`YYYY-MM-DD_HH-MM-SS`|
|*ISO Derived Timestamp*|`YYYY-MM-DD_HHMMSS`|

you can also see the list by running

```shell
uv run photoalbum formats
```

## Motivation

### Why I need to sort my photos?

The last years, I was scanning all my family photos and my sorting process, was
changing multiple times. Because I have now ~1000 Photos, that needed to be
sorted, I created this little tool as a helper

### Why using the file name and not metadata?

Most of the images, where scanned and therefore does not have the correct
metadata. But the scanner I used, gave me the option to set the filename and I
used it for using the date of the photo as filename.

Because the scanner still did not gave me so much configuration, I now wanted
to sort them properly and uniform. Therefore this tool takes the filename, for
creating the new filename of the photos.

## Roadmap

> [!IMPORTANT]
> This is just a list of ideas and I cannot promise, that I will add them in
the future.
- Add a function to redo the process
- Add more datetime formats
- Add a release pipeline for the wheel file
- Add a release pipeline for the docker image
