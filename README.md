# Kubernetes Security: Admission, Supply Chain and Runtime Detection

**Author: Tariq Hussain**  
**Completion date: 8 December 2026**  
**Environment: Ubuntu 24.04 LTS | Kubernetes 1.30 | kind**

![Main Tasks](https://img.shields.io/badge/Main_Tasks-7%2F7-brightgreen)
![Challenges](https://img.shields.io/badge/Challenges-3%2F3-brightgreen)
![Validator](https://img.shields.io/badge/Validator-21%2F21-brightgreen)
![Attack Simulation](https://img.shields.io/badge/Security_Tests-5%2F5-brightgreen)
![Portfolio](https://img.shields.io/badge/Engineering_Graphics-30-blue)

## Project overview

A hands-on Kubernetes defence-in-depth engineering project
combining CIS benchmarking, software supply-chain security,
admission control, network isolation, runtime detection and
automated workload remediation.

![Executive summary](portfolio/01-executive-summary.png)

## Technical architecture

![Architecture](portfolio/02-security-architecture.png)

## Verified results

| Deliverable | Result |
|---|---|
| Main tasks | 7/7 |
| Challenge extensions | 3/3 |
| Original laboratory validator | 21/21 |
| Validator failures | 0 |
| Integrated security simulations | 5/5 |
| CIS benchmark failures | Reduced from 11 to 10 |
| Hardened kubesec score | 14 |
| SBOM packages | 69 |
| Kyverno policy report | 46 pass, 0 fail |
| Gatekeeper violations | 0 |
| Falco agents | 2/2 Ready |
| Portfolio graphics | 30 |

## Security controls implemented

- CIS benchmarking and API server hardening.
- Trivy vulnerability gates and Syft SPDX inventories.
- Cosign image signatures and signed SBOM attestations.
- Restricted Pod Security Admission.
- Calico ingress and egress isolation.
- Kyverno hardening, image verification and digest mutation.
- Gatekeeper Rego registry and ownership constraints.
- Falco modern eBPF runtime threat detection.

## Advanced challenges

1. Mandatory signed SPDX attestations with Syft creator checks.
2. Automatic default-deny NetworkPolicy generation.
3. Falco-triggered automated pod deletion and workload recovery.

![Automated response](portfolio/28-automated-response.png)

## Integrated security simulation

| Scenario | Verified response |
|---|---|
| Privileged pod | PSA blocked |
| Unsigned image | Kyverno blocked |
| Public registry | Gatekeeper blocked |
| Unauthorized connection | NetworkPolicy blocked |
| Runtime shell execution | Falco detected |

## Engineering evidence

- [Security report](security-report.md)
- [Original validator](validate.sh)
- [Validation results](evidence/final-original-validator.txt)
- [Simulation results](attack-results.txt)
- [Architecture documentation](docs/ARCHITECTURE.md)
- [Compatibility and limitations](docs/COMPATIBILITY.md)
- [Engineering portfolio](portfolio/)

## Compatibility and limitations

Falco was upgraded from 0.38.1 to 0.45.2 following modern eBPF
initialization failures on the supplied kernel. Kyverno uses
an internal HTTPS compatibility proxy for its local registry.

The remaining CIS findings are documented rather than concealed.
Offline Cosign verification omits transparency-log verification.
The automated responder is a controlled laboratory demonstration,
not a production incident-response service.

Technical acceptance reflects the locally executed original
validator and challenge tests, not an independently awarded grade.

Private signing keys, credentials and sensitive runtime logs
are excluded from the public repository.

**Technical acceptance: PASS**
