---
title: QoS
tags: MQTT, 服务质量, 可靠性, 消息传递
date: 2026-04-30
related: MQTT协议, Publisher, Broker, Subscriber
confidence: high
---

# QoS

## 摘要

MQTT协议中定义的消息服务质量等级，共分3级，用于保障消息在不同网络条件下的可达性。

## 详情

QoS（Quality of Service，服务质量）是[[MQTT协议]]中确保消息可靠传递的关键机制，共分三个等级：
- **QoS 0 (At most once)**：最多一次，可能丢失，适用于传感器上报、日志等场景。
- **QoS 1 (At least once)**：至少一次，可能重复，适用于控制指令、告警等场景。
- **QoS 2 (Exactly once)**：恰好一次，不丢不重，适用于金融交易、计费等场景。

QoS是[[Publisher]]与[[Broker]]之间、Broker与[[Subscriber]]之间分别协商的，最终可靠性取两者中较低者。QoS的实现涉及[[PUBLISH]]、[[PUBACK]]、[[PUBREC]]、[[PUBREL]]、[[PUBCOMP]]等报文类型。

## 相关页面

- [[MQTT协议]]
- [[Publisher]]
- [[Broker]]
- [[Subscriber]]
