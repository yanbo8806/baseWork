#!/bin/bash
set -e
# The image otherwise sizes each JVM from the host's entire memory.
sed -i 's/^MEMORY_SIZE=.*/MEMORY_SIZE=2G/' /iotdb/conf/datanode-env.sh
sed -i 's/^MEMORY_SIZE=.*/MEMORY_SIZE=512M/' /iotdb/conf/confignode-env.sh
exec /iotdb/sbin/entrypoint.sh all
