---
title: Broker
tags: MQTT, 代理服务器, 消息路由, 服务器
date: 2026-04-30
related: MQTT协议, Publisher, Subscriber, Topic, EMQX
confidence: high
---

# Broker

## 摘要

MQTT架构中的核心枢纽，负责接收、路由和转发消息，并管理客户端连接、会话、认证和授权。

## 详情

Broker（代理服务器）是[[MQTT协议]]架构中的核心组件，位于[[Publisher]]和[[Subscriber]]之间，负责接收来自[[客户端]]的发布消息，并根据[[Topic]]将消息路由给所有订阅该主题的客户端。Broker还负责管理客户端连接、[[Clean Session]]、[[Last Will and Testament]]、[[Retained Message]]以及安全认证授权。主流Broker实现包括[[EMQX]]、[[Mosquitto]]、[[HiveMQ]]、[[VerneMQ]]和[[AWS IoT Core]]。其中，[[EMQX]]是当前最流行的开源企业级Broker，支持[[MQTT 5.0]]、集群和高可用部署。

## 相关页面

- [[MQTT协议]]
- [[Publisher]]
- [[Subscriber]]
- [[Topic]]
- [[EMQX]]
