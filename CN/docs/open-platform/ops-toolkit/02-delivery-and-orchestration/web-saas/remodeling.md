---
title: 将 Web SaaS 部署统一为 Docker Compose 与 Helm Chart
description: 本文概述通过合并分散的 Ansible 驱动部署来简化 Web SaaS 领域部署的步骤与架构。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - gitops
---

# 将 Web SaaS 部署统一为 Docker Compose 与 Helm Chart

本文概述如何通过将分散的 Ansible 驱动部署（PostgreSQL、Stunnel、Accounts、Billing、Console、Caddy）合并为统一产物、为 billing 服务添加 Dockerfile，以及准备黄金镜像 Packer 模板，来简化 Web SaaS 领域的部署。

## 拟议变更

### 1. Docker Compose（单节点）
在 `playbooks/roles/vhosts/docker-compose/web-saas` 中创建了统一的 `docker-compose.yml`。

**服务列表：**
- `postgres`：PostgreSQL 17 数据库。
- `stunnel-server`：安全封装 PostgreSQL 端口。
- `stunnel-client`：连接至 `stunnel-server` 并将端口本地暴露给其他容器。
- `accounts`：Accounts 服务。
- `billing`：Billing 服务。
- `console`：前端控制台仪表盘。
- `caddy`：容器化反向代理，服务于 `accounts`、`billing` 与 `console`。

### 2. Billing 服务 Dockerfile
为 `billing-service` 创建了 `Dockerfile`，采用多阶段 Go 构建将其从 systemd 二进制文件迁移为容器化应用。

### 3. Helm Chart（Kubernetes）
在 `artifacts/oci/charts/web-saas` 中创建了包含子 chart 的统一 Helm Chart。

- **主 Chart**：`web-saas`
- **子 Chart**：`postgresql`、`stunnel`、`accounts`、`billing`、`console`、`caddy`。

### 4. Packer 黄金镜像
在 `artifacts/packer/` 中创建了基于 Debian 13 与 Ubuntu 26.04 的三份黄金镜像 Packer 配置，支持 Docker 与 K3s/K8s 节点组合。

## 验证计划
### 自动化测试
应执行以下命令校验语法：
- `docker compose config`
- `helm lint`
- `packer validate`
