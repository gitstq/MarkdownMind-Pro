# -*- coding: utf-8 -*-
"""
Markdown文档分析器
Markdown Document Analyzer

提供全面的Markdown文档健康度检测、结构分析和质量评估。
"""

import re
import os
from pathlib import Path
from typing import List, Dict, Any, Optional, Set
from dataclasses import dataclass, field
from collections import defaultdict
import json


@dataclass
class AnalysisIssue:
    """分析发现的问题"""
    rule_id: str
    severity: str  # error, warning, info
    message: str
    line: int = 0
    column: int = 0
    suggestion: str = ""
    context: str = ""


@dataclass
class AnalysisResult:
    """分析结果"""
    file_path: str
    total_issues: int = 0
    error_count: int = 0
    warning_count: int = 0
    info_count: int = 0
    issues: List[AnalysisIssue] = field(default_factory=list)
    metrics: Dict[str, Any] = field(default_factory=dict)
    summary: str = ""
    
    def to_format(self, format_type: str = 'markdown') -> str:
        """Convert result to specified format."""
        if format_type == 'json':
            return json.dumps({
                'file_path': self.file_path,
                'total_issues': self.total_issues,
                'error_count': self.error_count,
                'warning_count': self.warning_count,
                'info_count': self.info_count,
                'metrics': self.metrics,
                'summary': self.summary,
                'issues': [
                    {
                        'rule_id': i.rule_id,
                        'severity': i.severity,
                        'message': i.message,
                        'line': i.line,
                        'column': i.column,
                        'suggestion': i.suggestion,
                        'context': i.context
                    }
                    for i in self.issues
                ]
            }, ensure_ascii=False, indent=2)
        
        elif format_type == 'yaml':
            lines = [
                f"file_path: {self.file_path}",
                f"total_issues: {self.total_issues}",
                f"error_count: {self.error_count}",
                f"warning_count: {self.warning_count}",
                f"info_count: {self.info_count}",
                "metrics:",
            ]
            for k, v in self.metrics.items():
                lines.append(f"  {k}: {v}")
            lines.append("issues:")
            for i in self.issues:
                lines.append(f"  - rule_id: {i.rule_id}")
                lines.append(f"    severity: {i.severity}")
                lines.append(f"    message: {i.message}")
                lines.append(f"    line: {i.line}")
            return '\n'.join(lines)
        
        else:  # markdown
            lines = [
                f"# 📊 MarkdownMind 分析报告",
                f"",
                f"**文件**: `{self.file_path}`",
                f"**总问题数**: {self.total_issues}",
                f"**错误**: {self.error_count} | **警告**: {self.warning_count} | **提示**: {self.info_count}",
                f"",
                f"## 📈 文档指标",
                f"",
            ]
            for k, v in self.metrics.items():
                lines.append(f"- **{k}**: {v}")
            
            if self.issues:
                lines.extend([
                    f"",
                    f"## 🔍 发现的问题",
                    f"",
                ])
                severity_emoji = {'error': '❌', 'warning': '⚠️', 'info': 'ℹ️'}
                for i in self.issues:
                    emoji = severity_emoji.get(i.severity, '•')
                    lines.append(f"### {emoji} [{i.severity.upper()}] {i.rule_id}")
                    lines.append(f"**位置**: 行 {i.line}, 列 {i.column}")
                    lines.append(f"**问题**: {i.message}")
                    if i.suggestion:
                        lines.append(f"**建议**: {i.suggestion}")
                    if i.context:
                        lines.append(f"```markdown\n{i.context}\n```")
                    lines.append("")
            
            return '\n'.join(lines)


class MarkdownAnalyzer:
    """Markdown文档分析器"""
    
    # 内置规则定义
    RULES = {
        'heading-hierarchy': {
            'name': '标题层级检查',
            'description': '检查标题层级是否连续',
            'severity': 'warning'
        },
        'empty-heading': {
            'name': '空标题检查',
            'description': '检查是否存在空标题',
            'severity': 'error'
        },
        'duplicate-heading': {
            'name': '重复标题检查',
            'description': '检查是否存在重复标题',
            'severity': 'warning'
        },
        'broken-link': {
            'name': '失效链接检查',
            'description': '检查是否存在失效的链接',
            'severity': 'error'
        },
        'empty-link': {
            'name': '空链接检查',
            'description': '检查是否存在空链接文本',
            'severity': 'warning'
        },
        'code-block-lang': {
            'name': '代码块语言检查',
            'description': '检查代码块是否指定语言',
            'severity': 'info'
        },
        'trailing-whitespace': {
            'name': '行尾空格检查',
            'description': '检查行尾是否存在多余空格',
            'severity': 'info'
        },
        'line-length': {
            'name': '行长度检查',
            'description': '检查行长度是否超过限制',
            'severity': 'warning',
            'max_length': 120
        },
        'missing-alt-text': {
            'name': '图片替代文本检查',
            'description': '检查图片是否包含替代文本',
            'severity': 'warning'
        },
        'table-format': {
            'name': '表格格式检查',
            'description': '检查表格格式是否正确',
            'severity': 'error'
        },
        'frontmatter-valid': {
            'name': 'Frontmatter检查',
            'description': '检查YAML frontmatter是否有效',
            'severity': 'warning'
        },
        'readme-structure': {
            'name': 'README结构检查',
            'description': '检查README是否包含推荐章节',
            'severity': 'info'
        }
    }
    
    def __init__(self, config=None, verbose=False):
        self.config = config or {}
        self.verbose = verbose
        self.enabled_rules = set(self.RULES.keys())
    
    def analyze(self, path: str, rules: List[str] = None, exclude: List[str] = None) -> AnalysisResult:
        """分析Markdown文件或目录"""
        target_path = Path(path)
        
        if not target_path.exists():
            raise FileNotFoundError(f"路径不存在: {path}")
        
        # 设置启用的规则
        if rules:
            self.enabled_rules = set(rules)
        if exclude:
            self.enabled_rules -= set(exclude)
        
        if target_path.is_file():
            return self._analyze_file(target_path)
        else:
            return self._analyze_directory(target_path)
    
    def _analyze_file(self, file_path: Path) -> AnalysisResult:
        """分析单个文件"""
        content = file_path.read_text(encoding='utf-8')
        lines = content.split('\n')
        
        result = AnalysisResult(file_path=str(file_path))
        result.metrics = self._calculate_metrics(content, lines)
        
        # 执行各项检查
        if 'heading-hierarchy' in self.enabled_rules:
            result.issues.extend(self._check_heading_hierarchy(lines))
        
        if 'empty-heading' in self.enabled_rules:
            result.issues.extend(self._check_empty_headings(lines))
        
        if 'duplicate-heading' in self.enabled_rules:
            result.issues.extend(self._check_duplicate_headings(lines))
        
        if 'broken-link' in self.enabled_rules:
            result.issues.extend(self._check_broken_links(lines, file_path))
        
        if 'empty-link' in self.enabled_rules:
            result.issues.extend(self._check_empty_links(lines))
        
        if 'code-block-lang' in self.enabled_rules:
            result.issues.extend(self._check_code_blocks(lines))
        
        if 'trailing-whitespace' in self.enabled_rules:
            result.issues.extend(self._check_trailing_whitespace(lines))
        
        if 'line-length' in self.enabled_rules:
            result.issues.extend(self._check_line_length(lines))
        
        if 'missing-alt-text' in self.enabled_rules:
            result.issues.extend(self._check_image_alt(lines))
        
        if 'table-format' in self.enabled_rules:
            result.issues.extend(self._check_tables(lines))
        
        if 'frontmatter-valid' in self.enabled_rules:
            result.issues.extend(self._check_frontmatter(content))
        
        if 'readme-structure' in self.enabled_rules and file_path.name.lower() == 'readme.md':
            result.issues.extend(self._check_readme_structure(lines))
        
        # 统计问题数量
        result.total_issues = len(result.issues)
        result.error_count = sum(1 for i in result.issues if i.severity == 'error')
        result.warning_count = sum(1 for i in result.issues if i.severity == 'warning')
        result.info_count = sum(1 for i in result.issues if i.severity == 'info')
        
        # 生成摘要
        result.summary = self._generate_summary(result)
        
        return result
    
    def _analyze_directory(self, dir_path: Path) -> AnalysisResult:
        """分析整个目录"""
        all_issues = []
        all_metrics = {
            'files_analyzed': 0,
            'total_lines': 0,
            'total_words': 0
        }
        
        for md_file in dir_path.rglob('*.md'):
            file_result = self._analyze_file(md_file)
            all_issues.extend(file_result.issues)
            all_metrics['files_analyzed'] += 1
            all_metrics['total_lines'] += file_result.metrics.get('line_count', 0)
            all_metrics['total_words'] += file_result.metrics.get('word_count', 0)
        
        result = AnalysisResult(file_path=str(dir_path))
        result.issues = all_issues
        result.metrics = all_metrics
        result.total_issues = len(all_issues)
        result.error_count = sum(1 for i in all_issues if i.severity == 'error')
        result.warning_count = sum(1 for i in all_issues if i.severity == 'warning')
        result.info_count = sum(1 for i in all_issues if i.severity == 'info')
        result.summary = f"分析了 {all_metrics['files_analyzed']} 个文件"
        
        return result
    
    def _calculate_metrics(self, content: str, lines: List[str]) -> Dict[str, Any]:
        """计算文档指标"""
        text_content = re.sub(r'[#*`\[\](){}|>]', '', content)
        words = text_content.split()
        
        # 统计标题
        headings = [l for l in lines if re.match(r'^#{1,6}\s', l)]
        
        # 统计代码块
        code_blocks = len(re.findall(r'```[\w]*\n', content))
        
        # 统计链接和图片
        links = len(re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content))
        images = len(re.findall(r'!\[([^\]]*)\]\(([^)]+)\)', content))
        
        # 统计表格
        tables = len([l for l in lines if '|' in l and l.strip().startswith('|')])
        
        return {
            'line_count': len(lines),
            'char_count': len(content),
            'word_count': len(words),
            'heading_count': len(headings),
            'code_block_count': code_blocks,
            'link_count': links,
            'image_count': images,
            'table_row_count': tables // 2 if tables > 0 else 0,
            'avg_words_per_line': round(len(words) / len(lines), 2) if lines else 0
        }
    
    def _check_heading_hierarchy(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查标题层级"""
        issues = []
        prev_level = 0
        
        for i, line in enumerate(lines, 1):
            match = re.match(r'^(#{1,6})\s', line)
            if match:
                level = len(match.group(1))
                if prev_level > 0 and level > prev_level + 1:
                    issues.append(AnalysisIssue(
                        rule_id='heading-hierarchy',
                        severity='warning',
                        message=f'标题层级跳跃: H{prev_level} -> H{level}',
                        line=i,
                        suggestion=f'考虑添加 H{prev_level + 1} 级别的标题',
                        context=line[:100]
                    ))
                prev_level = level
        
        return issues
    
    def _check_empty_headings(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查空标题"""
        issues = []
        
        for i, line in enumerate(lines, 1):
            if re.match(r'^#{1,6}\s*$', line.strip()):
                issues.append(AnalysisIssue(
                    rule_id='empty-heading',
                    severity='error',
                    message='发现空标题',
                    line=i,
                    suggestion='为标题添加内容或删除空标题',
                    context=line[:100]
                ))
        
        return issues
    
    def _check_duplicate_headings(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查重复标题"""
        issues = []
        headings = defaultdict(list)
        
        for i, line in enumerate(lines, 1):
            match = re.match(r'^#{1,6}\s+(.+)$', line)
            if match:
                title = match.group(1).strip().lower()
                headings[title].append(i)
        
        for title, line_nums in headings.items():
            if len(line_nums) > 1:
                issues.append(AnalysisIssue(
                    rule_id='duplicate-heading',
                    severity='warning',
                    message=f'发现重复标题: "{title}"',
                    line=line_nums[1],
                    suggestion=f'该标题在第 {", ".join(map(str, line_nums))} 行重复出现',
                ))
        
        return issues
    
    def _check_broken_links(self, lines: List[str], file_path: Path) -> List[AnalysisIssue]:
        """检查失效链接"""
        issues = []
        
        for i, line in enumerate(lines, 1):
            # 匹配Markdown链接
            for match in re.finditer(r'\[([^\]]+)\]\(([^)]+)\)', line):
                url = match.group(2)
                
                # 检查相对路径链接
                if url.startswith('./') or url.startswith('../') or (not url.startswith(('http', '#', 'mailto:'))):
                    linked_path = file_path.parent / url.split('#')[0]
                    if not linked_path.exists() and not url.startswith('#'):
                        issues.append(AnalysisIssue(
                            rule_id='broken-link',
                            severity='error',
                            message=f'本地链接可能失效: {url}',
                            line=i,
                            suggestion='检查文件路径是否正确',
                            context=line[:100]
                        ))
        
        return issues
    
    def _check_empty_links(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查空链接"""
        issues = []
        
        for i, line in enumerate(lines, 1):
            for match in re.finditer(r'\[\s*\]\(([^)]+)\)', line):
                issues.append(AnalysisIssue(
                    rule_id='empty-link',
                    severity='warning',
                    message='发现空链接文本',
                    line=i,
                    suggestion='为链接添加描述性文本',
                    context=line[:100]
                ))
        
        return issues
    
    def _check_code_blocks(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查代码块"""
        issues = []
        in_code_block = False
        code_block_start = 0
        
        for i, line in enumerate(lines, 1):
            if line.strip().startswith('```'):
                if not in_code_block:
                    in_code_block = True
                    code_block_start = i
                    lang = line.strip()[3:].strip()
                    if not lang:
                        issues.append(AnalysisIssue(
                            rule_id='code-block-lang',
                            severity='info',
                            message='代码块未指定语言',
                            line=i,
                            suggestion='添加语言标识，如 ```python',
                            context=line[:100]
                        ))
                else:
                    in_code_block = False
        
        return issues
    
    def _check_trailing_whitespace(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查行尾空格"""
        issues = []
        
        for i, line in enumerate(lines, 1):
            if line.rstrip() != line:
                issues.append(AnalysisIssue(
                    rule_id='trailing-whitespace',
                    severity='info',
                    message='行尾存在多余空格',
                    line=i,
                    suggestion='删除行尾空格',
                    context=line[:80] + '...' if len(line) > 80 else line
                ))
        
        return issues
    
    def _check_line_length(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查行长度"""
        issues = []
        max_length = self.RULES.get('line-length', {}).get('max_length', 120)
        
        for i, line in enumerate(lines, 1):
            if len(line) > max_length:
                # 忽略表格和代码块
                if not line.strip().startswith('|') and not line.strip().startswith('```'):
                    issues.append(AnalysisIssue(
                        rule_id='line-length',
                        severity='warning',
                        message=f'行长度超过 {max_length} 字符 ({len(line)} 字符)',
                        line=i,
                        suggestion='考虑换行或精简内容',
                        context=line[:100] + '...'
                    ))
        
        return issues
    
    def _check_image_alt(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查图片替代文本"""
        issues = []
        
        for i, line in enumerate(lines, 1):
            for match in re.finditer(r'!\[([^\]]*)\]\(([^)]+)\)', line):
                alt_text = match.group(1).strip()
                if not alt_text:
                    issues.append(AnalysisIssue(
                        rule_id='missing-alt-text',
                        severity='warning',
                        message='图片缺少替代文本',
                        line=i,
                        suggestion='为图片添加描述性替代文本，提高可访问性',
                        context=line[:100]
                    ))
        
        return issues
    
    def _check_tables(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查表格格式"""
        issues = []
        
        for i, line in enumerate(lines, 1):
            if '|' in line and line.strip().startswith('|'):
                # 检查分隔行
                if re.match(r'^\|[-:\s|]+\|$', line.strip()):
                    cells = line.strip().split('|')[1:-1]
                    for cell in cells:
                        cell = cell.strip()
                        if cell and not re.match(r'^[-:]+$', cell):
                            issues.append(AnalysisIssue(
                                rule_id='table-format',
                                severity='error',
                                message='表格分隔行格式错误',
                                line=i,
                                suggestion='分隔行应仅包含 -、: 和 | 字符',
                                context=line[:100]
                            ))
        
        return issues
    
    def _check_frontmatter(self, content: str) -> List[AnalysisIssue]:
        """检查Frontmatter"""
        issues = []
        
        if content.startswith('---'):
            parts = content.split('---', 2)
            if len(parts) >= 3:
                yaml_content = parts[1]
                # 简单的YAML格式检查
                for i, line in enumerate(yaml_content.split('\n'), 1):
                    if line.strip() and ':' not in line and not line.strip().startswith('#'):
                        if not line.strip().startswith('-'):
                            issues.append(AnalysisIssue(
                                rule_id='frontmatter-valid',
                                severity='warning',
                                message='Frontmatter可能包含无效的YAML格式',
                                line=i,
                                suggestion='确保使用 key: value 格式',
                                context=line[:100]
                            ))
        
        return issues
    
    def _check_readme_structure(self, lines: List[str]) -> List[AnalysisIssue]:
        """检查README结构"""
        issues = []
        content = '\n'.join(lines).lower()
        
        recommended_sections = [
            ('installation', '安装说明'),
            ('usage', '使用说明'),
            ('features', '功能特性'),
            ('contributing', '贡献指南'),
            ('license', '许可证')
        ]
        
        for section, cn_name in recommended_sections:
            if section not in content:
                issues.append(AnalysisIssue(
                    rule_id='readme-structure',
                    severity='info',
                    message=f'README 可能缺少 "{cn_name}" 章节',
                    suggestion=f'考虑添加 {cn_name} 章节以提高文档完整性',
                ))
        
        return issues
    
    def _generate_summary(self, result: AnalysisResult) -> str:
        """生成分析摘要"""
        if result.total_issues == 0:
            return "✅ 文档质量良好，未发现问题"
        
        parts = []
        if result.error_count > 0:
            parts.append(f"{result.error_count} 个错误")
        if result.warning_count > 0:
            parts.append(f"{result.warning_count} 个警告")
        if result.info_count > 0:
            parts.append(f"{result.info_count} 个提示")
        
        return f"发现 {'，'.join(parts)}，建议修复以提升文档质量"
