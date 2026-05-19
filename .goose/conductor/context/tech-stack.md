# Tech Stack

> Source: Context Wizard. Every entry has a provenance fact in
> `context-manifest.yaml` (typically `repo-derived` from a manifest file).

## Languages

_(needs-more-evidence)_

## Frameworks

_(needs-more-evidence)_

## Runtime / Platform

Target delivery surfaces (PRD §4.2): Progressive Web App in the browser is the primary v1 launch target per user-provided context; native Android (v8+) and iOS (v15+) apps planned in parallel. No backend runtime has been selected — the developer has explicitly delegated stack selection to Conductor (greenfield: no existing infra, no team constraints, no cloud provider lock-in).

## Dependencies

_(needs-more-evidence)_

## Infrastructure

PRD §6 specifies non-functional posture rather than concrete vendors: microservices architecture for independent scaling of search/booking/payment/messaging (§6.3); CDN-delivered static assets for Tier 2/3 cities on 3G/4G; TLS 1.3 in transit and AES-256 at rest (§6.2); PCI-DSS handled via Razorpay (no raw card data stored); DPDP Act 2023 + UIDAI Aadhaar compliance; WCAG 2.1 AA accessibility; 99.9% uptime SLA; capacity target 10K concurrent at launch scaling to 1L by end of Year 1. Concrete provider and service selections are pending Conductor decision.

## Provenance

Manifest file pointers (`pyproject.toml`, `package.json`, `Cargo.toml`,
`go.mod`, etc.) drive the entries above. See `context-manifest.yaml`.
