FROM apache/superset@sha256:16b50bbef6648912a79e3293d418fefa743ce555d36c5af6b85d859119ed7f88
USER root
RUN uv pip install --python /app/.venv/bin/python PyMySQL==1.1.2 cryptography==46.0.5
COPY deploy/appliance/superset_config.py /app/pythonpath/superset_config.py
COPY deploy/appliance/work_security.py /app/pythonpath/work_security.py
COPY deploy/appliance/disable_telemetry.py /tmp/disable_telemetry.py
RUN /app/.venv/bin/python /tmp/disable_telemetry.py
COPY deploy/appliance/localize_superset.py /tmp/localize_superset.py
RUN /app/.venv/bin/python /tmp/localize_superset.py
COPY deploy/appliance/fix_viewer_color_save.py /tmp/fix_viewer_color_save.py
RUN /app/.venv/bin/python /tmp/fix_viewer_color_save.py
USER superset
