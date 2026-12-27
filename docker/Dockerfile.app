# Local builds use the local daemon's tag. CI always passes a GHCR digest.
ARG BASE_IMAGE=localhost/bot7685-base:local
FROM ${BASE_IMAGE}

WORKDIR /app
COPY bot.py ./
COPY src/ ./src/

ENV HOST=0.0.0.0 PORT=8090
ENTRYPOINT ["python3", "bot.py"]
