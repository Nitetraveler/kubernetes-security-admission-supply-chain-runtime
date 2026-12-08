#!/usr/bin/env bash
cd ~/k8s-sec-lab
p=0; f=0
check() { if eval "$2" >/dev/null 2>&1; then echo "PASS  $1"; p=$((p+1)); else echo "FAIL  $1"; f=$((f+1)); fi; }

check "Setup: 2 nodes Ready"                 "[ \$(kubectl get nodes --no-headers | grep -c ' Ready') -eq 2 ]"
check "Setup: Calico running"                "kubectl -n kube-system rollout status ds/calico-node --timeout=5s"
check "T1: apiserver --profiling=false"      "docker exec lab-control-plane grep -q -- '--profiling=false' /etc/kubernetes/manifests/kube-apiserver.yaml"
check "T1: kube-bench FAIL count reduced"    "[ \$(jq .Totals.total_fail kube-bench-after.json) -lt \$(jq .Totals.total_fail kube-bench-before.json) ]"
check "T1: kubesec score >= 7"               "[ \$(kubesec scan good-pod.yaml | jq '.[0].score') -ge 7 ]"
check "T2: SBOM exists with packages"        "[ \$(jq '.packages|length' sbom-web.spdx.json) -gt 10 ]"
check "T2: web:1.0 signature valid"          "cosign verify --key cosign.pub --insecure-ignore-tlog=true --allow-insecure-registry localhost:5001/shop/web:1.0"
check "T2: SBOM attestation valid"           "cosign verify-attestation --key cosign.pub --type spdxjson --insecure-ignore-tlog=true --allow-insecure-registry localhost:5001/shop/web:1.0"
check "T2: unsigned image NOT verifiable"    "! cosign verify --key cosign.pub --insecure-ignore-tlog=true --allow-insecure-registry localhost:5001/shop/web:unsigned"
check "T3: PSA restricted on shop"           "[ \"\$(kubectl get ns shop -o jsonpath='{.metadata.labels.pod-security\.kubernetes\.io/enforce}')\" = restricted ]"
check "T3: 4 NetworkPolicies in shop"        "[ \$(kubectl -n shop get netpol --no-headers | wc -l) -ge 4 ]"
check "T3: client reaches web"               "kubectl -n shop exec deploy/client -- curl -sf --max-time 5 web:8080"
check "T4: Kyverno policies Ready"           "[ \$(kubectl get clusterpolicy -o jsonpath='{.items[*].status.conditions[?(@.type==\"Ready\")].status}' | grep -o True | wc -l) -ge 2 ]"
check "T4: running web image pinned to digest" "kubectl -n shop get pods -l app=web -o jsonpath='{.items[0].spec.containers[0].image}' | grep -q '@sha256:'"
check "T5: Gatekeeper templates present"     "kubectl get constrainttemplate k8sallowedrepos k8srequiredlabels"
check "T5: public image denied"              "! (sed -e 's/name: intruder/name: v1/' -e 's#kind-registry:5000/tools/curl:8.8.0#docker.io/curlimages/curl:8.8.0#' intruder.yaml | kubectl apply --dry-run=server -f -)"
check "T5: unlabelled deployment denied"     "kubectl create deployment v2 -n shop --image=kind-registry:5000/shop/web:1.0 --dry-run=server 2>&1 | grep -q deployments-must-have-owner"
check "T6: Falco DaemonSet ready on 2 nodes" "[ \"\$(kubectl -n falco get ds falco -o jsonpath='{.status.numberReady}')\" = 2 ]"
check "T6: custom shell rule loaded"         "kubectl -n falco get cm -o yaml | grep -q 'Shell spawned in shop pod'"
check "T7: attack simulation no gaps"        "[ -s attack-results.txt ] && ! grep -qE 'ALLOWED|UNDETECTED' attack-results.txt"
check "T7: report generated without TODO"    "[ -s security-report.md ] && ! grep -q TODO security-report.md"

echo "----"; echo "PASSED: $p  FAILED: $f"
