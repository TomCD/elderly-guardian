# 系统API规范

本文档定义老年人防诈骗守护系统的API接口规范。

---

## 基础信息

- **基础URL:** `https://api.elderly-guardian.example.com/v1`
- **认证方式:** Bearer Token
- **数据格式:** JSON
- **编码:** UTF-8

---

## 接口列表

### 1. 风险分析接口

**POST** `/analyze/risk`

分析消息内容的风险等级。

**请求参数：**

```json
{
  "content": "消息内容",
  "channel": "sms/wechat/phone/link",
  "sender": "发送者信息（可选）",
  "timestamp": "接收时间"
}
```

**响应：**

```json
{
  "code": 0,
  "data": {
    "risk_level": "red/orange/blue/green",
    "confidence": 0.95,
    "matched_patterns": ["模式1", "模式2"],
    "matched_keywords": ["关键词1", "关键词2"],
    "suggestion": "处理建议",
    "should_notify_children": true
  }
}
```

---

### 2. 链接安全检测接口

**POST** `/analyze/link`

检测链接安全性。

**请求参数：**

```json
{
  "url": "待检测链接",
  "source": "来源渠道"
}
```

**响应：**

```json
{
  "code": 0,
  "data": {
    "is_safe": false,
    "risk_level": "red/orange/blue/green",
    "threat_type": "钓鱼/恶意软件/欺诈",
    "details": "风险详情"
  }
}
```

---

### 3. 续费记录接口

**POST** `/subscription/record`

记录新的自动续费。

**请求参数：**

```json
{
  "user_id": "用户ID",
  "product_name": "产品名称",
  "amount": 金额,
  "cycle": "monthly/quarterly/yearly",
  "payment_channel": "wechat/alipay",
  "next_billing_date": "下次扣款日期",
  "source": "来源通知内容"
}
```

**响应：**

```json
{
  "code": 0,
  "data": {
    "subscription_id": "续费记录ID",
    "reminder_date": "提醒日期（扣款前7天）"
  }
}
```

---

### 4. 获取续费列表接口

**GET** `/subscription/list`

获取用户的所有自动续费列表。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|-----|------|-----|------|
| user_id | string | 是 | 用户ID |
| status | string | 否 | 状态筛选 active/cancelled |

**响应：**

```json
{
  "code": 0,
  "data": {
    "total": 5,
    "list": [
      {
        "subscription_id": "ID",
        "product_name": "产品名称",
        "amount": 15.00,
        "cycle": "monthly",
        "next_billing_date": "下次扣款日期",
        "unsubscribe_guide": "解约指引",
        "days_until_billing": 7
      }
    ]
  }
}
```

---

### 5. 发送通知接口

**POST** `/notify/send`

向子女发送通知。

**请求参数：**

```json
{
  "user_id": "老人用户ID",
  "alert_level": "red/orange/blue",
  "channels": ["phone", "sms", "wechat"],
  "title": "通知标题",
  "content": "通知内容",
  "urgency": "immediate/same_day/summary"
}
```

**响应：**

```json
{
  "code": 0,
  "data": {
    "notification_id": "通知ID",
    "sent_to": [
      {
        "name": "子女姓名",
        "channel": "sms",
        "status": "sent/failed"
      }
    ]
  }
}
```

---

### 6. 子女管理接口

**POST** `/children/add`

添加子女联系方式。

**请求参数：**

```json
{
  "user_id": "老人用户ID",
  "name": "子女姓名",
  "phone": "手机号",
  "wechat": "微信号",
  "priority": 1,
  "notify_channels": ["phone", "sms", "wechat"]
}
```

**GET** `/children/list`

获取子女列表。

**PUT** `/children/update`

更新子女信息。

**DELETE** `/children/remove`

移除子女。

---

### 7. 风险数据库同步接口

**GET** `/database/sync`

获取最新的风险数据库更新。

**请求参数：**

| 参数 | 类型 | 说明 |
|-----|------|------|
| last_sync | timestamp | 上次同步时间 |
| type | string | 数据类型 fraud/blacklist/keywords |

**响应：**

```json
{
  "code": 0,
  "data": {
    "version": "20260404",
    "updated_at": "更新时间",
    "changes": {
      "added": 10,
      "modified": 5,
      "removed": 2
    },
    "data": [
      // 具体数据
    ]
  }
}
```

---

## 错误码

| 错误码 | 说明 |
|-------|------|
| 0 | 成功 |
| 1001 | 参数错误 |
| 1002 | 认证失败 |
| 1003 | 权限不足 |
| 2001 | 用户不存在 |
| 2002 | 数据不存在 |
| 3001 | 通知发送失败 |
| 3002 | 数据库同步失败 |
| 5000 | 服务器内部错误 |

---

## Webhook回调

### 风险事件回调

当检测到风险时，系统会向配置的回调地址发送通知：

```json
{
  "event": "risk_detected",
  "timestamp": "事件时间",
  "data": {
    "user_id": "用户ID",
    "risk_level": "red/orange/blue",
    "channel": "sms/wechat/phone/link",
    "summary": "事件摘要",
    "actions_taken": ["已通知子女", "已记录"]
  }
}
```

---

## 版本历史

- v1.0.0 (2026-04-04): 初始版本
