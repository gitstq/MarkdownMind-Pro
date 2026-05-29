# -*- coding: utf-8 -*-
"""
配置管理
Configuration Management

管理MarkdownMind的配置文件。
"""

import os
import yaml
from pathlib import Path
from typing import Dict, Any, Optional


class Config:
    """配置管理类"""
    
    DEFAULT_CONFIG = """# MarkdownMind 配置文件
# MarkdownMind Configuration File

# 分析规则配置
rules:
  # 标题层级检查
  heading-hierarchy:
    enabled: true
    severity: warning
  
  # 空标题检查
  empty-heading:
    enabled: true
    severity: error
  
  # 重复标题检查
  duplicate-heading:
    enabled: true
    severity: warning
  
  # 失效链接检查
  broken-link:
    enabled: true
    severity: error
  
  # 空链接检查
  empty-link:
    enabled: true
    severity: warning
  
  # 代码块语言检查
  code-block-lang:
    enabled: true
    severity: info
  
  # 行尾空格检查
  trailing-whitespace:
    enabled: true
    severity: info
  
  # 行长度检查
  line-length:
    enabled: true
    severity: warning
    max_length: 120
  
  # 图片替代文本检查
  missing-alt-text:
    enabled: true
    severity: warning
  
  # 表格格式检查
  table-format:
    enabled: true
    severity: error
  
  # Frontmatter检查
  frontmatter-valid:
    enabled: true
    severity: warning
  
  # README结构检查
  readme-structure:
    enabled: true
    severity: info

# 优化配置
optimization:
  # 自动修复级别: safe, normal, aggressive
  default_level: normal
  
  # 是否保留HTML注释
  preserve_comments: false
  
  # 是否自动添加目录
  auto_toc: true
  
  # 目录最小标题数
  min_headings_for_toc: 3

# 报告配置
report:
  # 默认主题: light, dark, auto
  theme: auto
  
  # 默认格式: html, json, markdown
  default_format: html

# 忽略配置
ignore:
  # 忽略的文件模式
  patterns:
    - "node_modules/**"
    - ".git/**"
    - "vendor/**"
    - "*.min.md"
  
  # 忽略的规则
  rules: []
"""
    
    def __init__(self, config_path: Optional[str] = None):
        self.config_path = config_path
        self.config_data = self._load_config()
    
    def _load_config(self) -> Dict[str, Any]:
        """加载配置文件"""
        if self.config_path and os.path.exists(self.config_path):
            try:
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    return yaml.safe_load(f) or {}
            except Exception as e:
                print(f"⚠️  警告: 无法加载配置文件: {e}")
                return {}
        return {}
    
    def get(self, key: str, default: Any = None) -> Any:
        """获取配置值"""
        keys = key.split('.')
        value = self.config_data
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """设置配置值"""
        keys = key.split('.')
        target = self.config_data
        
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        
        target[keys[-1]] = value
    
    def save(self, path: Optional[str] = None):
        """保存配置文件"""
        save_path = path or self.config_path
        if not save_path:
            raise ValueError("未指定配置文件路径")
        
        with open(save_path, 'w', encoding='utf-8') as f:
            yaml.dump(self.config_data, f, allow_unicode=True, sort_keys=False)
    
    @classmethod
    def create_default(cls, path: str):
        """创建默认配置文件"""
        config_path = Path(path)
        config_path.parent.mkdir(parents=True, exist_ok=True)
        config_path.write_text(cls.DEFAULT_CONFIG, encoding='utf-8')
