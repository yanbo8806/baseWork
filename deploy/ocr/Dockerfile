FROM python:3.11-slim@sha256:673719e071ecf27434fd2635bbd8d00f49f4fdd81f243143438a42ced8bedf60
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 libgl1 libglib2.0-0 && rm -rf /var/lib/apt/lists/*
RUN python -m venv /opt/ocr-venv
ENV PATH=/opt/ocr-venv/bin:$PATH PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
COPY app/xiaomi-ocr /opt/xiaomi-ocr
COPY extensions/ocr-worker/requirements.txt /opt/work-ocr/requirements.txt
ARG PIP_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/
RUN pip install --no-cache-dir --timeout 25 --retries 2 -i $PIP_INDEX_URL -r /opt/xiaomi-ocr/skills/xiaomi-ocr/requirements.txt -r /opt/work-ocr/requirements.txt
COPY extensions/ocr-worker /opt/work-ocr
WORKDIR /opt/work-ocr
CMD ["python", "server.py"]
