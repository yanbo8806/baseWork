FROM registry.fit2cloud.com/maxkb/maxkb:v2.10.10-lts@sha256:f97a991e5b93713357d04f0f5a92ad0f6f8b54c254a2cd8119fc8a4358cee2fe
COPY bridge /opt/maxkb-app/apps/work_bridge
COPY overlay.py /opt/work-demo/overlay.py
COPY seed.py /opt/work-demo/seed.py
COPY seed_gallery.py /opt/work-demo/seed_gallery.py
COPY seed_workspace.py /opt/work-demo/seed_workspace.py
COPY gallery /opt/work-demo/gallery
COPY example_server.py /opt/work-demo/example_server.py
COPY assets /opt/work-demo/assets
COPY templates.json /opt/work-demo/templates.json
RUN python /opt/work-demo/overlay.py

