FROM work-appliance-superset:6.1.0
USER root
RUN apt-get update && apt-get install -y --no-install-recommends libreoffice-writer poppler-utils fonts-noto-cjk && rm -rf /var/lib/apt/lists/*
RUN uv pip install --python /app/.venv/bin/python pdf2image==1.17.0
COPY extensions/appliance-resources/fonts/NotoSansSC-Regular.ttf /usr/share/fonts/truetype/work/NotoSansSC-Regular.ttf
RUN fc-cache -f
ENTRYPOINT ["/app/.venv/bin/python"]
