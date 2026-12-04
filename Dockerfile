# Stage 1: Build dependencies
FROM alpine:3.24 AS builder

RUN apk upgrade --no-cache && apk add --no-cache python3 py3-pip

WORKDIR /build

COPY requirements.txt .

RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install \
    --no-cache-dir \
    --target=/opt/python-packages \
    -r requirements.txt


# Stage 2: Production image
FROM alpine:3.24

RUN apk upgrade --no-cache && apk add --no-cache python3

ENV PYTHONUNBUFFERED=1
ENV PYTHONPATH=/opt/python-packages

WORKDIR /app

COPY --from=builder /opt/python-packages /opt/python-packages

COPY src/ ./src/

ENV PORT=8080

EXPOSE 8080

USER 1000:1000

CMD ["python3", "src/server.py"]
