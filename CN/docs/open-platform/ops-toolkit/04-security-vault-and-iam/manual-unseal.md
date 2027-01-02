---
title: 手动解封共享 Vault 集群节点
description: Vault 解封属于操作员任务，有意保留在 GitHub Actions 之外。IaC 流水线可编排主机与网络，但绝不得读取或接收 Vault root token 或解封分片。
entity: open-platform
doc_type: reference
lang: zh
status: published
tags:
  - open-platform
  - vault
  - security
---

# 手动解封共享 Vault 集群节点

Vault 解封属于操作员任务，有意保留在 GitHub Actions 之外。IaC 流水线可编排主机与网络，但绝不得读取或接收 Vault root token 或解封分片。请勿在计划加入现有 Raft 集群的节点上执行 `vault operator init`。

## 操作员连通性

通过经批准的私有操作员路径（PROD XConnect 网络、云 IAP/SSM 控制台，或经批准私有路由上的 SSH）在每台主机的 shell 中运行辅助脚本。将 [`vault-unseal-local.sh`](../../scripts/vault/vault-unseal-local.sh) 以属主 `root`、权限 `0700` 安装。请通过同一私有路径传输；不要在主机上留下全局可读的副本。

对于可通过 SSH 访问的节点，通用传输模式如下：

```bash
export VAULT_NODE='vault-prod-0'
export SSH_TARGET='<operator-user>@<private-address-or-xconnect-name>'

scp scripts/vault/vault-unseal-local.sh "$SSH_TARGET:/tmp/vault-unseal-local.sh"
ssh "$SSH_TARGET" \
  'sudo install -o root -g root -m 0700 /tmp/vault-unseal-local.sh /usr/local/sbin/vault-unseal-local && rm -f /tmp/vault-unseal-local.sh'
```

若 SSH 不是经批准的访问路径，请改用云厂商的私有控制台/传输机制。不要仅为了安装此辅助脚本而开启公网 SSH。

## 节点网络

`vault-prod-0` 承载共享 XConnect Gateway。`vault-prod-1` 与 `vault-prod-2` 是 XConnect One 成员；它们可通过 NAT 出口或自身公网 IP 访问 Gateway。唯一的公网入站端口是供 Caddy TLS 入口 `vault.svc.plus` 使用的 TCP 443。Vault 8200、SSH、监控以及独立的 XConnect 端口均保持私有。XConnect 必须共享经批准的 443 入口，或使用出站隧道连接至经批准的中继。成员的公网 IP 本身不受信任。若 Gateway 位于 NAT 之后且没有可达的 443 入口或出站中继/会合点，成员将无法连接它。

## 解封步骤

确认节点已加入预期的 Raft 集群后，在该节点上运行：

```bash
sudo /usr/local/sbin/vault-unseal-local
```

在隐藏提示符下输入一个经授权的分片。使用独立保管的其他分片重复输入，直到该节点报告 `sealed=false` 且进度达到阈值。然后连接下一台节点重复操作；解封状态是按节点独立的。该辅助脚本仅连接 `127.0.0.1:8200`，以无回显方式读取单个分片，直接发送至该节点的 `/v1/sys/unseal`，且不会持久化。它不接受 root token、不读取密钥文件，也不初始化集群。

绝不要将分片拼接到变量/文件中或作为命令行参数传递。不要将其存储为 GitHub Actions secret 或 variable。

在迁移 `vault.svc.plus` 或退役任何旧 peer 之前，请验证所有预期 Raft peer、仲裁状态、监控、备份、恢复就绪度以及 TLS 客户端认证。
