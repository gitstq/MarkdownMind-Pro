# -*- coding: utf-8 -*-
"""
Markdown文档优化器
Markdown Document Optimizer

自动优化Markdown文档结构、格式和内容。
"""

import re
from pathlib import Path
from typing import List, Dict, Any
from dataclasses import dataclass, field


@dataclass
class OptimizationChange:
    """优化变更记录"""
    type: str  # fix, improve, format
    description: str
    line_before: int = 0
    line_after: int = 0
    original: str = ""
    optimized: str = ""


@dataclass
class OptimizationResult:
    """优化结果"""
    input_path: str
    output_path: str
    changes_count: int = 0
    changes: List[OptimizationChange] = field(default_factory=list)
    summary: str = ""


class MarkdownOptimizer:
    """Markdown文档优化器"""
    
    def __init__(self, config=None, verbose=False):
        self.config = config or {}
        self.verbose = verbose
    
    def optimize(self, path: str, output_path: str, fix_level: str = 'normal',
                 preserve_comments: bool = False) -> OptimizationResult:
        """优化Markdown文档"""
        input_path = Path(path)
        
        if not input_path.exists():
            raise FileNotFoundError(f"文件不存在: {path}")
        
        content = input_path.read_text(encoding='utf-8')
        changes = []
        
        # 根据优化级别执行不同的优化
        if fix_level in ['safe', 'normal', 'aggressive']:
            content, new_changes = self._fix_basic_issues(content)
            changes.extend(new_changes)
        
        if fix_level in ['normal', 'aggressive']:
            content, new_changes = self._improve_structure(content)
            changes.extend(new_changes)
            
            content, new_changes = self._optimize_formatting(content)
            changes.extend(new_changes)
        
        if fix_level == 'aggressive':
            content, new_changes = self._aggressive_optimizations(content, preserve_comments)
            changes.extend(new_changes)
        
        # 写入优化后的文件
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(content, encoding='utf-8')
        
        result = OptimizationResult(
            input_path=str(input_path),
            output_path=str(output_file),
            changes_count=len(changes),
            changes=changes,
            summary=f"应用了 {len(changes)} 处优化"
        )
        
        return result
    
    def _fix_basic_issues(self, content: str) -> tuple:
        """修复基础问题"""
        changes = []
        original = content
        
        # 1. 移除行尾空格
        lines = content.split('\n')
        new_lines = []
        for i, line in enumerate(lines):
            stripped = line.rstrip()
            if stripped != line:
                changes.append(OptimizationChange(
                    type='fix',
                    description='移除行尾空格',
                    line_before=i + 1,
                    line_after=i + 1
                ))
            new_lines.append(stripped)
        content = '\n'.join(new_lines)
        
        # 2. 确保文件末尾有空行
        if not content.endswith('\n'):
            content += '\n'
            changes.append(OptimizationChange(
                type='fix',
                description='添加文件末尾空行',
                line_before=len(lines),
                line_after=len(lines) + 1
            ))
        
        # 3. 标准化标题格式
        content = self._normalize_headings(content, changes)
        
        # 4. 修复代码块格式
        content = self._fix_code_blocks(content, changes)
        
        return content, changes
    
    def _normalize_headings(self, content: str, changes: List[OptimizationChange]) -> str:
        """标准化标题格式"""
        lines = content.split('\n')
        new_lines = []
        
        for i, line in enumerate(lines):
            # 确保标题后有空格
            match = re.match(r'^(#{1,6})([^\s#])', line)
            if match:
                new_line = f"{match.group(1)} {match.group(2)}{line[len(match.group(0)):]}"
                changes.append(OptimizationChange(
                    type='format',
                    description='标准化标题格式（添加空格）',
                    line_before=i + 1,
                    line_after=i + 1,
                    original=line,
                    optimized=new_line
                ))
                line = new_line
            
            new_lines.append(line)
        
        return '\n'.join(new_lines)
    
    def _fix_code_blocks(self, content: str, changes: List[OptimizationChange]) -> str:
        """修复代码块格式"""
        # 确保代码块语言标识小写
        pattern = r'```(\w+)'
        
        def lower_lang(match):
            return f'```{match.group(1).lower()}'
        
        new_content = re.sub(pattern, lower_lang, content)
        
        if new_content != content:
            changes.append(OptimizationChange(
                type='format',
                description='标准化代码块语言标识为小写'
            ))
        
        return new_content
    
    def _improve_structure(self, content: str) -> tuple:
        """改进文档结构"""
        changes = []
        
        # 1. 添加目录（如果文档较长且有多个标题）
        lines = content.split('\n')
        headings = [l for l in lines if re.match(r'^#{2,6}\s', l)]
        
        if len(headings) >= 3 and not re.search(r'^\s*#{1,6}\s+目录|Table of Contents|^\[TOC\]', content, re.IGNORECASE | re.MULTILINE):
            toc = self._generate_toc(headings)
            # 在第一个H1或文档开头插入目录
            h1_match = re.search(r'^(#{1}\s+.+)$', content, re.MULTILINE)
            if h1_match:
                insert_pos = content.find(h1_match.group(0)) + len(h1_match.group(0))
                content = content[:insert_pos] + '\n\n' + toc + content[insert_pos:]
            else:
                content = toc + '\n\n' + content
            
            changes.append(OptimizationChange(
                type='improve',
                description='自动生成文档目录'
            ))
        
        # 2. 优化列表格式
        content = self._optimize_lists(content, changes)
        
        # 3. 优化表格格式
        content = self._optimize_tables(content, changes)
        
        return content, changes
    
    def _generate_toc(self, headings: List[str]) -> str:
        """生成目录"""
        toc_lines = ['## 📑 目录', '']
        
        for heading in headings:
            match = re.match(r'^(#{2,6})\s+(.+)$', heading)
            if match:
                level = len(match.group(1)) - 1  # H2 = 1 indent
                title = match.group(2).strip()
                # 生成锚点链接
                anchor = re.sub(r'[^\w\s-]', '', title).lower()
                anchor = re.sub(r'\s+', '-', anchor)
                indent = '  ' * (level - 1)
                toc_lines.append(f"{indent}- [{title}](#{anchor})")
        
        return '\n'.join(toc_lines)
    
    def _optimize_lists(self, content: str, changes: List[OptimizationChange]) -> str:
        """优化列表格式"""
        lines = content.split('\n')
        new_lines = []
        prev_was_list = False
        
        for i, line in enumerate(lines):
            is_list = re.match(r'^(\s*)[-*+]\s', line) or re.match(r'^(\s*)\d+\.\s', line)
            
            # 在列表前后添加空行
            if is_list and not prev_was_list and i > 0 and new_lines and new_lines[-1].strip():
                new_lines.append('')
                changes.append(OptimizationChange(
                    type='format',
                    description='在列表前添加空行',
                    line_before=i + 1
                ))
            
            new_lines.append(line)
            prev_was_list = is_list
        
        return '\n'.join(new_lines)
    
    def _optimize_tables(self, content: str, changes: List[OptimizationChange]) -> str:
        """优化表格格式"""
        lines = content.split('\n')
        new_lines = []
        in_table = False
        table_lines = []
        
        for i, line in enumerate(lines):
            if '|' in line:
                table_lines.append(line)
                in_table = True
            else:
                if in_table and table_lines:
                    # 处理表格
                    optimized_table = self._format_table(table_lines)
                    new_lines.extend(optimized_table)
                    if optimized_table != table_lines:
                        changes.append(OptimizationChange(
                            type='format',
                            description='优化表格对齐',
                            line_before=i - len(table_lines) + 1
                        ))
                    table_lines = []
                in_table = False
                new_lines.append(line)
        
        # 处理最后一个表格
        if table_lines:
            optimized_table = self._format_table(table_lines)
            new_lines.extend(optimized_table)
        
        return '\n'.join(new_lines)
    
    def _format_table(self, table_lines: List[str]) -> List[str]:
        """格式化表格"""
        if len(table_lines) < 2:
            return table_lines
        
        # 解析表格
        rows = []
        for line in table_lines:
            cells = [cell.strip() for cell in line.split('|')[1:-1]]
            rows.append(cells)
        
        if not rows:
            return table_lines
        
        # 计算每列最大宽度
        col_count = max(len(row) for row in rows)
        col_widths = [0] * col_count
        
        for row in rows:
            for i, cell in enumerate(row):
                col_widths[i] = max(col_widths[i], len(cell))
        
        # 重新格式化
        new_lines = []
        for i, row in enumerate(rows):
            formatted_cells = []
            for j, cell in enumerate(row):
                if i == 1:  # 分隔行
                    formatted_cells.append('-' * max(3, col_widths[j]))
                else:
                    formatted_cells.append(cell.ljust(col_widths[j]))
            
            # 补齐缺失的单元格
            while len(formatted_cells) < col_count:
                if i == 1:
                    formatted_cells.append('-' * 3)
                else:
                    formatted_cells.append('')
            
            new_lines.append('| ' + ' | '.join(formatted_cells) + ' |')
        
        return new_lines
    
    def _optimize_formatting(self, content: str) -> tuple:
        """优化格式"""
        changes = []
        
        # 1. 标准化强调标记
        # 将 **text** 和 __text__ 统一为 **text**
        content = re.sub(r'__(.+?)__', r'**\1**', content)
        
        # 将 *text* 和 _text_ 统一为 *text*
        content = re.sub(r'_(.+?)_', r'*\1*', content)
        
        changes.append(OptimizationChange(
            type='format',
            description='标准化强调标记'
        ))
        
        # 2. 优化链接格式
        # 将URL转换为链接
        url_pattern = r'(?<![\[\(])(https?://[^\s\)]+)'
        
        def make_link(match):
            url = match.group(1)
            # 截断过长的URL显示
            display = url if len(url) < 50 else url[:47] + '...'
            return f'[{display}]({url})'
        
        content = re.sub(url_pattern, make_link, content)
        
        changes.append(OptimizationChange(
            type='improve',
            description='将裸URL转换为链接'
        ))
        
        # 3. 优化代码内联格式
        # 确保代码前后有空格
        content = re.sub(r'([^`\s])`([^`]+)`', r'\1 `\2`', content)
        content = re.sub(r'`([^`]+)`([^`\s])', r'`\1` \2', content)
        
        return content, changes
    
    def _aggressive_optimizations(self, content: str, preserve_comments: bool) -> tuple:
        """激进优化"""
        changes = []
        
        # 1. 合并连续的空白行
        original = content
        content = re.sub(r'\n{3,}', '\n\n', content)
        if content != original:
            changes.append(OptimizationChange(
                type='format',
                description='合并连续空白行'
            ))
        
        # 2. 移除HTML注释（可选）
        if not preserve_comments:
            original = content
            content = re.sub(r'<!--[\s\S]*?-->', '', content)
            if content != original:
                changes.append(OptimizationChange(
                    type='format',
                    description='移除HTML注释'
                ))
        
        # 3. 优化标题层级
        content = self._optimize_heading_levels(content, changes)
        
        return content, changes
    
    def _optimize_heading_levels(self, content: str, changes: List[OptimizationChange]) -> str:
        """优化标题层级"""
        lines = content.split('\n')
        
        # 检查是否从H1开始
        has_h1 = any(re.match(r'^#\s', line) for line in lines)
        
        if not has_h1:
            # 如果第一个标题是H2或更低，尝试提升层级
            new_lines = []
            adjusted = False
            
            for line in lines:
                match = re.match(r'^(#{2,6})(\s+.+)$', line)
                if match and not adjusted:
                    new_level = '#' * (len(match.group(1)) - 1)
                    new_line = f"{new_level}{match.group(2)}"
                    new_lines.append(new_line)
                    adjusted = True
                    changes.append(OptimizationChange(
                        type='improve',
                        description='提升标题层级（添加H1）'
                    ))
                else:
                    new_lines.append(line)
            
            content = '\n'.join(new_lines)
        
        return content
