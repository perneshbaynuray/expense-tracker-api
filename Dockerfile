FROM alpine:3.24

RUN apk add --no-cache python3 py3-pip

ENV PYTHONUNBUFFERED=1

WORKDIR /app

COPY requirements.txt .

RUN python3 -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

ENV PATH="/opt/venv/bin:$PATH"

COPY src/ ./src/

ENV PORT=8080
EXPOSE 8080

USER 1000:1000

CMD ["python3", "src/server.py"]
