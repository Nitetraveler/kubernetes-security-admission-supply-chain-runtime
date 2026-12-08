from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import json
import re
import textwrap

OUT = Path("portfolio")
OUT.mkdir(exist_ok=True)

REPORT = Path("security-report.md").read_text()

def metric(pattern):
    return int(re.search(pattern, REPORT).group(1))

before = metric(r"FAIL before: (\d+)")
after = metric(r"FAIL after: (\d+)")
score = metric(r"Hardened kubesec score: (\d+)")
packages = metric(r"SBOM packages: (\d+)")
policies = metric(r"NetworkPolicies: (\d+)")

validator = Path("evidence/final-original-validator.txt").read_text()
passed, failed = map(int, re.search(
    r"PASSED: (\d+)\s+FAILED: (\d+)", validator
).groups())

assert (passed, failed) == (21, 0)

for i in range(1, 8):
    assert f"TASK {i} TECHNICAL VALIDATION: PASS" in Path(
        f"evidence/task{i}-summary.txt").read_text()

for i in range(1, 4):
    assert f"CHALLENGE {i} TECHNICAL VALIDATION: PASS" in Path(
        f"evidence/challenge{i}-summary.txt").read_text()

response = Path("evidence/challenge3-summary.txt").read_text()
old_uid = re.search(r"Original UID: (\S+)", response).group(1)
new_uid = re.search(r"Replacement UID: (\S+)", response).group(1)

assert old_uid != new_uid

W, H = 1600, 1000
BG = "#0B1220"
PANEL = "#152238"
WHITE = "#F1F5F9"
MUTED = "#A5B4CB"
BLUE = "#38BDF8"
GREEN = "#34D399"
AMBER = "#FBBF24"
RED = "#FB7185"

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def font(size, bold=False):
    try:
        return ImageFont.truetype(BOLD if bold else FONT, size)
    except OSError:
        return ImageFont.load_default(size=size)

def wrapped(draw, text, xy, size=27, width=42, color=MUTED):
    draw.multiline_text(
        xy, textwrap.fill(text, width),
        font=font(size), fill=color, spacing=9
    )

def base(n, title, subtitle, source):
    im = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 12), fill=BLUE)
    d.text((65, 45), "KUBERNETES SECURITY ENGINEERING",
           font=font(24, True), fill=BLUE)
    d.text((1450, 45), f"{n:02d}/30",
           font=font(26, True), fill=MUTED)
    d.text((65, 110), title, font=font(43, True), fill=WHITE)
    wrapped(d, subtitle, (65, 185), 26, 100)
    d.line((65, 880, 1535, 880), fill="#334155", width=2)
    d.text((65, 904), f"Evidence: {source}",
           font=font(19), fill=MUTED)
    d.text((65, 945), "Tariq Hussain | AIOps Engineering Portfolio",
           font=font(23, True), fill=WHITE)
    d.text((1270, 945), "08 DEC 2026",
           font=font(22), fill=BLUE)
    return im, d

def save(im, n, slug):
    im.save(OUT / f"{n:02d}-{slug}.png", optimize=True)

def cards(n, slug, title, subtitle, items, source):
    im, d = base(n, title, subtitle, source)
    count = len(items)
    cols = 2 if count > 2 else count
    rows = (count + cols - 1) // cols
    cw = (1470 - 24 * (cols - 1)) // cols
    ch = (570 - 24 * (rows - 1)) // rows

    for i, (label, value, desc, color) in enumerate(items):
        x = 65 + (i % cols) * (cw + 24)
        y = 275 + (i // cols) * (ch + 24)
        d.rounded_rectangle((x, y, x+cw, y+ch),
                            radius=22, fill=PANEL)
        d.rectangle((x+22, y+28, x+29, y+ch-28), fill=color)
        d.text((x+48, y+30), label,
               font=font(26, True), fill=MUTED)
        d.text((x+48, y+83), value,
               font=font(46, True), fill=color)
        wrapped(d, desc, (x+48, y+157), 23, 46)

    save(im, n, slug)

def flow(n, slug, title, subtitle, stages, source):
    im, d = base(n, title, subtitle, source)
    count = len(stages)
    gap = 48
    cw = (1470 - gap * (count - 1)) // count
    for i, (label, desc, color) in enumerate(stages):
        x = 65 + i * (cw + gap)
        y = 320
        d.rounded_rectangle((x,y,x+cw,y+400),
                            radius=20, fill=PANEL)
        d.rectangle((x+20,y+25,x+cw-20,y+32), fill=color)
        d.text((x+20,y+63), f"0{i+1}",
               font=font(30, True), fill=color)
        wrapped(d, label, (x+20,y+125), 28,
                max(12, cw//16), WHITE)
        wrapped(d, desc, (x+20,y+240), 21,
                max(14, cw//12))
        if i < count-1:
            ax = x + cw + 8
            d.line((ax,520,ax+30,520), fill=BLUE, width=4)
            d.polygon([(ax+30,520),(ax+20,511),(ax+20,529)],
                      fill=BLUE)
    save(im, n, slug)

def bars(n, slug, title, subtitle, items, source):
    im, d = base(n, title, subtitle, source)
    maximum = max(v for _,v,_ in items)
    step = min(150, 520 // len(items))
    for i, (label,value,color) in enumerate(items):
        y = 290 + i*step
        d.text((85,y), label, font=font(27,True), fill=WHITE)
        d.rounded_rectangle((520,y,1400,y+55),
                            radius=14, fill=PANEL)
        length = int(880 * value / maximum) if maximum else 0
        if length:
            d.rounded_rectangle((520,y,520+length,y+55),
                                radius=14, fill=color)
        d.text((1430,y+5), str(value),
               font=font(32,True), fill=color)
    save(im, n, slug)

cards(1,"executive-summary","Technical acceptance",
      "All required technical deliverables passed.",
      [("Main tasks","7 / 7","Seven completed tasks",GREEN),
       ("Challenges","3 / 3","All extensions verified",GREEN),
       ("Validator","21 / 21","Zero failed checks",GREEN),
       ("Simulations","5 / 5","Security responses verified",BLUE)],
      "final-original-validator.txt")

flow(2,"security-architecture","Defence-in-depth architecture",
     "Independent admission, network and runtime controls.",
     [("Registry","Signed images and SBOM",BLUE),
      ("Admission","PSA, Kyverno and Gatekeeper",GREEN),
      ("Workloads","Calico network isolation",BLUE),
      ("Runtime","Falco detection and response",AMBER)],
     "security-report.md")

bars(3,"cis-comparison","CIS benchmark remediation",
     "Findings reduced; residual findings remain.",
     [("Before",before,RED),("After",after,AMBER)],
     "kube-bench-before.json / kube-bench-after.json")

flow(4,"control-plane","API server hardening",
     "Measured remediation of actual benchmark control 1.2.16.",
     [("Benchmark","Identify profiling finding",AMBER),
      ("Remediate","Set --profiling=false",BLUE),
      ("Revalidate","Verify reduced fail count",GREEN)],
     "task1-summary.txt")

bars(5,"kubesec-score","Manifest security assessment",
     "Hardened manifest compared with required minimum.",
     [("Required minimum",7,BLUE),("Hardened pod",score,GREEN)],
     "task1-kubesec-good.json")

cards(6,"vulnerability-gate","Container vulnerability gate",
      "Direct image scanning determines release eligibility.",
      [("Legacy image","DENIED","HIGH/CRITICAL gate failed",RED),
       ("Hardened image","PASS","Direct image security gate",GREEN)],
      "task2-summary.txt")

cards(7,"sbom-inventory","Software bill of materials",
      "Syft SPDX package inventory and cryptographic evidence.",
      [("Packages",str(packages),"Recorded software packages",BLUE),
       ("Attestation","VERIFIED","Signed SPDX document",GREEN)],
      "sbom-web.spdx.json")

flow(8,"signing-chain","Cryptographic supply chain",
     "Image identity and evidence bound to an immutable digest.",
     [("Build","Hardened storefront",BLUE),
      ("Identify","SHA-256 image digest",BLUE),
      ("Sign","Cosign key pair",GREEN),
      ("Attest","Signed SPDX evidence",GREEN)],
     "task2-summary.txt")

cards(9,"unsigned-image","Unsigned image rejection",
      "Valid signatures required at admission.",
      [("Signed image","ADMITTED","Verified public key",GREEN),
       ("Unsigned image","DENIED","No signatures found",RED)],
      "task4-unsigned-denial.txt")

flow(10,"registry-compatibility","Registry compatibility recovery",
     "Internal HTTPS proxy preserves original signed artifacts.",
     [("Kyverno","HTTPS verification request",BLUE),
      ("TLS proxy","Lab-scoped compatibility",AMBER),
      ("Registry","Original images and signatures",GREEN)],
     "task4-summary.txt")

cards(11,"pod-security","Restricted Pod Security Admission",
      "Unsafe privileged test rejected before deployment.",
      [("Namespace","RESTRICTED","Pod Security Admission enforced",GREEN),
       ("Privileged pod","BLOCKED","Server-side admission denial",RED)],
      "task7-a1.txt")

cards(12,"network-isolation","Calico network isolation",
      "Default-deny combined with explicit permitted traffic.",
      [("Policies",str(policies),"Original shop NetworkPolicies",BLUE),
       ("Intruder","BLOCKED","Unauthorized HTTP connection",GREEN)],
      "task3-summary.txt")

flow(13,"authorized-connectivity","Authorized storefront connectivity",
     "Allowed traffic remains operational after isolation.",
     [("Client","Approved application identity",BLUE),
      ("Policy","Allow TCP port 8080",GREEN),
      ("Web service","HTTP 200",GREEN)],
     "task3-summary.txt")

flow(14,"lateral-movement","Lateral movement containment",
     "Unauthorized lab pod cannot reach the storefront.",
     [("Intruder","Compliant but unauthorized pod",AMBER),
      ("Default deny","No matching allow rule",RED),
      ("Connection","Timed out",GREEN)],
     "task7-a4.txt")

cards(15,"egress-policy","Controlled network egress",
      "DNS is explicitly permitted; external connection timed out.",
      [("DNS","ALLOWED","TCP and UDP port 53",GREEN),
       ("External test","TIMEOUT","Observed connection result",AMBER)],
      "task3-summary.txt")

cards(16,"kyverno","Kyverno policy enforcement",
      "Independent hardening and signature admission rules.",
      [("Hardening","ENFORCE","Container security requirements",GREEN),
       ("Signatures","ENFORCE","Cryptographic image verification",GREEN)],
      "task4-summary.txt")

flow(17,"digest-pinning","Immutable deployment identity",
     "Automatically mutated image references and verified live digests.",
     [("Image tag","Admission request",BLUE),
      ("Kyverno","Verify and mutate digest",GREEN),
      ("Running pod","Immutable SHA-256 identity",GREEN)],
     "task4-live-digests.txt")

cards(18,"filesystem-hardening","Container security baseline",
      "Admission rejects a writable root filesystem.",
      [("Root filesystem","READ ONLY","Writable test rejected",GREEN),
       ("Escalation","DENIED","Required security context",GREEN)],
      "task4-writable-denial.txt")

cards(19,"gatekeeper","Gatekeeper organizational controls",
      "Both Rego constraints independently enforced.",
      [("Registry","DENY","Public registry rejected",GREEN),
       ("Ownership","REQUIRED","Missing owner rejected",GREEN)],
      "task5-summary.txt")

bars(20,"policy-audits","Admission policy audit",
     "Observed final main-task audit outcomes.",
     [("Kyverno passes",46,GREEN),
      ("Kyverno failures",0,RED),
      ("Registry violations",0,AMBER),
      ("Ownership violations",0,AMBER)],
     "security-report.md")

bars(21,"falco-availability","Runtime agent recovery",
     "DaemonSet readiness before and after compatibility upgrade.",
     [("Falco 0.38.1 ready",0,RED),
      ("Falco 0.45.2 ready",2,GREEN)],
     "task6-summary.txt")

flow(22,"falco-modern-ebpf","Modern eBPF recovery",
     "Kernel retained; original failure evidence preserved.",
     [("Original engine","Initialization failed",RED),
      ("Upgrade","Falco 0.45.2",AMBER),
      ("Runtime","Both agents ready",GREEN)],
     "task6-summary.txt")

bars(23,"runtime-alerts","Verified runtime alerts",
     "Recorded counts from the controlled Task 6 test.",
     [("Network tool",1,BLUE),("Custom shell",3,AMBER),
      ("Terminal shell",2,GREEN)],
     "task6-alert-counts.txt")

flow(24,"integrated-simulation","Integrated security simulation",
     "Five independent security control responses verified.",
     [("A1 / PSA","Privileged pod blocked",GREEN),
      ("A2 / Kyverno","Unsigned blocked",GREEN),
      ("A3 / OPA","Public image blocked",GREEN),
      ("A4 / Calico","Connection blocked",GREEN),
      ("A5 / Falco","Shell detected",AMBER)],
     "attack-results.txt")

cards(25,"mandatory-attestation","Challenge 1: SBOM enforcement",
      "A valid signature alone is insufficient for shop images.",
      [("Release 1.0","ADMITTED","Signed image and SBOM",GREEN),
       ("Release 1.1","DENIED","Valid signature, missing SBOM",RED)],
      "challenge1-summary.txt")

flow(26,"namespace-generation","Challenge 2: automatic isolation",
     "A labelled namespace receives a default-deny policy.",
     [("Namespace","tier=app",BLUE),
      ("Kyverno","Generate NetworkPolicy",GREEN),
      ("Isolation","Default-deny both directions",GREEN)],
     "challenge2-summary.txt")

flow(27,"policy-reconciliation","Automatic policy reconciliation",
     "Synchronization restores a deleted generated policy.",
     [("Generated","Default-deny policy exists",GREEN),
      ("Test deletion","Policy removed",AMBER),
      ("Reconcile","Policy automatically restored",GREEN)],
     "challenge2-restored-networkpolicy.yaml")

flow(28,"automated-response","Challenge 3: automated response",
     "Actual shell event triggers namespace-scoped remediation.",
     [("Shell event","Falco detects execution",AMBER),
      ("HTTP alert","Python listener receives event",BLUE),
      ("RBAC check","Validate pod identity",GREEN),
      ("Recovery","Delete and replace pod",GREEN)],
     "challenge3-summary.txt")

cards(29,"pod-replacement","Automatic workload recovery",
      "Different pod UIDs prove genuine replacement.",
      [("Original UID",old_uid[:12],"Affected pod deleted",AMBER),
       ("Replacement UID",new_uid[:12],
        "New pod and restored storefront",GREEN)],
      "challenge3-summary.txt")

cards(30,"final-acceptance","Final technical acceptance",
      "Validated deliverables and documented compatibility adjustments.",
      [("Validator",f"{passed} / 21","Original acceptance script",GREEN),
       ("Failures",str(failed),"No failed validator checks",GREEN),
       ("Technical tasks","10 / 10","Main tasks and extensions",BLUE),
       ("CIS findings",str(after),"Residual findings documented",AMBER)],
      "final-original-validator.txt")

files = sorted(OUT.glob("*.png"))
assert len(files) == 30, len(files)

for file in files:
    with Image.open(file) as im:
        assert im.size == (1600, 1000)
        im.verify()
    print(f"PASS: {file.name}")

print("PASS: All 30 engineering graphics verified")
