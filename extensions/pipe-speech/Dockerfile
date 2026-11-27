FROM python@sha256:673719e071ecf27434fd2635bbd8d00f49f4fdd81f243143438a42ced8bedf60
RUN apt-get update && apt-get install -y --no-install-recommends ffmpeg && rm -rf /var/lib/apt/lists/*
RUN pip install --no-cache-dir vosk==0.3.45
WORKDIR /app
COPY server.py /app/server.py
USER 65534:65534
CMD ["python","/app/server.py"]
