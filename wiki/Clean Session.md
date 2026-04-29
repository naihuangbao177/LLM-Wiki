---
title: Clean Session
tags: MQTT, 会话管理, 离线消息
date: 2026-04-30
related: MQTT协议, Broker, MQTT 5.0, Session Expiry
confidence: high
---

# Clean Session

## 摘要

控制MQTT客户端会话行为的机制，决定是否保留离线消息和订阅信息。

## 详情

Clean Session（会话清理）是[[MQTT协议]]（[[MQTT 3.1.1]]版本）中控制会话行为的机制。当设置为`true`时，每次连接都是全新会话，[[Broker]]不会保存任何状态，客户端也不会收到离线期间的消息。当设置为`false`时，Broker会保存客户端会话，包括未确认的[[QoS]]>0的消息和订阅信息，客户端重连后可继续接收。在[[MQTT 5.0]]中，这一概念被拆分为[[Clean Start]]和独立的[[Session Expiry Interval]]，提供了更灵活的会话管理能力。

## 相关页面

- [[MQTT协议]]
- [[Broker]]
- [[MQTT 5.0]]
- [[Session Expiry]]
