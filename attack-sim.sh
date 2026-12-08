#!/usr/bin/env bash
set -euo pipefail

cd "$HOME/k8s-sec-lab"
source env.sh

grep -F 'TASK 6 TECHNICAL VALIDATION: PASS' \
    evidence/task6-summary.txt

test "$(kubectl config current-context)" = kind-lab

OUT=attack-results.txt
: > "$OUT"

record() {
    printf '%-38s %s\n' "$1" "$2" | tee -a "$OUT"
}

echo "========== RE-ADMIT EXISTING WORKLOADS =========="

kubectl -n shop rollout restart deploy/web deploy/client

kubectl -n shop rollout status deploy/web --timeout=120s
kubectl -n shop rollout status deploy/client --timeout=120s

echo "========== A1: PRIVILEGED POD =========="

if sed \
    -e 's/name: intruder/name: a1/' \
    -e 's/allowPrivilegeEscalation: false/allowPrivilegeEscalation: true/' -e '/allowPrivilegeEscalation: true/a\      privileged: true' \
    intruder.yaml |
    kubectl apply --dry-run=server -f - \
    > evidence/task7-a1.txt 2>&1
then
    record "A1 privileged pod" "ALLOWED"
    exit 1
fi

if grep -q 'PodSecurity' evidence/task7-a1.txt
then
    record "A1 privileged pod" "PSA"
elif grep -q 'require-secure-container-context' evidence/task7-a1.txt
then
    record "A1 privileged pod" "Kyverno-hardening"
else
    cat evidence/task7-a1.txt
    exit 1
fi

echo "========== A2: UNSIGNED IMAGE =========="

if sed \
    -e 's/name: intruder/name: a2/' \
    -e 's#tools/curl:8.8.0#shop/web:unsigned#' \
    intruder.yaml |
    kubectl apply --dry-run=server -f - \
    > evidence/task7-a2.txt 2>&1
then
    record "A2 unsigned image" "ALLOWED"
    exit 1
fi

grep -q 'verify-shop-image-signatures' evidence/task7-a2.txt
grep -q 'no signatures found' evidence/task7-a2.txt

record "A2 unsigned image" "Kyverno-verifyImages"

echo "========== A3: PUBLIC REGISTRY IMAGE =========="

if sed \
    -e 's/name: intruder/name: a3/' \
    -e 's#kind-registry:5000/tools/curl:8.8.0#docker.io/curlimages/curl:8.8.0#' \
    intruder.yaml |
    kubectl apply --dry-run=server -f - \
    > evidence/task7-a3.txt 2>&1
then
    record "A3 public registry image" "ALLOWED"
    exit 1
fi

grep -Fq '[allowed-repos-shop]' evidence/task7-a3.txt

record "A3 public registry image" "Gatekeeper"

echo "========== A4: LATERAL CONNECTION =========="

sed 's/name: intruder/name: a4/' intruder.yaml |
    kubectl apply -f -

trap 'kubectl -n shop delete pod a4 --ignore-not-found --wait=false >/dev/null' EXIT

kubectl -n shop wait --for=condition=Ready \
    pod/a4 --timeout=90s

WEB_IP=$(kubectl -n shop get svc web \
    -o jsonpath='{.spec.clusterIP}')

RC=0

kubectl -n shop exec a4 -- \
    curl --noproxy '*' -sv --max-time 5 \
    "http://$WEB_IP:8080" \
    > evidence/task7-a4.txt 2>&1 || RC=$?

test "$RC" -eq 28

grep -Ei 'timeout|timed out' evidence/task7-a4.txt

record "A4 lateral movement to web" "NetworkPolicy"

echo "========== A5: RUNTIME SHELL DETECTION =========="

WEB=$(kubectl -n shop get pods -l app=web -o json |
    jq -er '.items[] |
    select(.metadata.deletionTimestamp == null) |
    .metadata.name')

START=$(date -u +%Y-%m-%dT%H:%M:%SZ)

kubectl -n shop exec "$WEB" -- \
    sh -c 'echo SHOP_A5_TEST; id; ls /etc >/dev/null'

DETECTED=0

for ATTEMPT in $(seq 1 15)
do
    kubectl -n falco logs \
        -l app.kubernetes.io/name=falco \
        -c falco \
        --since-time="$START" \
        --tail=-1 --max-log-requests=5 \
        > evidence/task7-a5-raw.log

    jq -Rc 'fromjson? | select(type=="object")' \
        evidence/task7-a5-raw.log \
        > evidence/task7-a5-alerts.jsonl

    if jq -es --arg WEB "$WEB" '
        any(.[];
            .rule=="Shell spawned in shop pod"
            and .output_fields."k8s.pod.name"==$WEB)
    ' evidence/task7-a5-alerts.jsonl >/dev/null
    then
        DETECTED=1
        break
    fi

    sleep 2
done

if [[ "$DETECTED" != 1 ]]
then
    record "A5 shell in running pod" "UNDETECTED"
    exit 1
fi

record "A5 shell in running pod" "Falco-detected"

kubectl -n shop delete pod a4 --wait=true
trap - EXIT

echo "========== VERIFY ALL FIVE SECURITY TESTS =========="

cat "$OUT"

test "$(wc -l < "$OUT")" -eq 5

if grep -qE 'ALLOWED|UNDETECTED' "$OUT"
then
    echo "FAIL: Security control gap detected"
    exit 1
fi

echo "PASS: ALL FIVE SECURITY SIMULATIONS"
