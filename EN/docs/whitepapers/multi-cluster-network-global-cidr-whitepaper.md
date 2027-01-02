---
title: Multi-Cluster Network Interconnect & Global CIDR Planning Architecture Whitepaper
description: 'Document status: Published (2026-11-14). Scope: All K3s cluster environments in ai-workspace-infra (PROD-K3S-V6, SIT-K3S-V6, UAT-K3S-V6), Ansible Playbook roles/vhosts/k3s-cluster-server, and GitOps...'
entity: open-platform
doc_type: whitepaper
lang: en
status: published
tags:
  - open-platform
  - networking
  - architecture
  - whitepaper
---

# Multi-Cluster Network Interconnect & Global CIDR Planning Architecture Whitepaper

> **Document Status**: Published (2026-11-14)  
> **Scope**: All K3s cluster environments in `ai-workspace-infra` (`PROD-K3S-V6`, `SIT-K3S-V6`, `UAT-K3S-V6`), Ansible Playbook `roles/vhosts/k3s-cluster-server`, and the GitOps declaration hierarchy.  
> **Related Standards**: [ADR-0001: Three GitOps Executor Classes and Single Configuration Owner](../open-platform/platform-delivery/adr-0001-gitops-executors-and-single-owner.md), [K3s Role Responsibilities and Dependencies](../open-platform/platform-delivery/k3s-role-responsibilities-and-dependencies.md), [PROD-K3S-V6 Modular Delivery & Feature Architecture Plan](../../../internal/ops/platform-delivery/clusters/prod-k3s-v6/PROD-K3S-V6-模块化交付与特性规划.md), [SIT-K3S-V6 Modular Delivery & Feature Lane Plan](../../../internal/ops/platform-delivery/clusters/sit-k3s-v6/SIT-K3S-V6-模块化交付与特性泳道规划.md)

---

## 1. Top-Level Design Principles for Global Multi-Cluster CIDRs

In production multi-cluster architectures, relying on NAT or secondary address translation (such as Globalnet) is always a suboptimal compromise that easily creates troubleshooting black holes and performance overhead. **Manually establishing a globally non-overlapping CIDR allocation standard on Day 0** is the prerequisite foundation for pure kernel-level Direct Routing or lossless tunnel forwarding — whether you adopt **Cilium ClusterMesh** or **Submariner**.

Partition the reserved private range `10.0.0.0/8` hierarchically so that **Pod networks, Service networks, Node host networks, and cross-cluster tunnel networks** remain fully orthogonal and non-overlapping across all four dimensions:

```text
10.0.0.0/8 Global Private Network Pool
├── 10.40.0.0/12  ─────────────────► Pod Network Master Pool (independent /16 per cluster)
│   ├── 10.42.0.0/16  [V5 Legacy]
│   ├── 10.52.0.0/16  [PROD-K3S-V6] (aligned with live cluster)
│   ├── 10.62.0.0/16  [SIT-K3S-V6]  (independent allocation)
│   └── 10.72.0.0/16  [UAT-K3S-V6]  (reserved for evolution)
│
├── 10.80.0.0/12  ─────────────────► Service Network Master Pool (independent /16 per cluster)
│   ├── 10.43.0.0/16  [V5 Legacy]
│   ├── 10.53.0.0/16  [PROD-K3S-V6] (aligned with live cluster)
│   ├── 10.63.0.0/16  [SIT-K3S-V6]  (independent allocation)
│   └── 10.73.0.0/16  [UAT-K3S-V6]  (reserved for evolution)
│
└── 10.254.0.0/16 ─────────────────► Cross-Cluster Point-to-Point Tunnels & Interconnect (/30)
    ├── 10.254.250.0/30 (PROD-V6 ◄─► V5 cross-generation tunnel)
    ├── 10.254.251.0/30 (PROD-V6 ◄─► SIT-V6 R&D interconnect)
    └── 10.254.252.0/30 (PROD-V6 ◄─► UAT-V6 staging interconnect)
```

---

## 2. Multi-Cluster CIDR Allocation Matrix

| Environment & Cluster Name | Unique Cluster Integer ID (`cluster_id`) | Planned Pod CIDR | Planned Service CIDR | CoreDNS Service IP | Interconnect Tunnel IP (Point-to-Point) | Applicable Interconnect Component |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **PROD-K3S-V6 (Production)** | **`6`** | **`10.52.0.0/16`** | **`10.53.0.0/16`** | `10.53.0.10` | `10.254.250.2/30` | Cilium / Submariner |
| **SIT-K3S-V6 (SIT)** | **`16`** | **`10.62.0.0/16`** | **`10.63.0.0/16`** | `10.63.0.10` | `10.254.251.2/30` | Cilium / Submariner |
| **UAT-K3S-V6 (Staging/UAT)** | **`26`** | **`10.72.0.0/16`** | **`10.73.0.0/16`** | `10.73.0.10` | `10.254.252.2/30` | Cilium / Submariner |
| **V5-Legacy (Historical)** | **`5`** | **`10.42.0.0/16`** | **`10.43.0.0/16`** | `10.43.0.10` | `10.254.250.1/30` | WireGuard (archived) |

> [!IMPORTANT]
> **Collision Prevention Rule**: If unspecified, K3s defaults to `10.42.0.0/16` (Pod) and `10.43.0.0/16` (Service). **In multi-cluster deployments, explicit declarations are mandatory; relying on defaults is strictly prohibited.**

---

## 3. Horizontal Comparison of Multi-Cluster Interconnect Options ("Lightweight + Multi-Cluster")

Centered on the core requirement of **"lightweight + multi-cluster interconnect"**, this section compares three mainstream industry options: **`Submariner` vs `Cilium ClusterMesh` vs `Kube-OVN (OVN-IC)`**.

> [!NOTE]
> **Technology Convergence Boundaries**:
> * Both **`Submariner`** and **`Cilium ClusterMesh`** are included as standardized optional backends in the Playbook to cover "ultra-lightweight, zero-intrusion" and "full-stack eBPF unified governance" scenarios respectively.
> * **Not considered**: K3s's built-in simple WireGuard / Tailscale options, which provide only host-level or static L3 tunnels without Kubernetes-native cross-cluster service discovery (MCS API) or automated cluster-level network policy governance.
> * **Excluded**: Heavyweight `Kube-OVN (OVN-IC)`, which conflicts with lightweight K3s and 2C4G edge node memory budgets.

### 3.1 Architecture Models of the Three Options

```mermaid
flowchart TD
    subgraph OptionA["Option A: Submariner (Sidecar Connector - Lightest & Decoupled)"]
        direction TB
        CNI_ANY["Decoupled Base: Retain any existing CNI (Flannel / Calico)<br/>Minimal intra-cluster overhead (~30-50 MiB)"]
        SUB_GW["Submariner Gateway Node<br/>(Dedicated lightweight WireGuard / IPsec tunnel)"]
        SUB_MCS["Service Discovery: Strictly follows official K8s MCS API (Lighthouse DNS)"]
        CNI_ANY --> SUB_GW --> SUB_MCS
    end

    subgraph OptionB["Option B: Cilium ClusterMesh (Unified Replacement - High-Perf eBPF)"]
        direction TB
        EBPF["Unified CNI: Kernel-level eBPF completely replaces Flannel<br/>No complex OVS userspace daemons (~180-300 MiB)"]
        MESH["ClusterMesh Control Plane (clustermesh-apiserver)<br/>+ native transparent WireGuard encryption"]
        CIL_SVC["Service Discovery: Global Services annotations + unified cross-cluster NetworkPolicy"]
        EBPF --> MESH --> CIL_SVC
    end

    subgraph OptionC["Option C: Kube-OVN + OVN-IC (Excluded: Heavy Enterprise SDN)"]
        direction TB
        OVS["Full resident OVS + OVN stack per node<br/>(ovs-vswitchd + ovn-controller uses 300MiB~1.5GiB+)"]
        IC_DB["Hard dependency on independent Central OVN-IC DB<br/>(IC-NB / IC-SB single point of failure, heavy control plane)"]
        OVN_LIM["Connects L3 Pod IPs only, not Services / DNS<br/>(requires layering Istio or another heavy Service Mesh)"]
        OVS --> IC_DB --> OVN_LIM
    end
```

### 3.2 Submariner vs Cilium ClusterMesh vs Kube-OVN (OVN-IC) Matrix

| Evaluation Dimension | Submariner (Option A) | Cilium ClusterMesh (Option B) | Kube-OVN (OVN-IC) (Option C) | Architectural Impact & Decision |
| :--- | :--- | :--- | :--- | :--- |
| **Design Positioning** | **Sidecar-style cross-cluster network interconnect** | **Full-featured eBPF CNI + multi-cluster Service Mesh** | **Heavyweight enterprise virtualization SDN (Open vSwitch + OVN)** | Submariner suits non-disruptive interconnect for existing lightweight clusters; Cilium suits full-stack eBPF evolution; Kube-OVN suits hyperscale private cloud / OpenStack hybrids. |
| **Lightweight?** | **Ultra-lightweight** | **Light to Medium** | **Heavyweight** | On 2C4G edge and single-node environments, Kube-OVN can directly exhaust memory. |
| **Base CNI Intrusion** | **Zero intrusion** (retains K3s built-in Flannel) | **High** (disables Flannel; Cilium takes full ownership) | **Very high** (replaces CNI and loads kernel `openvswitch` module) | Submariner provides the best fault-domain isolation; cross-cluster issues never impact intra-cluster networking. |
| **Memory Overhead per Node** | **< 60 MiB** (Route Agent ~30 MiB, Gateway ~60 MiB) | **180 ~ 300 MiB** (`cilium-agent` + `clustermesh-apiserver`) | **300 MiB ~ 1.5 GiB+ / node** (grows with OpenFlow table size) | Each OVS flow consumes 1–2 KB; frequent Pod churn can easily trigger OOMKilled on 2C4G nodes with Kube-OVN. |
| **Control Plane Dependency** | Lightweight Broker (a few K8s CRDs; can reuse any cluster) | `clustermesh-apiserver` per cluster (embedded lightweight etcd) | **Requires dedicated `ovn-central` + global central `OVN-IC DB`** | Kube-OVN's central OVN-IC DB (3-node Raft for HA) introduces a cross-cluster SPOF. |
| **Forwarding Performance & Latency** | **Very high** (node to local Gateway over kernel WireGuard tunnel) | **Extreme** (kernel eBPF fast-path bypassing iptables/conntrack) | **Moderate** (relies on `ovs-vswitchd` flow matching and Geneve encapsulation) | Across public internet / multi-cloud links, physical latency dominates; both Submariner and Cilium perform excellently. |
| **Cross-Cluster Service Discovery** | **Native official K8s MCS API** (Lighthouse DNS `*.svc.clusterset.local`) | **Native Cilium Global Services** (`service.cilium.io/global: "true"`) | **Not supported** (L3 Pod IP only, no cross-cluster Service or DNS) | Kube-OVN officially does not bridge cross-cluster Services/DNS; discovery requires adding Istio or similar. |
| **Overlapping CIDR Handling** | **Built-in Globalnet** (though production still mandates non-overlapping planning) | Requires strict non-overlapping CIDRs (zero overhead after planning) | Automatic interconnect requires strict non-overlapping CIDRs | With the global non-overlapping CIDRs in Sections 1 and 2, both Submariner and Cilium run in zero-NAT lossless mode. |
| **Cross-Cluster Security Policy** | Relies on local cluster NetworkPolicy | **Unified cross-cluster CiliumNetworkPolicy** + Hubble observability | No cross-cluster NetworkPolicy sync | Cilium offers the most complete cross-cluster zero-trust micro-segmentation and eBPF traffic observability. |
| **Encrypted Transport** | **Built-in WireGuard** / IPsec (Libreswan) | **Native eBPF-driven transparent WireGuard** / IPsec | Plaintext Geneve tunnel by default (external IPsec required) | Both Submariner and Cilium offer turnkey WireGuard encryption out of the box. |
| **2C4G Fit** | **Excellent** | **Good (budget eBPF memory headroom)** | **Poor (high OOM crash risk)** | Current single-node 2C4G PROD/SIT clusters favor Submariner first, or Cilium after headroom evaluation. |
| **Platform Decision** | ✅ **Included as optional Playbook backend (lightweight default pick)** | ✅ **Included as optional Playbook backend (high-perf eBPF pick)** | ❌ **Excluded (unsuitable for lightweight K3s & 2C4G nodes)** | Playbook `k3s-cluster-server` supports both Submariner and Cilium ClusterMesh as optional assemblies. |

### 3.3 Deep Dive into Kube-OVN (OVN-IC) Architecture & Trade-Offs

To document the architectural rationale clearly, the mechanics and exclusion reasons for **OVN-IC (OVN Inter-Connection)** in Kube-OVN are recorded below:

```mermaid
flowchart TB
    subgraph ClusterA["Cluster A (Local Kube-OVN)"]
        PA["Pod Workloads"] --> SA["Local Virtual Switch / Router"]
        SA --> GWA["Cluster A Gateway Node"]
        CTRL_A["ovn-ic-controller (A)"]
    end

    subgraph ClusterB["Cluster B (Local Kube-OVN)"]
        PB["Pod Workloads"] --> SB["Local Virtual Switch / Router"]
        SB --> GWB["Cluster B Gateway Node"]
        CTRL_B["ovn-ic-controller (B)"]
    end

    subgraph Central_DB["Global Central Control DB (Central OVN-IC DB)"]
        IC_NB["IC-Northbound DB (Topology & Transit Switch declarations)"]
        IC_SB["IC-Southbound DB (Dynamic global logical flow distribution)"]
    end

    CTRL_A <-->|"Sync local routes / pull global endpoints"| Central_DB
    CTRL_B <-->|"Sync local routes / pull global endpoints"| Central_DB
    GWA <===>|"Geneve encapsulation tunnel (L3 Pod direct only)"| GWB
```

1. **Core Strengths of OVN-IC (Targeted at Large Datacenters)**:
   - **Native Pod-to-Pod L3 direct reachability**: Cross-cluster containers communicate via real Pod IPs encapsulated in Geneve tunnels over the underlay network.
   - **ECMP (Equal-Cost Multi-Path routing)**: Supports multiple Transit Switches (`TS_NUM`) for multi-path load balancing and failover across multiple gateway nodes.
   - **Unified OpenStack + K8s SDN**: Places OpenStack VMs and Kubernetes containers in a single global virtual switching fabric with static IPs, QoS throttling, and EIP/NAT gateways.
2. **Four Fatal Bottlenecks for Lightweight K3s Multi-Cluster**:
   - **Bridges Pod IPs only, not Services or DNS**: OVN-IC solves only L3 Pod IP routing, leaving cross-cluster Service bridging and internal DNS unaddressed; service calls require layering Istio or another heavy Service Mesh.
   - **Centralized single point of failure (SPOF)**: Requires deploying an independent global `Central OVN-IC DB` (`IC-NB` and `IC-SB`) reachable by all clusters (3-node Raft for HA), undermining the autonomy of edge and standalone clusters.
   - **Excessive per-node resource consumption**: Every node must run `ovs-vswitchd`, `ovsdb-server`, and `ovn-controller`, consuming 150–400 MiB at idle and spiking past 1 GiB during flow recomputation or Pod churn — incompatible with compact 2C4G nodes.
   - **No native transparent WireGuard encryption**: Defaults to plaintext Geneve tunnels, requiring external underlay IPsec for public internet interconnects.

---

## 4. Engineering Guardrails & Dual Optional Support in Playbook (`roles/vhosts/k3s-cluster-server`)

To prevent accidental CIDR collisions when provisioning new nodes and to support both **Submariner** and **Cilium ClusterMesh** at the bootstrap layer, the following standardized design is implemented in `playbooks/roles/vhosts/k3s-cluster-server`.

### 4.1 Bind CIDR Variables Explicitly in Environment Inventory

In `inventories/prod/group_vars/all.yml` or `host_vars/prod-k3s-v6.yml`:

```yaml
# Mandatory explicit lock for production node
k3s_platform_cluster_cidr: "10.52.0.0/16"
k3s_platform_service_cidr: "10.53.0.0/16"
k3s_platform_cluster_dns: "10.53.0.10"

# Multi-cluster identifiers
cilium_cluster_id: 6
submariner_cluster_id: "prod-k3s-v6"
```

In `inventories/sit/host_vars/sit-k3s-v6.yml`:

```yaml
# Mandatory explicit lock for SIT node
k3s_platform_cluster_cidr: "10.62.0.0/16"
k3s_platform_service_cidr: "10.63.0.0/16"
k3s_platform_cluster_dns: "10.63.0.10"

# Multi-cluster identifiers
cilium_cluster_id: 16
submariner_cluster_id: "sit-k3s-v6"
```

### 4.2 Inject CIDR Mutual-Exclusion Guardrails in `k3s-cluster-server/tasks/preflight.yml`

Run strict syntactic and logical checks before installation to prevent overlapping defaults:

```yaml
- name: Verify cluster CIDRs are explicitly and safely planned
  ansible.builtin.assert:
    that:
      - k3s_platform_cluster_cidr is defined
      - k3s_platform_service_cidr is defined
      - k3s_platform_cluster_dns is defined
      # Prevent accidental use of K3s default 10.42.0.0/16 (avoid colliding with legacy env)
      - k3s_platform_cluster_cidr != '10.42.0.0/16' or inventory_hostname == 'legacy-v5'
      # Prevent Pod CIDR and Service CIDR self-collision
      - k3s_platform_cluster_cidr != k3s_platform_service_cidr
      # Verify Cluster DNS IP falls within the Service CIDR
      - k3s_platform_cluster_dns | ansible.utils.ipaddr(k3s_platform_service_cidr)
    fail_msg: >-
      [CRITICAL] Network CIDR planning failure! You must explicitly specify non-overlapping
      k3s_platform_cluster_cidr and k3s_platform_service_cidr. Do not rely on default 10.42.0.0/16.
```

### 4.3 Unified Variable Abstraction (`defaults/main.yml`)

Decouple the **base CNI** and **multi-cluster interconnect plugin** into orthogonal optional toggles:

```yaml
# ==============================================================================
# 1. Base CNI selection: 'flannel' (default, lightweight & stable) or 'cilium' (kernel eBPF)
# ==============================================================================
k3s_platform_cni: "flannel"

# ==============================================================================
# 2. Multi-cluster interconnect plugin: 'none' (default) | 'submariner' | 'cilium-clustermesh'
# ==============================================================================
k3s_platform_multicluster_provider: "none"

# -------------------------------------------------------------
# Option A: Submariner-specific configuration (pairs with Flannel underneath)
# -------------------------------------------------------------
submariner_version: "v0.19.0"
submariner_cluster_id: "{{ k3s_platform_cluster_name | default('prod-k3s-v6') }}"
submariner_cable_driver: "wireguard"       # Tunnel driver: wireguard (recommended) or libreswan (ipsec)
submariner_nat_traversal: true             # Enable public-internet NAT traversal
submariner_enable_globalnet: false         # Overlaps avoided via manual CIDR plan; disable Globalnet to drop NAT overhead
submariner_enable_lighthouse: true         # Enable official Kubernetes MCS API cross-cluster DNS discovery
submariner_broker_role: "member"           # 'broker' (host registry broker) or 'member' (join remote broker)
submariner_broker_info_path: "/opt/rancher/k3s/submariner-broker-info.subm"

# -------------------------------------------------------------
# Option B: Cilium & ClusterMesh configuration (requires k3s_platform_cni == 'cilium')
# -------------------------------------------------------------
cilium_version: "1.16.3"
cilium_cluster_id: 6                       # Unique integer ID per cluster: 1~255
cilium_cluster_name: "{{ k3s_platform_cluster_name | default('prod-k3s-v6') }}"
cilium_encryption_type: "wireguard"        # Link encryption: wireguard / none
cilium_kube_proxy_replacement: true        # Replace kube-proxy with eBPF
cilium_clustermesh_enabled: false          # Enable ClusterMesh API Server
cilium_clustermesh_apiserver_service_type: "NodePort" # Expose via NodePort on single-node clusters
```

### 4.4 Dynamic K3s Bootstrap Template Rendering (`templates/k3s-config.yaml.j2`)

When Cilium is enabled, K3s must disable its bundled Flannel and default network policy controller prior to initialization:

```jinja2
write-kubeconfig-mode: "{{ k3s_platform_write_kubeconfig_mode }}"
node-name: "{{ k3s_platform_node_name }}"
cluster-cidr: "{{ k3s_platform_cluster_cidr }}"
service-cidr: "{{ k3s_platform_service_cidr }}"
cluster-dns: "{{ k3s_platform_cluster_dns }}"
data-dir: "{{ k3s_platform_install_dir }}"
{% if k3s_platform_local_storage_path | length > 0 %}
default-local-storage-path: "{{ k3s_platform_local_storage_path }}"
{% endif %}
cluster-init: true
disable:
{% for component in k3s_platform_disable_components %}
  - "{{ component }}"
{% endfor %}

{# --- Conditional branch for Cilium taking full CNI ownership --- #}
{% if k3s_platform_cni == 'cilium' %}
flannel-backend: none
disable-network-policy: true
{% endif %}

{% if k3s_platform_kube_apiserver_args | default([]) | length > 0 %}
kube-apiserver-arg:
{% for arg in k3s_platform_kube_apiserver_args %}
  - "{{ arg }}"
{% endfor %}
{% endif %}
{% if k3s_platform_tls_sans | length > 0 %}
tls-san:
{% for san in k3s_platform_tls_sans %}
  - "{{ san }}"
{% endfor %}
{% endif %}
```

### 4.5 Task Execution Pipeline (`tasks/main.yml`)

```yaml
- name: Validate control-plane prerequisites without changing the host
  ansible.builtin.import_tasks: preflight.yml

- name: Initialize the K3s control plane
  ansible.builtin.import_tasks: bootstrap.yml

# -------------------------------------------------------------
# Option B branch: Install Cilium CNI with optional ClusterMesh
# -------------------------------------------------------------
- name: Deploy and reconcile Cilium CNI (with optional ClusterMesh)
  ansible.builtin.import_tasks: cni_cilium.yml
  when: k3s_platform_cni == 'cilium'

# -------------------------------------------------------------
# Option A branch: Attach Submariner multi-cluster connector
# -------------------------------------------------------------
- name: Deploy Submariner Multi-Cluster Connector
  ansible.builtin.import_tasks: multicluster_submariner.yml
  when: k3s_platform_multicluster_provider == 'submariner'
```

---

## 5. Core Benefits Unlocked by This Plan

1. **Both Cilium and Submariner run in the lightest, zero-loss Native Routing / Direct Encapsulation mode**:
   - No need to enable Submariner Globalnet translation (eliminating per-cluster maintenance of complex `iptables` / `ipset` mapping rules).
   - Cilium ClusterMesh performs cross-cluster routing and global transparent WireGuard encryption directly via eBPF with zero NAT overhead.
2. **Superior auditability and observability**:
   - A source IP in `10.52.x.x` immediately identifies **PROD traffic**;
   - A source IP in `10.62.x.x` immediately identifies **SIT traffic**;
   - A source IP in `10.72.x.x` immediately identifies **UAT traffic**;
   - Whether viewed in Grafana dashboards, Hubble traffic topology graphs, or kernel packet captures, cross-cluster flow directions and environment ownership are instantly clear.
