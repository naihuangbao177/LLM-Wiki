---
title: Retained Message
tags: MQTT, 保留消息, 状态同步
date: 2026-04-30
related: MQTT协议, Topic, Broker, Last Will and Testament
confidence: high
---

# Retained Message

## 摘要

Broker为每个Topic保存的最后一条带retain=1的消息，新订阅者立即收到该消息。

## 详情

Retained Message（保留消息）是[[MQTT协议]]的一个特性。当[[Publisher]]发布消息时设置`retain=1`，[[Broker]]会为每个[[Topic]]保存最后一条这样的消息。当新的[[Subscriber]]订阅该Topic时，会立即收到这条保留消息，即使原发布者已经离线。这一机制常用于获取设备最新状态，例如查询开关当前是开还是关。保留消息与[[Last Will and Testament]]不同，后者是在客户端异常断开时自动发布的。

## 相关页面

- [[MQTT协议]]
- [[Topic]]
- [[Broker]]
- [[Last Will and Testament]]
