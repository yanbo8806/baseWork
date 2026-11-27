FROM dbeaver/cloudbeaver@sha256:ca5b72170e4247aaa60984d59efe4e979cb29c7ebfd351694fd56aaa1ad03d60 AS upstream
FROM work-appliance-superset:6.1.0 AS brand
USER root
COPY --from=upstream /opt/cloudbeaver/web /opt/cloudbeaver/web
COPY branding/assets/work-logo.svg /tmp/work-logo.svg
COPY extensions/appliance-resources/branding/work-icon.png /tmp/work-icon.png
COPY extensions/appliance-resources/branding/work-icon.ico /tmp/work-icon.ico
COPY deploy/appliance/brand_cloudbeaver.py /tmp/brand_cloudbeaver.py
RUN /app/.venv/bin/python /tmp/brand_cloudbeaver.py
FROM upstream
COPY --from=brand /opt/cloudbeaver/web /opt/cloudbeaver/web
