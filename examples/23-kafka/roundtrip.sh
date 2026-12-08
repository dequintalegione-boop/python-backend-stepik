#!/usr/bin/env bash
set -euo pipefail

kafka_home="${1:?Pass the Kafka distribution directory}"
archive_data="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
workspace="$(mktemp -d)"
cd -- "$kafka_home"
broker=127.0.0.1:19092
controller=127.0.0.1:19093
properties="$workspace/server.properties"

sed -e "s@^listeners=.*@listeners=PLAINTEXT://$broker,CONTROLLER://$controller@" \
    -e "s@^advertised.listeners=.*@advertised.listeners=PLAINTEXT://$broker,CONTROLLER://$controller@" \
    -e "s@^controller.quorum.bootstrap.servers=.*@controller.quorum.bootstrap.servers=$controller@" \
    -e "s@^log.dirs=.*@log.dirs=$workspace/data@" config/server.properties > "$properties"

export KAFKA_HEAP_OPTS='-Xms256m -Xmx512m' LOG_DIR="$workspace/log"
cluster_id="$(bin/kafka-storage.sh random-uuid)"
bin/kafka-storage.sh format --standalone -t "$cluster_id" -c "$properties" >/dev/null
bin/kafka-server-start.sh "$properties" > "$workspace/server.log" 2>&1 &
pid=$!
trap 'kill "$pid" 2>/dev/null || true' EXIT

for _ in {1..6}; do
  if timeout 8 bin/kafka-topics.sh --bootstrap-server "$broker" --list >/dev/null 2>&1; then
    break
  fi
  if ! kill -0 "$pid" 2>/dev/null; then
    tail -25 "$workspace/server.log"
    exit 1
  fi
done
bin/kafka-topics.sh --bootstrap-server "$broker" --create --topic bookings.events --partitions 2 --replication-factor 1
bin/kafka-console-producer.sh --bootstrap-server "$broker" --topic bookings.events \
  --reader-property parse.key=true --reader-property key.separator=: < "$archive_data/record-lines.txt"
bin/kafka-console-consumer.sh --bootstrap-server "$broker" --topic bookings.events --from-beginning \
  --max-messages 2 --timeout-ms 9000 \
  --formatter-property print.key=true --formatter-property print.partition=true \
  --formatter-property print.offset=true | tee "$workspace/events.txt"
grep -q evt-105 "$workspace/events.txt"
grep -q evt-106 "$workspace/events.txt"
printf 'Kafka roundtrip verified. Local lab data: %s\n' "$workspace"
