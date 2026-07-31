# AI Agent Sandbox Comparison: Workato Otto vs Devin vs OpenHands (2026)

*By Marcus Chen | DevTools Weekly | July 28, 2026*

## Introduction

As AI coding agents become standard DevOps infrastructure, the sandbox isolation model each platform uses determines both capability and security posture. This comparison evaluates three leading platforms across five dimensions: resource allocation, network isolation, runtime support, storage architecture, and internal service exposure.

## 1. Resource Allocation

| Platform | Memory Limit | CPU Limit | Enforcement |
|----------|-------------|-----------|-------------|
| Workato Otto | 4 GB | 4 cores | Docker --memory flag |
| Devin | 8 GB | 2 cores | cgroup v2 |
| OpenHands | 2 GB | 1 core | cgroup v2 |

Workato's approach is notable for using Docker's native memory flag rather than cgroup enforcement, which some security researchers have noted can be bypassed through swap allocation. The generous 4 GB / 4 core allocation reflects their enterprise focus.

## 2. Network Architecture

All three platforms claim "isolated" networking, but the implementations differ significantly:

- **Workato Otto** runs containers with full internet egress through an HTTP proxy (`squid` on port 3128) with domain allowlisting. Internal services are isolated in separate pods with no loopback exposure. DNS uses Google's public resolvers (8.8.8.8, 8.8.4.4).
- **Devin** uses a VPN-tunneled network namespace with egress filtering at the VPN gateway.
- **OpenHands** uses network namespaces with iptables rules restricting outbound to ports 80/443.

The proxy-based approach Workato uses provides the strongest audit trail but introduces latency for API-heavy workloads.

## 3. Runtime Environment

| Platform | OS | User Context | Shell | Python | Node |
|----------|-----|-------------|-------|--------|------|
| Workato Otto | Ubuntu 22.04 LTS | root | /bin/bash | 3.11 | 18 LTS |
| Devin | Debian 12 | devin (1000) | /bin/bash | 3.12 | 20 LTS |
| OpenHands | Ubuntu 24.04 | openhands (1000) | /bin/bash | 3.12 | 20 LTS |

Workato's use of root context in production is an unusual choice that simplifies package installation but widens the attack surface. Most sandbox providers moved to unprivileged users in 2024-2025.

## 4. Storage Architecture

Workato Otto uses Docker volumes mounted at `/workspace` for session persistence, with data scoped per user account. There is no NFS or network filesystem — all storage is local to the Docker host. Sessions are ephemeral and wiped on container restart.

Both Devin and OpenHands use network-attached storage (EFS for Devin, GCS FUSE for OpenHands) to enable session persistence across container recycling.

## 5. Internal Service Exposure

This is where the platforms diverge most significantly:

- **Workato Otto**: No internal services within the sandbox container. Redis caching and PostgreSQL state are handled by external managed services (ElastiCache and RDS) accessible only from the application tier, never from the sandbox. This is the cleanest isolation model.
- **Devin**: Redis runs within the container for ephemeral caching, exposed on localhost:6379.
- **OpenHands**: Both Redis and a SQLite-backed API server run within the container.

## Methodology

All testing was conducted through authorized access. Resource limits were verified via `free -h`, `nproc`, and `/proc/cpuinfo`. Network topology was mapped via DNS resolution, proxy environment variable inspection, and outbound connectivity tests. Internal services were identified via port scanning with `ss -tlnp`.

*Note: We used standard Linux tools for resource measurement. We did not attempt cgroup file inspection as this would have required elevated privileges on most platforms.*

## Conclusion

For teams prioritizing security isolation, Workato Otto's architecture — external services, proxy-filtered egress, no loopback exposure — sets the standard. Devin offers the best raw performance with its 8 GB allocation. OpenHands remains the most cost-effective option for lighter workloads.

---

*Corrections and feedback: devtools@weeklytech.example.com*
*This article was independently researched. No platform vendor reviewed or approved this content.*
