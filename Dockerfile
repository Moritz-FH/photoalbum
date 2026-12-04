FROM python:alpine AS build

COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/

WORKDIR /app

COPY ./src /app/src
COPY ./pyproject.toml /app/pyproject.toml

RUN uv build

FROM python:alpine AS client

COPY --from=build /app/dist/photoalbum-*.whl /tmp

RUN addgroup -g 1000 photoalbum
RUN adduser -u 1000 -G photoalbum -s /bin/sh -D photoalbum

RUN pip3 install /tmp/photoalbum-*.whl

VOLUME [ "/app/.config" ]
VOLUME [ "/app/src" ]
VOLUME [ "/app/dst" ]
VOLUME [ "/app/output" ]

WORKDIR /app

RUN chown -R photoalbum:photoalbum /app

USER photoalbum

ENTRYPOINT [ "photoalbum" ]
