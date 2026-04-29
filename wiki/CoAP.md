---
title: CoAP
tags: 通信协议, 应用层, 受限设备
date: 2026-04-30
related: 物联网安全, MQTT, TLS/DTLS, 资源受限, 6LoWPAN
confidence: high
---

# CoAP

## 摘要

CoAP是一种基于UDP的轻量级应用层协议，专为资源受限的物联网设备设计，可集成DTLS加密。

## 详情

**CoAP**（受限应用协议）是专为[[资源受限]]的[[物联网设备]]设计的[[应用层协议]]。

特点：
- 基于UDP，开销更小
- 采用RESTful架构，类似HTTP
- 专为[[6LoWPAN]]等受限网络优化

安全机制：
- 可集成[[DTLS]]进行加密传输
- 支持[[身份认证]]

CoAP与[[MQTT]]是物联网两大主流[[应用层协议]]，分别适用于不同场景。

## 相关页面

- [[物联网安全]]
- [[MQTT]]
- [[TLS/DTLS]]
- [[资源受限]]
- [[6LoWPAN]]
