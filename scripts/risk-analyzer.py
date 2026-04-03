#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
风险分析脚本
用于分析消息内容的风险等级
"""

import re
import json
from typing import Dict, List, Tuple
from dataclasses import dataclass
from enum import Enum


class RiskLevel(Enum):
    """风险等级枚举"""
    RED = "red"      # 最高优先级
    ORANGE = "orange"  # 高优先级
    BLUE = "blue"    # 中优先级
    GREEN = "green"  # 低优先级


@dataclass
class AnalysisResult:
    """分析结果"""
    risk_level: RiskLevel
    confidence: float
    matched_patterns: List[str]
    matched_keywords: List[str]
    suggestion: str
    should_notify_children: bool


class RiskAnalyzer:
    """风险分析器"""
    
    # 红色警告关键词
    RED_KEYWORDS = {
        "money": ["转账", "汇款", "账户", "银行卡", "密码", "验证码", "余额", "资金", "提现"],
        "authority": ["公安", "警察", "法院", "检察院", "税务局", "社保局", "医保局"],
        "prize": ["中奖", "获奖", "奖金", "礼品", "兑换", "领取"],
        "investment": ["投资", "理财", "收益", "回报", "股票", "基金", "高收益"],
        "loan": ["贷款", "借款", "额度", "信用", "放款"]
    }
    
    # 橙色警告关键词
    ORANGE_KEYWORDS = {
        "link": ["点击链接", "扫描二维码", "下载APP", "领取红包", "点击查看"],
        "shopping": ["客服", "退款", "退货", "投诉", "赔偿", "订单异常"],
        "health": ["保健品", "体检", "特效药", "治疗", "神药"]
    }
    
    # 蓝色警告关键词
    BLUE_KEYWORDS = {
        "marketing": ["优惠", "促销", "折扣", "活动", "限时", "抢购"],
        "survey": ["问卷", "调查", "填写信息", "信息采集"]
    }
    
    # 危险模式
    DANGEROUS_PATTERNS = [
        r"您的账户.*异常.*请.*验证",
        r"恭喜您.*中奖.*请.*领取",
        r"我是.*公安.*请.*配合",
        r"您的.*被冻结.*请.*解冻",
        r"点击链接.*验证.*身份",
        r"转账.*安全账户",
        r"低息贷款.*无需抵押",
        r"高收益.*投资.*稳赚"
    ]
    
    def __init__(self, custom_keywords: Dict = None, custom_patterns: List[str] = None):
        """
        初始化分析器
        
        Args:
            custom_keywords: 自定义关键词
            custom_patterns: 自定义模式
        """
        if custom_keywords:
            self._merge_keywords(custom_keywords)
        if custom_patterns:
            self.DANGEROUS_PATTERNS.extend(custom_patterns)
    
    def _merge_keywords(self, custom_keywords: Dict):
        """合并自定义关键词"""
        for level, categories in custom_keywords.items():
            if level == "red":
                for category, keywords in categories.items():
                    if category in self.RED_KEYWORDS:
                        self.RED_KEYWORDS[category].extend(keywords)
                    else:
                        self.RED_KEYWORDS[category] = keywords
            elif level == "orange":
                for category, keywords in categories.items():
                    if category in self.ORANGE_KEYWORDS:
                        self.ORANGE_KEYWORDS[category].extend(keywords)
                    else:
                        self.ORANGE_KEYWORDS[category] = keywords
            elif level == "blue":
                for category, keywords in categories.items():
                    if category in self.BLUE_KEYWORDS:
                        self.BLUE_KEYWORDS[category].extend(keywords)
                    else:
                        self.BLUE_KEYWORDS[category] = keywords
    
    def analyze(self, content: str, channel: str = "sms") -> AnalysisResult:
        """
        分析消息内容
        
        Args:
            content: 消息内容
            channel: 渠道 (sms/wechat/phone/link)
        
        Returns:
            AnalysisResult: 分析结果
        """
        matched_keywords = []
        matched_patterns = []
        
        # 检查危险模式
        for pattern in self.DANGEROUS_PATTERNS:
            if re.search(pattern, content):
                matched_patterns.append(pattern)
        
        # 检查红色关键词
        red_matches = self._check_keywords(content, self.RED_KEYWORDS)
        matched_keywords.extend(red_matches)
        
        # 检查橙色关键词
        orange_matches = self._check_keywords(content, self.ORANGE_KEYWORDS)
        matched_keywords.extend(orange_matches)
        
        # 检查蓝色关键词
        blue_matches = self._check_keywords(content, self.BLUE_KEYWORDS)
        matched_keywords.extend(blue_matches)
        
        # 确定风险等级
        risk_level, confidence = self._determine_risk_level(
            content, red_matches, orange_matches, blue_matches, matched_patterns
        )
        
        # 生成建议
        suggestion = self._generate_suggestion(risk_level, matched_keywords, matched_patterns)
        
        # 是否通知子女
        should_notify = risk_level in [RiskLevel.RED, RiskLevel.ORANGE]
        
        return AnalysisResult(
            risk_level=risk_level,
            confidence=confidence,
            matched_patterns=matched_patterns,
            matched_keywords=matched_keywords,
            suggestion=suggestion,
            should_notify_children=should_notify
        )
    
    def _check_keywords(self, content: str, keywords_dict: Dict) -> List[str]:
        """检查关键词"""
        matches = []
        for category, keywords in keywords_dict.items():
            for keyword in keywords:
                if keyword in content:
                    matches.append(f"[{category}]{keyword}")
        return matches
    
    def _determine_risk_level(
        self, 
        content: str,
        red_matches: List[str],
        orange_matches: List[str],
        blue_matches: List[str],
        matched_patterns: List[str]
    ) -> Tuple[RiskLevel, float]:
        """确定风险等级"""
        
        # 如果匹配了危险模式，直接红色
        if matched_patterns:
            return RiskLevel.RED, 0.95
        
        # 红色关键词匹配数
        red_count = len(red_matches)
        orange_count = len(orange_matches)
        blue_count = len(blue_matches)
        
        # 判断逻辑
        if red_count >= 2:
            return RiskLevel.RED, 0.90
        elif red_count == 1 and orange_count >= 1:
            return RiskLevel.RED, 0.85
        elif red_count == 1:
            return RiskLevel.ORANGE, 0.80
        elif orange_count >= 2:
            return RiskLevel.ORANGE, 0.75
        elif orange_count == 1:
            return RiskLevel.ORANGE, 0.70
        elif blue_count >= 2:
            return RiskLevel.BLUE, 0.60
        elif blue_count == 1:
            return RiskLevel.BLUE, 0.50
        else:
            return RiskLevel.GREEN, 0.30
    
    def _generate_suggestion(
        self, 
        risk_level: RiskLevel, 
        matched_keywords: List[str],
        matched_patterns: List[str]
    ) -> str:
        """生成处理建议"""
        
        suggestions = {
            RiskLevel.RED: "⚠️ 高风险警告！此消息极可能是诈骗，请勿相信、勿点击链接、勿转账。已通知您的子女。",
            RiskLevel.ORANGE: "⚡ 注意！此消息存在可疑内容，建议谨慎处理。已通知您的子女关注。",
            RiskLevel.BLUE: "ℹ️ 此消息可能为营销或推广内容，请根据需要处理。",
            RiskLevel.GREEN: "✅ 此消息未发现明显风险。"
        }
        
        base_suggestion = suggestions[risk_level]
        
        if matched_keywords:
            keywords_str = "、".join([k.split("]")[1] for k in matched_keywords[:5]])
            base_suggestion += f"\n\n检测到关键词：{keywords_str}"
        
        return base_suggestion
    
    def to_dict(self, result: AnalysisResult) -> Dict:
        """将结果转换为字典"""
        return {
            "risk_level": result.risk_level.value,
            "confidence": result.confidence,
            "matched_patterns": result.matched_patterns,
            "matched_keywords": result.matched_keywords,
            "suggestion": result.suggestion,
            "should_notify_children": result.should_notify_children
        }


def main():
    """测试示例"""
    analyzer = RiskAnalyzer()
    
    # 测试用例
    test_cases = [
        "【XX银行】尊敬的用户，您的账户存在异常，请点击链接验证身份：http://xxx.com",
        "恭喜您中奖了！请点击链接领取100万大奖",
        "我是公安局的，您的账户涉嫌洗钱，请配合调查",
        "【XX商城】您的订单已发货，单号：123456",
        "【XX外卖】新用户专享，首单立减20元"
    ]
    
    for content in test_cases:
        result = analyzer.analyze(content)
        print(f"\n内容: {content[:30]}...")
        print(f"风险等级: {result.risk_level.value}")
        print(f"置信度: {result.confidence}")
        print(f"建议: {result.suggestion}")


if __name__ == "__main__":
    main()
