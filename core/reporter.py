# -*- coding: utf-8 -*-
"""
报告生成器
Report Generator

生成美观的分析报告，支持HTML、JSON、Markdown格式。
"""

import json
import os
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

from core.analyzer import AnalysisResult


class ReportGenerator:
    """报告生成器"""
    
    def __init__(self, config=None, theme='auto'):
        self.config = config or {}
        self.theme = theme
    
    def generate(self, analysis_result: AnalysisResult, output_dir: str, format: str = 'html') -> str:
        """生成报告"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if format == 'html':
            return self._generate_html(analysis_result, output_path)
        elif format == 'json':
            return self._generate_json(analysis_result, output_path)
        elif format == 'markdown':
            return self._generate_markdown(analysis_result, output_path)
        else:
            raise ValueError(f"不支持的格式: {format}")
    
    def _generate_html(self, result: AnalysisResult, output_path: Path) -> str:
        """生成HTML报告"""
        html_content = self._build_html_template(result)
        
        report_file = output_path / 'report.html'
        report_file.write_text(html_content, encoding='utf-8')
        
        return str(report_file)
    
    def _build_html_template(self, result: AnalysisResult) -> str:
        """构建HTML模板"""
        severity_colors = {
            'error': '#ef4444',
            'warning': '#f59e0b',
            'info': '#3b82f6'
        }
        
        severity_icons = {
            'error': '❌',
            'warning': '⚠️',
            'info': 'ℹ️'
        }
        
        # 生成问题列表HTML
        issues_html = ""
        for issue in result.issues:
            color = severity_colors.get(issue.severity, '#6b7280')
            icon = severity_icons.get(issue.severity, '•')
            
            context_html = ""
            if issue.context:
                context_html = f'<pre class="context"><code>{self._escape_html(issue.context)}</code></pre>'
            
            suggestion_html = ""
            if issue.suggestion:
                suggestion_html = f'<p class="suggestion">💡 {self._escape_html(issue.suggestion)}</p>'
            
            issues_html += f"""
            <div class="issue" style="border-left-color: {color}">
                <div class="issue-header">
                    <span class="severity-badge" style="background-color: {color}">{icon} {issue.severity.upper()}</span>
                    <span class="rule-id">{issue.rule_id}</span>
                    <span class="location">行 {issue.line}</span>
                </div>
                <p class="message">{self._escape_html(issue.message)}</p>
                {suggestion_html}
                {context_html}
            </div>
            """
        
        if not issues_html:
            issues_html = '<div class="no-issues">✅ 未发现任何问题，文档质量良好！</div>'
        
        # 生成指标卡片
        metrics_html = ""
        for key, value in result.metrics.items():
            metrics_html += f"""
            <div class="metric-card">
                <div class="metric-value">{value}</div>
                <div class="metric-label">{self._format_metric_name(key)}</div>
            </div>
            """
        
        # 确定主题
        is_dark = self.theme == 'dark' or (self.theme == 'auto' and self._detect_dark_mode())
        theme_class = 'dark' if is_dark else 'light'
        
        return f"""<!DOCTYPE html>
<html lang="zh-CN" class="{theme_class}">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>MarkdownMind 分析报告</title>
    <style>
        :root {{
            --bg-primary: #ffffff;
            --bg-secondary: #f8fafc;
            --bg-card: #ffffff;
            --text-primary: #1e293b;
            --text-secondary: #64748b;
            --border-color: #e2e8f0;
            --shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        
        .dark {{
            --bg-primary: #0f172a;
            --bg-secondary: #1e293b;
            --bg-card: #334155;
            --text-primary: #f1f5f9;
            --text-secondary: #94a3b8;
            --border-color: #475569;
            --shadow: 0 1px 3px rgba(0,0,0,0.3);
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
            background-color: var(--bg-primary);
            color: var(--text-primary);
            line-height: 1.6;
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }}
        
        header {{
            text-align: center;
            padding: 3rem 0;
            border-bottom: 1px solid var(--border-color);
            margin-bottom: 2rem;
        }}
        
        .logo {{
            font-size: 3rem;
            margin-bottom: 0.5rem;
        }}
        
        h1 {{
            font-size: 2rem;
            margin-bottom: 0.5rem;
        }}
        
        .subtitle {{
            color: var(--text-secondary);
            font-size: 1.1rem;
        }}
        
        .file-path {{
            font-family: 'Monaco', 'Consolas', monospace;
            background: var(--bg-secondary);
            padding: 0.5rem 1rem;
            border-radius: 6px;
            display: inline-block;
            margin-top: 1rem;
            font-size: 0.9rem;
        }}
        
        .summary-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        
        .summary-card {{
            background: var(--bg-card);
            border-radius: 12px;
            padding: 1.5rem;
            text-align: center;
            box-shadow: var(--shadow);
            border: 1px solid var(--border-color);
        }}
        
        .summary-card.error {{
            border-top: 4px solid #ef4444;
        }}
        
        .summary-card.warning {{
            border-top: 4px solid #f59e0b;
        }}
        
        .summary-card.info {{
            border-top: 4px solid #3b82f6;
        }}
        
        .summary-card.success {{
            border-top: 4px solid #22c55e;
        }}
        
        .summary-number {{
            font-size: 2.5rem;
            font-weight: bold;
            margin-bottom: 0.5rem;
        }}
        
        .summary-card.error .summary-number {{
            color: #ef4444;
        }}
        
        .summary-card.warning .summary-number {{
            color: #f59e0b;
        }}
        
        .summary-card.info .summary-number {{
            color: #3b82f6;
        }}
        
        .summary-card.success .summary-number {{
            color: #22c55e;
        }}
        
        .summary-label {{
            color: var(--text-secondary);
            font-size: 0.9rem;
        }}
        
        .metrics-section {{
            margin-bottom: 2rem;
        }}
        
        .section-title {{
            font-size: 1.5rem;
            margin-bottom: 1rem;
            padding-bottom: 0.5rem;
            border-bottom: 2px solid var(--border-color);
        }}
        
        .metrics-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 1rem;
        }}
        
        .metric-card {{
            background: var(--bg-card);
            border-radius: 8px;
            padding: 1rem;
            text-align: center;
            border: 1px solid var(--border-color);
        }}
        
        .metric-value {{
            font-size: 1.5rem;
            font-weight: bold;
            color: #3b82f6;
        }}
        
        .metric-label {{
            font-size: 0.85rem;
            color: var(--text-secondary);
            margin-top: 0.25rem;
        }}
        
        .issues-section {{
            margin-top: 2rem;
        }}
        
        .issue {{
            background: var(--bg-card);
            border-radius: 8px;
            padding: 1rem;
            margin-bottom: 1rem;
            border-left: 4px solid;
            box-shadow: var(--shadow);
        }}
        
        .issue-header {{
            display: flex;
            align-items: center;
            gap: 0.5rem;
            margin-bottom: 0.5rem;
            flex-wrap: wrap;
        }}
        
        .severity-badge {{
            padding: 0.25rem 0.5rem;
            border-radius: 4px;
            font-size: 0.75rem;
            font-weight: bold;
            color: white;
        }}
        
        .rule-id {{
            font-family: monospace;
            font-size: 0.85rem;
            color: var(--text-secondary);
            background: var(--bg-secondary);
            padding: 0.25rem 0.5rem;
            border-radius: 4px;
        }}
        
        .location {{
            font-size: 0.85rem;
            color: var(--text-secondary);
        }}
        
        .message {{
            margin-bottom: 0.5rem;
        }}
        
        .suggestion {{
            color: #059669;
            font-size: 0.9rem;
            margin-top: 0.5rem;
        }}
        
        .context {{
            background: var(--bg-secondary);
            padding: 0.75rem;
            border-radius: 4px;
            margin-top: 0.5rem;
            overflow-x: auto;
        }}
        
        .context code {{
            font-family: 'Monaco', 'Consolas', monospace;
            font-size: 0.85rem;
        }}
        
        .no-issues {{
            text-align: center;
            padding: 3rem;
            background: var(--bg-card);
            border-radius: 12px;
            font-size: 1.2rem;
            color: #22c55e;
        }}
        
        footer {{
            text-align: center;
            padding: 2rem;
            color: var(--text-secondary);
            border-top: 1px solid var(--border-color);
            margin-top: 2rem;
        }}
        
        @media (max-width: 768px) {{
            .container {{
                padding: 1rem;
            }}
            
            .summary-cards {{
                grid-template-columns: repeat(2, 1fr);
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <div class="logo">🧠</div>
            <h1>MarkdownMind 分析报告</h1>
            <p class="subtitle">AI驱动的Markdown文档智能分析</p>
            <div class="file-path">{self._escape_html(result.file_path)}</div>
        </header>
        
        <div class="summary-cards">
            <div class="summary-card error">
                <div class="summary-number">{result.error_count}</div>
                <div class="summary-label">错误</div>
            </div>
            <div class="summary-card warning">
                <div class="summary-number">{result.warning_count}</div>
                <div class="summary-label">警告</div>
            </div>
            <div class="summary-card info">
                <div class="summary-number">{result.info_count}</div>
                <div class="summary-label">提示</div>
            </div>
            <div class="summary-card {'success' if result.total_issues == 0 else 'info'}">
                <div class="summary-number">{result.total_issues}</div>
                <div class="summary-label">总计</div>
            </div>
        </div>
        
        <div class="metrics-section">
            <h2 class="section-title">📈 文档指标</h2>
            <div class="metrics-grid">
                {metrics_html}
            </div>
        </div>
        
        <div class="issues-section">
            <h2 class="section-title">🔍 详细分析</h2>
            {issues_html}
        </div>
        
        <footer>
            <p>由 MarkdownMind v1.0.0 生成 · {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </footer>
    </div>
</body>
</html>"""
    
    def _generate_json(self, result: AnalysisResult, output_path: Path) -> str:
        """生成JSON报告"""
        report_data = {
            'generated_at': datetime.now().isoformat(),
            'tool': 'MarkdownMind',
            'version': '1.0.0',
            'analysis': {
                'file_path': result.file_path,
                'total_issues': result.total_issues,
                'error_count': result.error_count,
                'warning_count': result.warning_count,
                'info_count': result.info_count,
                'metrics': result.metrics,
                'summary': result.summary,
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
                    for i in result.issues
                ]
            }
        }
        
        report_file = output_path / 'report.json'
        report_file.write_text(json.dumps(report_data, ensure_ascii=False, indent=2), encoding='utf-8')
        
        return str(report_file)
    
    def _generate_markdown(self, result: AnalysisResult, output_path: Path) -> str:
        """生成Markdown报告"""
        lines = [
            "# 📊 MarkdownMind 分析报告",
            "",
            f"**分析时间**: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"**分析文件**: `{result.file_path}`",
            "",
            "## 📋 问题汇总",
            "",
            f"| 类型 | 数量 |",
            f"|------|------|",
            f"| ❌ 错误 | {result.error_count} |",
            f"| ⚠️ 警告 | {result.warning_count} |",
            f"| ℹ️ 提示 | {result.info_count} |",
            f"| **总计** | **{result.total_issues}** |",
            "",
            "## 📈 文档指标",
            "",
        ]
        
        for key, value in result.metrics.items():
            lines.append(f"- **{self._format_metric_name(key)}**: {value}")
        
        if result.issues:
            lines.extend([
                "",
                "## 🔍 详细问题",
                "",
            ])
            
            severity_emoji = {'error': '❌', 'warning': '⚠️', 'info': 'ℹ️'}
            
            for issue in result.issues:
                emoji = severity_emoji.get(issue.severity, '•')
                lines.append(f"### {emoji} {issue.rule_id} ({issue.severity.upper()})")
                lines.append(f"**位置**: 行 {issue.line}")
                lines.append(f"**问题**: {issue.message}")
                if issue.suggestion:
                    lines.append(f"**建议**: {issue.suggestion}")
                if issue.context:
                    lines.append(f"```markdown\n{issue.context}\n```")
                lines.append("")
        
        report_file = output_path / 'report.md'
        report_file.write_text('\n'.join(lines), encoding='utf-8')
        
        return str(report_file)
    
    def _escape_html(self, text: str) -> str:
        """转义HTML特殊字符"""
        return (text
                .replace('&', '&amp;')
                .replace('<', '&lt;')
                .replace('>', '&gt;')
                .replace('"', '&quot;'))
    
    def _format_metric_name(self, key: str) -> str:
        """格式化指标名称"""
        name_map = {
            'line_count': '总行数',
            'char_count': '字符数',
            'word_count': '词数',
            'heading_count': '标题数',
            'code_block_count': '代码块数',
            'link_count': '链接数',
            'image_count': '图片数',
            'table_row_count': '表格行数',
            'avg_words_per_line': '平均每行词数',
            'files_analyzed': '分析文件数',
            'total_lines': '总行数',
            'total_words': '总词数'
        }
        return name_map.get(key, key.replace('_', ' ').title())
    
    def _detect_dark_mode(self) -> bool:
        """检测系统是否使用深色模式"""
        # 简化处理，默认浅色
        return False
