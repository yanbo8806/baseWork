FROM python:3.11-slim@sha256:673719e071ecf27434fd2635bbd8d00f49f4fdd81f243143438a42ced8bedf60
WORKDIR /work
COPY deploy/mcp/vendor /wheels
RUN pip install --no-cache-dir --no-index --find-links=/wheels mcp==1.26.0 mcp-server-time==2025.8.4
COPY deploy/mcp/time_server.py /work/time_server.py
ENV PYTHONUNBUFFERED=1
CMD ["python", "/work/time_server.py"]
