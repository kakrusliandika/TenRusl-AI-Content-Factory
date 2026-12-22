FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 FACTORY_DATA=/data PYTHONPATH=/app
ENV HOME=/home/factory \
    XDG_CONFIG_HOME=/home/factory/.config \
    XDG_CACHE_HOME=/home/factory/.cache \
    PIP_NO_CACHE_DIR=1

RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg espeak-ng fonts-dejavu-core ca-certificates && rm -rf /var/lib/apt/lists/* \
 && groupadd -g 10001 factory && useradd -u 10001 -g factory -m -d /home/factory factory \
 && mkdir -p /data /app && chown -R factory:factory /data /app
WORKDIR /app
COPY requirements.lock .
RUN pip install --no-cache-dir -r requirements.lock && pip check
COPY apps/backend/factory ./factory
COPY workflows/n8n/*.json ./factory/workflow_templates/
USER 10001:10001
EXPOSE 8000
CMD ["python","-m","uvicorn","factory.api:app","--host","0.0.0.0","--port","8000","--no-proxy-headers"]
