---
title: MQTT协议
tags: 物联网, 通信协议, 发布/订阅, 轻量级
date: 2026-04-30
related: 物联网, 发布/订阅模式, QoS, Broker, Topic
confidence: high
---

# MQTT协议

## 摘要

一种轻量级、基于发布/订阅模式的物联网通信协议，专为低带宽、高延迟、不可靠网络环境设计，已成为IoT领域事实标准。

## 详情

MQTT（Message Queuing Telemetry Transport）是[[物联网]]（IoT）领域的核心通信协议，由[[IBM]]和[[Arcom]]（现[[Eurotech]]）于1999年开发。其核心设计理念包括轻量级（协议头最小仅2字节）、低功耗（支持长连接+心跳机制）、可靠传输（提供3级[[QoS]]）以及解耦架构（通过主题匹配实现发布者与订阅者解耦）。该协议于2016年成为[[OASIS]]开放标准，2019年被[[ISO/IEC 20922]]正式采纳。MQTT采用[[客户端]]-[[Broker]]架构，支持[[Topic]]（主题）的层级结构和通配符订阅，并提供了[[QoS]]、[[Retained Message]]、[[Last Will and Testament]]等核心机制。目前主流版本为[[MQTT 5.0]]，相比[[MQTT 3.1.1]]增加了[[Reason Codes]]、[[User Properties]]、[[Session Expiry]]等新特性。

## 相关页面

- [[物联网]]
- [[发布/订阅模式]]
- [[QoS]]
- [[Broker]]
- [[Topic]]
