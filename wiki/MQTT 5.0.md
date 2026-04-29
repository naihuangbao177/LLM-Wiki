---
title: MQTT 5.0
tags: MQTT, 协议版本, 新特性
date: 2026-04-30
related: MQTT协议, MQTT 3.1.1, Broker, Session Expiry
confidence: high
---

# MQTT 5.0

## 摘要

MQTT协议的最新主要版本，引入了Reason Codes、User Properties、Session Expiry等多项增强功能。

## 详情

MQTT 5.0是[[MQTT协议]]的最新主要版本，相比[[MQTT 3.1.1]]引入了多项重要新特性：
- **[[Reason Codes]]**：提供更详细的错误码
- **[[User Properties]]**：支持自定义键值对元数据
- **[[Session Expiry]]**：会话可设置过期时间
- **[[Message Expiry]]**：消息可设置TTL
- **[[Shared Subscriptions]]**：实现负载均衡
- **[[Enhanced Authentication]]**：支持SASL、OAuth 2.0等
- **[[Flow Control]]**：通过Receive Maximum防止客户端被压垮

截至2025年，主流[[Broker]]均支持MQTT 5.0，它已从'传感器协议'演进为通用异步消息总线。

## 相关页面

- [[MQTT协议]]
- [[MQTT 3.1.1]]
- [[Broker]]
- [[Session Expiry]]
