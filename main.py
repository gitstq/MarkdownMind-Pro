#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MarkdownMind - AI驱动的Markdown文档智能分析与优化引擎
MarkdownMind - AI-Powered Markdown Document Intelligence Analysis & Optimization Engine

A lightweight, zero-dependency CLI tool for analyzing, optimizing, and enhancing
Markdown documentation with intelligent insights.
"""

import argparse
import sys
import os
from pathlib import Path

from core.analyzer import MarkdownAnalyzer
from core.optimizer import MarkdownOptimizer
from core.reporter import ReportGenerator
from ui.tui import TUIApp
from utils.config import Config

__version__ = "1.0.0"
__author__ = "MarkdownMind Team"


def create_parser():
    """Create command line argument parser."""
    parser = argparse.ArgumentParser(
        prog='markdownmind',
        description='🧠 MarkdownMind - AI-Powered Markdown Document Intelligence Engine',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s analyze README.md              # 分析单个文档
  %(prog)s analyze docs/                  # 分析整个文档目录
  %(prog)s optimize README.md --output optimized.md  # 优化文档
  %(prog)s report docs/ --format html     # 生成HTML报告
  %(prog)s tui                            # 启动交互式TUI界面
        """
    )
    
    parser.add_argument(
        '-v', '--version',
        action='version',
        version=f'%(prog)s {__version__}'
    )
    
    parser.add_argument(
        '-c', '--config',
        type=str,
        default='.markdownmind.yml',
        help='配置文件路径 (默认: .markdownmind.yml)'
    )
    
    parser.add_argument(
        '--verbose', '-V',
        action='store_true',
        help='显示详细输出'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='可用命令')
    
    # analyze command
    analyze_parser = subparsers.add_parser(
        'analyze',
        help='分析Markdown文档',
        description='分析Markdown文档的健康度、结构和质量'
    )
    analyze_parser.add_argument(
        'path',
        type=str,
        help='Markdown文件或目录路径'
    )
    analyze_parser.add_argument(
        '--rules', '-r',
        type=str,
        nargs='+',
        default=[],
        help='启用的规则列表 (默认: 全部)'
    )
    analyze_parser.add_argument(
        '--exclude', '-e',
        type=str,
        nargs='+',
        default=[],
        help='排除的规则列表'
    )
    analyze_parser.add_argument(
        '--output', '-o',
        type=str,
        help='输出结果到文件'
    )
    analyze_parser.add_argument(
        '--format', '-f',
        type=str,
        choices=['json', 'yaml', 'markdown'],
        default='markdown',
        help='输出格式 (默认: markdown)'
    )
    
    # optimize command
    optimize_parser = subparsers.add_parser(
        'optimize',
        help='优化Markdown文档',
        description='自动优化Markdown文档结构和内容'
    )
    optimize_parser.add_argument(
        'path',
        type=str,
        help='Markdown文件路径'
    )
    optimize_parser.add_argument(
        '--output', '-o',
        type=str,
        required=True,
        help='优化后的输出文件路径'
    )
    optimize_parser.add_argument(
        '--fix-level',
        type=str,
        choices=['safe', 'normal', 'aggressive'],
        default='normal',
        help='优化强度级别 (默认: normal)'
    )
    optimize_parser.add_argument(
        '--preserve-comments',
        action='store_true',
        help='保留HTML注释'
    )
    
    # report command
    report_parser = subparsers.add_parser(
        'report',
        help='生成分析报告',
        description='生成文档分析报告'
    )
    report_parser.add_argument(
        'path',
        type=str,
        help='Markdown文件或目录路径'
    )
    report_parser.add_argument(
        '--output', '-o',
        type=str,
        default='markdownmind-report',
        help='报告输出目录 (默认: markdownmind-report)'
    )
    report_parser.add_argument(
        '--format',
        type=str,
        choices=['html', 'json', 'markdown'],
        default='html',
        help='报告格式 (默认: html)'
    )
    report_parser.add_argument(
        '--theme',
        type=str,
        choices=['light', 'dark', 'auto'],
        default='auto',
        help='报告主题 (默认: auto)'
    )
    
    # tui command
    tui_parser = subparsers.add_parser(
        'tui',
        help='启动TUI界面',
        description='启动交互式终端用户界面'
    )
    
    # init command
    init_parser = subparsers.add_parser(
        'init',
        help='初始化配置文件',
        description='在当前目录创建默认配置文件'
    )
    init_parser.add_argument(
        '--force', '-f',
        action='store_true',
        help='强制覆盖已有配置文件'
    )
    
    return parser


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    try:
        # Load configuration
        config = Config(args.config if os.path.exists(args.config) else None)
        
        if args.command == 'analyze':
            analyzer = MarkdownAnalyzer(config, verbose=args.verbose)
            result = analyzer.analyze(args.path, rules=args.rules, exclude=args.exclude)
            
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(result.to_format(args.format))
                print(f"✅ 分析结果已保存到: {args.output}")
            else:
                print(result.to_format(args.format))
                
        elif args.command == 'optimize':
            optimizer = MarkdownOptimizer(config, verbose=args.verbose)
            result = optimizer.optimize(
                args.path,
                output_path=args.output,
                fix_level=args.fix_level,
                preserve_comments=args.preserve_comments
            )
            print(f"✅ 文档已优化并保存到: {args.output}")
            print(f"📊 应用了 {result.changes_count} 处优化")
            
        elif args.command == 'report':
            analyzer = MarkdownAnalyzer(config, verbose=args.verbose)
            reporter = ReportGenerator(config, theme=args.theme)
            
            analysis_result = analyzer.analyze(args.path)
            report_path = reporter.generate(analysis_result, args.output, format=args.format)
            
            print(f"✅ 报告已生成: {report_path}")
            
        elif args.command == 'tui':
            app = TUIApp(config)
            app.run()
            
        elif args.command == 'init':
            config_path = Path('.markdownmind.yml')
            if config_path.exists() and not args.force:
                print("⚠️  配置文件已存在，使用 --force 覆盖")
                sys.exit(1)
            
            Config.create_default(config_path)
            print(f"✅ 配置文件已创建: {config_path}")
            
    except KeyboardInterrupt:
        print("\n\n👋 再见!")
        sys.exit(0)
    except Exception as e:
        print(f"❌ 错误: {e}", file=sys.stderr)
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == '__main__':
    main()
