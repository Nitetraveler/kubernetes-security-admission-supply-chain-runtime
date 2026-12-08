#!/usr/bin/env bash
set -euo pipefail

LAB="$HOME/k8s-sec-lab"
export PATH="$LAB/bin:$PATH"

IMAGE="${1:?Image required}"
CLUSTER="${2:-lab}"

case "$IMAGE" in
    calico/*|aquasec/*|curlimages/*)
        IMAGE="docker.io/$IMAGE"
        ;;
esac

docker pull --platform linux/amd64 "$IMAGE"

ARCHIVE=$(mktemp --suffix=.tar)

trap 'rm -f "$ARCHIVE"' EXIT

if docker image save --help | grep -q -- '--platform'
then
    docker image save \
        --platform linux/amd64 \
        -o "$ARCHIVE" "$IMAGE"
else
    docker image save -o "$ARCHIVE" "$IMAGE"
fi

NODES=$(kind get nodes --name "$CLUSTER")

test -n "$NODES"

for NODE in $NODES
do
    echo "Importing $IMAGE into $NODE"

    docker exec -i "$NODE" \
        ctr -n k8s.io images import \
        --platform linux/amd64 \
        - < "$ARCHIVE"

    docker exec "$NODE" crictl inspecti "$IMAGE" >/dev/null

    echo "PASS: $IMAGE available on $NODE"
done
