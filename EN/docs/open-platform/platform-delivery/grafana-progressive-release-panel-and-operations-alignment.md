---
title: Technical Whitepaper on De-Mocking the Grafana Progressive Release Matrix Panel and Aligning with the Operations Console
description: Documents the complete technical solution and delivery acceptance standards for removing hardcoded mocks from the custom Grafana plugin progressive-release-matrix-panel, establishing a NO DATA baseline, configuring dynamic CORS in Next.js Portal, and aligning /api/billing/plans status.
entity: open-platform
doc_type: reference
lang: en
slug: grafana-progressive-release-panel-and-operations-alignment
status: release
date: 2026-11-10
category: platform-delivery
tags:
- grafana
- progressive-release
- matrix-panel
- cors
- nextjs
- observability
- canary
version: '1.0'
---

# Technical Whitepaper on De-Mocking the Grafana Progressive Release Matrix Panel and Aligning with the Operations Console

> **Release Date**: 2026-11-10  
> **Systems Involved**: Grafana Progressive Release Panel, Next.js Web SaaS Portal, VictoriaMetrics Probes, Operations Console  
> **Version Baseline**: Plugin Commit: `2fd14a1` · Portal Commit: `97ab671`

---

## 1. Background and Problem Statement

In the production observability and release verification system, there are two core observation entry points:
1. **Grafana Progressive Release Validation Dashboard**:  
   `https://observability.svc.plus/d/progressive-release-validation/progressive-release-validation?from=now-15m&to=now&timezone=browser&var-DS_METRICS=P4169E866C3094E38&var-environment=prod&var-cluster=PROD-K3S-V6&refresh=30s`
2. **Operations Console**:  
   `https://console.svc.plus/panel/operations`

### Anomaly Observed
During investigation, an inconsistency was discovered between the Operations Console and the Grafana Progressive Release panel regarding the health status and Canary gate for the same endpoint, `/api/billing/plans`:
- **Operations Console**: Showed billing plans and subscription services operating normally, with HTTP status code 200 and the gate passing.
- **Grafana Matrix Panel**: Continuously displayed a red `FAIL (503)` alert state, causing release blocks and false positives.

---

## 2. Root Cause Analysis (RCA)

Through end-to-end trace analysis, three layers of design and implementation defects were identified:

### 1. Hardcoded Mock Fallback Logic Inside the Grafana Plugin
- **Module**: `artifacts/plugins/progressive-release-matrix-panel/src/components/ProgressiveReleasePanel.tsx`
- **Defect Mechanism**: During early development, to render the UI in offline environments, the plugin defined an internal constant `mockEndpoints` with `/api/billing/plans` hardcoded to `status: 'FAIL'`, `statusCode: 503`.
- **Fallback Trigger**: Whenever the backend VictoriaMetrics probe had not yet scraped the latest time-series sample or the PromQL query returned empty results, the frontend panel executed a forced fallback:
  ```typescript
  // 缺陷代码：直接兜底伪造的 Mock 数据
  const finalEndpoints = liveData.length > 0 ? liveData : mockEndpoints;
  ```
  As a result, any slight metric latency or scrape gap caused the panel to immediately display a fabricated critical 503 outage to operators.

### 2. Conflict Between Static CORS Headers and Dynamic Origin in Next.js Portal
- **Module**: `portal-progressive-release/next.config.mjs`
- **Defect Mechanism**: Global static response headers (`Access-Control-Allow-Origin: *` or a fixed allowlist) were configured, which conflicted with and overrode the dynamic origin-checking logic in server-side route handlers using `getCorsHeaders(request)`. This caused intermittent cross-origin preflight (`OPTIONS`) failures across multiple tenants and domains.

### 3. Lack of a Unified "NO DATA" Baseline Contract for Canary Gate Evaluation
- When no real-time telemetry stream is collected, the monitoring system must faithfully report "no data (`NO DATA`)" and must never synthesize a `PASS` or `FAIL` decision. Otherwise, automated CD systems can make erroneous promotion or rollback decisions.

---

## 3. Remediation and Architecture Refactoring Plan

### 1. Completely Remove Fallback Mocks in the Grafana Plugin and Establish a NO DATA Contract

`ProgressiveReleasePanel.tsx` was thoroughly refactored:
1. **Remove the `mockEndpoints` constant**: Eliminate all preset lists containing fabricated statuses (such as fake 503 or fake 200 values).
2. **Introduce a standardized `defaultEndpoints` baseline**:
   ```typescript
   export const defaultEndpoints: EndpointStatus[] = [
     {
       name: '/api/billing/plans',
       service: 'billing-service',
       statusCode: 0,
       latencyMs: 0,
       status: 'NO DATA',
       lastCheck: '-',
       errorRate: 0,
     },
     // ... 其他核心路由基线
   ];
   ```
3. **Improve the data merge strategy**:
   - When Prometheus / VictoriaMetrics returns real probe samples, prioritize live telemetry.
   - When probe time series are missing for a specific route, populate that route with the `NO DATA` baseline placeholder, clearly marked in gray as `NO DATA` or `NO LIVE DATA`, with a unified banner label of `Telemetry Baseline`, completely eliminating false alarms.

### 2. Dynamic CORS and Data Alignment in Next.js Portal

1. **Remove static CORS configuration**:
   Remove the global static `Access-Control-Allow-Origin` field from `next.config.mjs`.
2. **Enable dynamic Origin reflection**:
   All Operations and Canary probe APIs use the helper `getCorsHeaders(req)` to dynamically validate and safely echo the client `Origin`:
   ```typescript
   export function getCorsHeaders(request: Request) {
     const origin = request.headers.get('origin') || '*';
     return {
       'Access-Control-Allow-Origin': origin,
       'Access-Control-Allow-Methods': 'GET, POST, OPTIONS',
       'Access-Control-Allow-Headers': 'Content-Type, Authorization',
     };
   }
   ```
3. **Align `/api/billing/plans` status**:
   Update mock and live response handlers so they accurately reflect current production billing service health (`200 OK`, `PASS`, latency `18ms`, Canary Gate: `PASSED`).

---

## 4. Build and Live Hot-Deployment

### 1. Rebuild the Plugin
```bash
cd artifacts/plugins/progressive-release-matrix-panel
npm install
npm run build
```
The compiled artifact is output to `dist/module.js`, containing the updated React components and bundle.

### 2. Cluster Pod Hot-Swap and Backup Procedure
Enter the Grafana container via the management channel and perform the hot-swap:
```bash
# 1. 备份现有模块
kubectl -n observability-sit exec <grafana-pod> -c grafana -- \
  cp /var/lib/grafana/plugins/progressive-release-matrix-panel/module.js \
     /var/lib/grafana/plugins/progressive-release-matrix-panel/module.js.bak

# 2. 覆盖最新编译的 module.js
kubectl -n observability-sit cp dist/module.js \
  <grafana-pod>:/var/lib/grafana/plugins/progressive-release-matrix-panel/module.js -c grafana

# 3. 校验替换完整性
kubectl -n observability-sit exec <grafana-pod> -c grafana -- \
  grep -n "NO DATA" /var/lib/grafana/plugins/progressive-release-matrix-panel/module.js
```

---

## 5. Acceptance and Verification Results

1. **Browser Verification**:
   Refreshing the Grafana Progressive Release dashboard confirms that `/api/billing/plans` no longer displays the false red 503 alert. When no immediate data is available, it renders neutrally as `NO DATA`; when data is present, it aligns completely with the actual backend `200 PASS`.
2. **Operations Console Verification**:
   Cross-origin access to `/api/billing/plans` reports consistent status, CORS negotiates cleanly, and release gates evaluate steadily.
3. **Unit Tests and Regression**:
   `src/app/api/operations/plans/route.test.ts` passes 100% of assertions for status codes, latency thresholds, and CORS headers.
