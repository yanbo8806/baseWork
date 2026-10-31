FROM python:3.11-slim@sha256:673719e071ecf27434fd2635bbd8d00f49f4fdd81f243143438a42ced8bedf60
COPY deploy/demo/vendor/paho_mqtt-2.1.0-py3-none-any.whl /tmp/paho_mqtt-2.1.0-py3-none-any.whl
RUN python -m pip install --no-cache-dir --no-index /tmp/paho_mqtt-2.1.0-py3-none-any.whl
WORKDIR /work
COPY deploy/demo/simulator.py /work/simulator.py
ENV PYTHONUNBUFFERED=1
CMD ["python", "/work/simulator.py"]
