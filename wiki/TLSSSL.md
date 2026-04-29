---
title: TLS/SSL
tags: 安全, 加密, 传输层
date: 2026-04-30
related: MQTT协议, 安全, 客户端证书, OAuth 2.0
confidence: high
---

# TLS/SSL

## 摘要

用于保护MQTT通信安全的传输层加密协议，公网部署必须启用。

## 详情

TLS/SSL（Transport Layer Security / Secure Sockets Layer）是[[MQTT协议]]在传输层的安全机制。MQTT支持通过TLS/SSL加密通信（端口8883），以及[[WebSocket over TLS]]（wss://）。公网部署[[MQTT]] [[Broker]]时，必须启用TLS，否则密码和数据将以明文传输。TLS可配合[[客户端证书]]实现双向认证，是[[物联网]]安全的基础保障。

## 相关页面

- [[MQTT协议]]
- [[安全]]
- [[客户端证书]]
- [[OAuth 2.0]]
