# Security architecture

Author: Tariq Hussain

## Infrastructure

Two-node kind cluster with Calico networking and a private
container registry. Kubernetes workloads run in the shop namespace.

## Admission layer

- Restricted PSA enforces the baseline pod security requirements.
- Kyverno verifies container security context and image signatures.
- Gatekeeper enforces allowed registry prefixes and ownership labels.
- Signed SPDX attestations are mandatory for shop images.

## Network layer

Four shop NetworkPolicies implement default-deny, explicit DNS
access and authorized client-to-storefront connectivity.

Kyverno generates synchronized default-deny policies for namespaces
labelled tier=app.

## Runtime layer

Falco agents monitor both nodes using modern eBPF. Custom rules
detect shell execution and network utility execution in shop.

The HTTP responder checks the alert namespace, pod name and
container identity before requesting deletion with UID preconditions.

The responder's Kubernetes permissions are limited to getting and
deleting pods in shop.

## Recovery

Kubernetes Deployments recreate deleted pods. The automated
response test verified distinct original and replacement pod UIDs
and successful restored application connectivity.
