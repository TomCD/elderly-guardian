#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据同步脚本
用于从官方渠道同步风险数据库
"""

import json
import os
import hashlib
import logging
from datetime import datetime
from typing import Dict, List, Optional
from dataclasses import dataclass, asdict
import requests


# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class FraudCase:
    """诈骗案例"""
    id: str
    type: str
    source: str
    title: str
    description: str
    keywords: List[str]
    patterns: List[str]
    channels: List[str]
    severity: str
    publish_date: str
    source_url: str
    created_at: str
    updated_at: str


@dataclass
class BlacklistEntry:
    """黑名单条目"""
    value: str  # 电话号码或域名
    type: str
    source: str
    added_date: str


class DataSync:
    """数据同步器"""
    
    # 数据源配置
    DATA_SOURCES = {
        "315": {
            "name": "央视315晚会",
            "urls": [
                "https://315.cctv.com/data/fraud_cases.json",  # 示例URL
            ],
            "enabled": True
        },
        "mps": {
            "name": "公安部",
            "urls": [
                "https://www.mps.gov.cn/data/fraud_alerts.json",  # 示例URL
            ],
            "enabled": True
        }
    }
    
    def __init__(self, data_dir: str = "./data"):
        """
        初始化同步器
        
        Args:
            data_dir: 数据存储目录
        """
        self.data_dir = data_dir
        self.fraud_db_path = os.path.join(data_dir, "fraud_database.json")
        self.blacklist_path = os.path.join(data_dir, "blacklist.json")
        self.keywords_path = os.path.join(data_dir, "keywords.json")
        self.sync_log_path = os.path.join(data_dir, "sync_log.json")
        
        # 确保目录存在
        os.makedirs(data_dir, exist_ok=True)
    
    def sync_all(self) -> Dict:
        """
        同步所有数据源
        
        Returns:
            同步结果统计
        """
        results = {
            "started_at": datetime.now().isoformat(),
            "sources": {},
            "total_added": 0,
            "total_updated": 0,
            "errors": []
        }
        
        for source_id, source_config in self.DATA_SOURCES.items():
            if not source_config["enabled"]:
                continue
            
            try:
                logger.info(f"开始同步数据源: {source_config['name']}")
                source_result = self._sync_source(source_id, source_config)
                results["sources"][source_id] = source_result
                results["total_added"] += source_result.get("added", 0)
                results["total_updated"] += source_result.get("updated", 0)
            except Exception as e:
                logger.error(f"同步数据源 {source_id} 失败: {e}")
                results["errors"].append({
                    "source": source_id,
                    "error": str(e)
                })
        
        results["completed_at"] = datetime.now().isoformat()
        
        # 保存同步日志
        self._save_sync_log(results)
        
        return results
    
    def _sync_source(self, source_id: str, source_config: Dict) -> Dict:
        """
        同步单个数据源
        
        Args:
            source_id: 数据源ID
            source_config: 数据源配置
        
        Returns:
            同步结果
        """
        result = {
            "name": source_config["name"],
            "added": 0,
            "updated": 0,
            "failed": 0
        }
        
        for url in source_config["urls"]:
            try:
                # 获取数据
                response = requests.get(url, timeout=30)
                response.raise_for_status()
                data = response.json()
                
                # 处理数据
                for item in data.get("cases", []):
                    case = self._parse_fraud_case(item, source_id)
                    if self._save_fraud_case(case):
                        result["added"] += 1
                    else:
                        result["updated"] += 1
                
                # 处理黑名单
                for item in data.get("blacklist", []):
                    entry = self._parse_blacklist_entry(item, source_id)
                    self._save_blacklist_entry(entry)
                
            except requests.RequestException as e:
                logger.error(f"获取数据失败 {url}: {e}")
                result["failed"] += 1
        
        return result
    
    def _parse_fraud_case(self, item: Dict, source_id: str) -> FraudCase:
        """解析诈骗案例"""
        now = datetime.now().isoformat()
        return FraudCase(
            id=self._generate_id(item.get("title", "")),
            type=item.get("type", "unknown"),
            source=source_id,
            title=item.get("title", ""),
            description=item.get("description", ""),
            keywords=item.get("keywords", []),
            patterns=item.get("patterns", []),
            channels=item.get("channels", []),
            severity=item.get("severity", "orange"),
            publish_date=item.get("publish_date", ""),
            source_url=item.get("source_url", ""),
            created_at=now,
            updated_at=now
        )
    
    def _parse_blacklist_entry(self, item: Dict, source_id: str) -> BlacklistEntry:
        """解析黑名单条目"""
        return BlacklistEntry(
            value=item.get("value", ""),
            type=item.get("type", "unknown"),
            source=source_id,
            added_date=datetime.now().strftime("%Y-%m-%d")
        )
    
    def _generate_id(self, text: str) -> str:
        """生成唯一ID"""
        return hashlib.md5(text.encode()).hexdigest()[:16]
    
    def _save_fraud_case(self, case: FraudCase) -> bool:
        """
        保存诈骗案例
        
        Returns:
            True表示新增，False表示更新
        """
        # 读取现有数据
        existing_data = self._load_json(self.fraud_db_path, {"cases": []})
        
        # 检查是否存在
        for i, existing in enumerate(existing_data["cases"]):
            if existing["id"] == case.id:
                existing_data["cases"][i] = asdict(case)
                self._save_json(self.fraud_db_path, existing_data)
                return False
        
        # 新增
        existing_data["cases"].append(asdict(case))
        self._save_json(self.fraud_db_path, existing_data)
        return True
    
    def _save_blacklist_entry(self, entry: BlacklistEntry):
        """保存黑名单条目"""
        existing_data = self._load_json(self.blacklist_path, {"entries": []})
        
        # 检查是否已存在
        for existing in existing_data["entries"]:
            if existing["value"] == entry.value:
                return
        
        existing_data["entries"].append(asdict(entry))
        self._save_json(self.blacklist_path, existing_data)
    
    def _load_json(self, path: str, default: Dict) -> Dict:
        """加载JSON文件"""
        if os.path.exists(path):
            with open(path, 'r', encoding='utf-8') as f:
                return json.load(f)
        return default
    
    def _save_json(self, path: str, data: Dict):
        """保存JSON文件"""
        with open(path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
    
    def _save_sync_log(self, log: Dict):
        """保存同步日志"""
        logs = self._load_json(self.sync_log_path, {"logs": []})
        logs["logs"].append(log)
        # 只保留最近100条日志
        logs["logs"] = logs["logs"][-100:]
        self._save_json(self.sync_log_path, logs)
    
    def get_updates_since(self, last_sync: str) -> Dict:
        """
        获取指定时间后的更新
        
        Args:
            last_sync: 上次同步时间
        
        Returns:
            更新的数据
        """
        # 简化实现，实际应根据时间过滤
        fraud_data = self._load_json(self.fraud_db_path, {"cases": []})
        blacklist_data = self._load_json(self.blacklist_path, {"entries": []})
        
        return {
            "fraud_cases": fraud_data["cases"],
            "blacklist": blacklist_data["entries"],
            "version": datetime.now().strftime("%Y%m%d")
        }


def main():
    """主函数"""
    sync = DataSync()
    
    # 执行同步
    result = sync.sync_all()
    
    print("\n同步完成!")
    print(f"新增: {result['total_added']}")
    print(f"更新: {result['total_updated']}")
    print(f"错误: {len(result['errors'])}")


if __name__ == "__main__":
    main()
