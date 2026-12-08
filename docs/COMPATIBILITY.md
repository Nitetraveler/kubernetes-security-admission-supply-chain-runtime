# Compatibility decisions and limitations

Author: Tariq Hussain

## CIS benchmark

The actual profiling check was 1.2.16. The failing control count
decreased from 11 to 10. Full CIS compliance is not claimed.

## Supply chain

The Syft SPDX scan did not identify the operating system correctly.
The direct Trivy image gate and signed SBOM verification were retained.

Cosign verification used offline, key-based verification without
transparency-log verification for this isolated laboratory.

## Kyverno

An internal HTTPS proxy resolves the older Kyverno release's
compatibility issue with an HTTP-only registry.

The self-signed certificate and insecure-registry setting are
laboratory accommodations, not production TLS recommendations.

## Falco

The original chart 4.6.0 / Falco 0.38.1 failed during initialization
on the supplied kernel. Chart 9.2.1 with image override 0.45.2
was used successfully with modern eBPF.

The chart's application metadata and the overridden container image
version can differ. The final DaemonSet image is recorded in evidence.

The exact original low-level initialization cause was not conclusively
established.

## Automated response

Automatic pod deletion can interrupt legitimate workloads. The
demonstration is namespace-scoped, identity-checked and network-restricted.

Production deployments require authenticated alert transport,
authorization, rate limits and appropriate remediation controls.

## Scope

Results are based on locally executed tests. No official platform
grade or production compliance certification is claimed.
