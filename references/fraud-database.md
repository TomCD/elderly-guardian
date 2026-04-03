# 诈骗案例数据库结构

本文档定义风险数据库的数据结构和存储格式。

---

## 数据结构

### 诈骗案例表 (fraud_cases)

```json
{
  "id": "unique_case_id",
  "type": "诈骗类型",
  "source": "来源（315/公安/其他）",
  "title": "案例标题",
  "description": "案例描述",
  "keywords": ["关键词1", "关键词2"],
  "patterns": ["模式1", "模式2"],
  "channels": ["短信", "微信", "电话"],
  "severity": "red/orange/blue",
  "publish_date": "发布日期",
  "source_url": "来源链接",
  "created_at": "创建时间",
  "updated_at": "更新时间"
}
```

### 诈骗类型枚举

```json
{
  "fraud_types": [
    {"code": "money_transfer", "name": "转账汇款诈骗", "severity": "red"},
    {"code": "investment", "name": "投资理财诈骗", "severity": "red"},
    {"code": "lottery", "name": "中奖诈骗", "severity": "red"},
    {"code": "impersonation_bank", "name": "冒充银行", "severity": "red"},
    {"code": "impersonation_police", "name": "冒充公安", "severity": "red"},
    {"code": "impersonation_relative", "name": "冒充亲友", "severity": "red"},
    {"code": "phishing_link", "name": "钓鱼链接", "severity": "orange"},
    {"code": "fake_shopping", "name": "虚假购物", "severity": "orange"},
    {"code": "fake_health", "name": "健康诈骗", "severity": "orange"},
    {"code": "marketing", "name": "营销骚扰", "severity": "blue"},
    {"code": "info_collection", "name": "信息收集", "severity": "blue"}
  ]
}
```

---

## 关键词库

### 红色警告关键词

```json
{
  "red_keywords": {
    "money": ["转账", "汇款", "账户", "银行卡", "密码", "验证码", "余额", "资金"],
    "authority": ["公安", "警察", "法院", "检察院", "税务局", "社保局"],
    "prize": ["中奖", "获奖", "奖金", "礼品", "兑换"],
    "investment": ["投资", "理财", "收益", "回报", "股票", "基金"],
    "loan": ["贷款", "借款", "额度", "信用"]
  }
}
```

### 橙色警告关键词

```json
{
  "orange_keywords": {
    "link": ["点击链接", "扫描二维码", "下载APP", "领取红包"],
    "shopping": ["客服", "退款", "退货", "投诉", "赔偿"],
    "health": ["保健品", "体检", "医院", "药品", "治疗"]
  }
}
```

### 蓝色警告关键词

```json
{
  "blue_keywords": {
    "marketing": ["优惠", "促销", "折扣", "活动", "限时"],
    "survey": ["问卷", "调查", "填写信息"]
  }
}
```

---

## 黑名单库

### 电话号码黑名单

```json
{
  "phone_blacklist": [
    {
      "number": "00xxx",
      "type": "境外诈骗",
      "source": "公安部",
      "added_date": "2024-01-01"
    }
  ]
}
```

### 链接域名黑名单

```json
{
  "domain_blacklist": [
    {
      "domain": "example.com",
      "type": "钓鱼网站",
      "source": "315曝光",
      "added_date": "2024-01-01"
    }
  ]
}
```

---

## 数据更新规范

### 新增案例流程

1. 从官方渠道获取案例信息
2. 提取关键词和模式
3. 确定严重等级
4. 写入数据库
5. 更新索引

### 数据验证

- 来源必须可追溯
- 关键词需人工审核
- 定期清理过期数据
- 保持与官方同步
