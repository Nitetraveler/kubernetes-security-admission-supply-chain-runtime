# Shop cluster security evidence report

Author: Tariq Hussain
Generated: 2026-12-08T19:01:38Z

## CIS benchmark
- FAIL before: 11
- FAIL after: 10
- Remediated control: 1.2.16
- Hardened kubesec score: 14

## Supply chain
- Web digest: localhost:5001/shop/web@sha256:21444421fdf5ac6c526dd54bd809a9f68cc987dcd35767123a1e4c6e63675cca
- SBOM packages: 69
- Signed image and SBOM attestation: verified

## Admission controls
- Kyverno policies: shop-pod-hardening verify-shop-image-signatures
- Gatekeeper constraints:
k8sallowedrepos.constraints.gatekeeper.sh/allowed-repos-shop
k8srequiredlabels.constraints.gatekeeper.sh/deployments-must-have-owner
- Kyverno report pass/fail: 46/0

## Network isolation
- NetworkPolicies: 4

## Runtime detection
- Falco version: 0.45.2
- Ready agents: 2
- SHOP alerts in last 30 minutes: 7

## Attack simulation
```
A1 privileged pod                      PSA
A2 unsigned image                      Kyverno-verifyImages
A3 public registry image               Gatekeeper
A4 lateral movement to web             NetworkPolicy
A5 shell in running pod                Falco-detected
```

## Compatibility notes
- CIS profiling control is numbered 1.2.16 in the actual benchmark.
- Kyverno uses an internal HTTPS registry compatibility proxy.
- Original Syft SPDX scan did not recognize the OS; direct image gate passed.
- Falco upgraded from 0.38.1 to 0.45.2 following eBPF initialization failures.
- Original Falco failure logs and configuration retained.
