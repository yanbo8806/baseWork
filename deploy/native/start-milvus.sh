#!/bin/sh
set -eu
# Milvus 2.6 local JSON indexes contain paths relative to the configured object root "files".
# Keep that root pointing at the persistent local storage before query nodes reload segments.
storage=/var/lib/milvus/data
object_root=/milvus/files
mkdir -p "$storage"
if [ -L "$object_root" ]; then
  [ "$(readlink -f "$object_root")" = "$(readlink -f "$storage")" ] || {
    echo 'Milvus object root points outside the configured persistent storage.' >&2
    exit 1
  }
elif [ -e "$object_root" ]; then
  echo 'Milvus object root already exists; inspect it before changing storage.' >&2
  exit 1
else
  ln -s "$storage" "$object_root"
fi
cd /milvus
exec milvus run standalone
