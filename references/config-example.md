# 配置文件示例

本文档提供老年人防诈骗守护系统的完整配置示例。

---

## 完整配置文件

```json
{
  "version": "1.2.0",
  "user": {
    "name": "张三",
    "phone": "13812345678",
    "age": 72,
    "address": "北京市朝阳区xxx小区xxx号",
    "home_location": {
      "lat": 39.9042,
      "lng": 116.4074
    }
  },
  
  "children": [
    {
      "id": 1,
      "name": "张小明",
      "phone": "13912345678",
      "wechat": "wxid_xxx",
      "priority": 1,
      "relation": "儿子",
      "notify_channels": ["phone", "sms", "wechat"]
    },
    {
      "id": 2,
      "name": "张小红",
      "phone": "13912345679",
      "wechat": "wxid_yyy",
      "priority": 2,
      "relation": "女儿",
      "notify_channels": ["sms", "wechat"]
    }
  ],
  
  "emergency_contacts": [
    {
      "name": "李四",
      "phone": "13912345680",
      "priority": 3,
      "relation": "邻居"
    }
  ],
  
  "alert_settings": {
    "red_alert": {
      "channels": ["phone", "sms", "wechat"],
      "timing": "immediate",
      "auto_call": true
    },
    "orange_alert": {
      "channels": ["sms", "wechat"],
      "timing": "same_day",
      "deadline": "22:00"
    },
    "blue_alert": {
      "channels": ["wechat"],
      "timing": "daily_summary",
      "summary_time": "20:00"
    }
  },
  
  "sos_settings": {
    "enabled": true,
    "trigger_methods": {
      "power_button": true,
      "power_button_count": 5,
      "screen_button": true,
      "voice_command": true,
      "voice_keywords": ["救命", "帮帮我", "报警"],
      "shake": true,
      "shake_threshold": 3
    },
    "actions": {
      "auto_call": true,
      "send_location": true,
      "record_audio": true,
      "audio_duration": 10
    }
  },
  
  "geofences": [
    {
      "id": "home",
      "name": "家",
      "type": "home",
      "center": {
        "lat": 39.9042,
        "lng": 116.4074
      },
      "radius": 500,
      "alert_on": "exit",
      "enabled": true
    },
    {
      "id": "river",
      "name": "河边危险区",
      "type": "danger",
      "center": {
        "lat": 39.9100,
        "lng": 116.4200
      },
      "radius": 200,
      "alert_on": "enter",
      "enabled": true
    },
    {
      "id": "park",
      "name": "常去的公园",
      "type": "frequent",
      "center": {
        "lat": 39.9080,
        "lng": 116.4150
      },
      "radius": 300,
      "alert_on": "none",
      "enabled": true
    }
  ],
  
  "location_settings": {
    "update_interval": 300,
    "history_days": 30,
    "battery_saving": true
  },
  
  "medications": [
    {
      "id": 1,
      "name": "降压药",
      "dosage": "1片",
      "frequency": "daily",
      "times": ["08:00", "20:00"],
      "with_food": "after",
      "notes": "饭后半小时服用",
      "enabled": true
    },
    {
      "id": 2,
      "name": "降糖药",
      "dosage": "2片",
      "frequency": "daily",
      "times": ["07:30"],
      "with_food": "before",
      "notes": "饭前服用",
      "enabled": true
    }
  ],
  
  "medication_reminder": {
    "enabled": true,
    "reminder_methods": ["alarm", "voice", "screen"],
    "snooze_minutes": 15,
    "max_snooze": 2,
    "notify_children_after_minutes": 30
  },
  
  "appointments": [
    {
      "id": 1,
      "hospital": "北京协和医院",
      "department": "心内科",
      "doctor": "张医生",
      "date": "2026-04-15",
      "time": "09:30",
      "reminder_days": [3, 1],
      "notes": "带好医保卡和病历本"
    }
  ],
  
  "simple_mode": {
    "enabled": true,
    "font_scale": 1.5,
    "high_contrast": true,
    "large_buttons": true,
    "simplified_menu": true,
    "voice_assist": {
      "enabled": true,
      "auto_read_messages": true,
      "voice_input": true,
      "voice_commands": true
    },
    "auto_answer_call": true
  },
  
  "fraud_detection": {
    "enabled": true,
    "channels": {
      "sms": true,
      "wechat": true,
      "phone": true,
      "link": true,
      "qrcode": true
    },
    "ai_analysis": true,
    "database_update_interval": "weekly"
  },
  
  "subscription_management": {
    "enabled": true,
    "payment_channels": ["wechat", "alipay"],
    "reminder_days_before": 7,
    "auto_detect": true
  },
  
  "privacy": {
    "data_storage": "local_first",
    "encrypt_sensitive_data": true,
    "share_analytics": false
  }
}
```

---

## 最小配置文件

如果只需要基础功能，可以使用以下简化配置：

```json
{
  "version": "1.2.0",
  "user": {
    "name": "张三",
    "phone": "13812345678"
  },
  "children": [
    {
      "name": "张小明",
      "phone": "13912345678",
      "notify_channels": ["sms"]
    }
  ],
  "alert_settings": {
    "red_alert": {
      "channels": ["sms"],
      "timing": "immediate"
    }
  },
  "fraud_detection": {
    "enabled": true
  }
}
```

---

## 配置项说明

### 用户信息 (user)

| 字段 | 类型 | 必填 | 说明 |
|-----|------|-----|------|
| name | string | 是 | 老人姓名 |
| phone | string | 是 | 老人手机号 |
| age | number | 否 | 年龄 |
| address | string | 否 | 家庭住址 |
| home_location | object | 否 | 家庭位置坐标 |

### 子女配置 (children)

| 字段 | 类型 | 必填 | 说明 |
|-----|------|-----|------|
| name | string | 是 | 子女姓名 |
| phone | string | 是 | 手机号 |
| wechat | string | 否 | 微信号 |
| priority | number | 否 | 优先级（1最高） |
| notify_channels | array | 是 | 通知渠道 |

### 电子围栏 (geofences)

| 字段 | 类型 | 必填 | 说明 |
|-----|------|-----|------|
| name | string | 是 | 围栏名称 |
| type | string | 是 | 类型：home/danger/frequent |
| center | object | 是 | 中心坐标 |
| radius | number | 是 | 半径（米） |
| alert_on | string | 是 | 触发条件：enter/exit/none |

---

## 配置文件位置

- **Android:** `/sdcard/elderly-guardian/config.json`
- **iOS:** 应用沙盒 Documents 目录
- **云端备份:** 用户可选择开启云端同步
