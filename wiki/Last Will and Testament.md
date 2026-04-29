---
title: Last Will and Testament
tags: MQTT, 遗嘱消息, 离线通知
date: 2026-04-30
related: MQTT协议, Broker, Topic, Retained Message
confidence: high
---

# Last Will and Testament

## 摘要

客户端连接时可设置的'遗嘱'，当客户端异常断开时，Broker自动发布该消息通知其他设备。

## 详情

Last Will and Testament（遗嘱消息，简称LWT）是[[MQTT协议]]提供的一种异常通知机制。[[客户端]]在连接[[Broker]]时可以设置遗嘱，包括遗嘱[[Topic]]、遗嘱消息内容、[[QoS]]和[[Retain]]标志。当客户端非正常断开（例如网络中断、设备掉电，而非发送[[DISCONNECT]]报文）时，Broker会自动将遗嘱消息发布到指定的Topic上。这一机制常用于通知其他设备'某设备已离线'，在[[物联网]]设备管理、智能家居等场景中非常有用。

## 相关页面

- [[MQTT协议]]
- [[Broker]]
- [[Topic]]
- [[Retained Message]]
