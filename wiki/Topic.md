---
title: Topic
tags: MQTT, 主题, 消息路由, 通配符
date: 2026-04-30
related: MQTT协议, 发布/订阅模式, QoS, Retained Message
confidence: high
---

# Topic

## 摘要

MQTT中消息的'地址'，采用层级结构并用'/'分隔，支持通配符订阅。

## 详情

Topic（主题）是[[MQTT协议]]中消息路由的核心概念，它充当消息的'地址'。Topic采用层级结构，使用斜杠（/）分隔层级，例如：`home/livingroom/temperature`。[[客户端]]通过订阅特定Topic来接收感兴趣的消息，[[Publisher]]则发布消息到特定Topic上。Topic支持两种通配符：'+'匹配单层（如`home/+/temperature`），'#'匹配多层（如`factory/#`）。注意：通配符只能用于订阅，不能用于发布。Topic与[[QoS]]、[[Retained Message]]和[[Last Will and Testament]]等机制紧密相关。

## 相关页面

- [[MQTT协议]]
- [[发布/订阅模式]]
- [[QoS]]
- [[Retained Message]]
