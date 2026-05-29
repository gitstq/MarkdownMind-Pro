# -*- coding: utf-8 -*-
"""
TUI界面
Terminal User Interface

提供交互式终端用户界面。
"""

import sys
import os


class TUIApp:
    """TUI应用"""
    
    def __init__(self, config=None):
        self.config = config or {}
        self.running = False
    
    def run(self):
        """运行TUI应用"""
        self.running = True
        
        print("\n" + "="*60)
        print("🧠 MarkdownMind - AI驱动的Markdown文档智能分析引擎")
        print("="*60)
        print()
        print("正在启动交互式界面...")
        print()
        
        # 由于没有外部依赖，使用简单的命令行交互
        self._run_simple_cli()
    
    def _run_simple_cli(self):
        """运行简单的CLI交互"""
        while self.running:
            print("\n📋 主菜单")
            print("-" * 40)
            print("1. 🔍 分析Markdown文档")
            print("2. ✨ 优化Markdown文档")
            print("3. 📊 生成分析报告")
            print("4. ⚙️  设置")
            print("5. ❌ 退出")
            print()
            
            choice = input("请选择操作 (1-5): ").strip()
            
            if choice == '1':
                self._analyze_document()
            elif choice == '2':
                self._optimize_document()
            elif choice == '3':
                self._generate_report()
            elif choice == '4':
                self._show_settings()
            elif choice == '5':
                self._exit()
            else:
                print("⚠️  无效选择，请重试")
    
    def _analyze_document(self):
        """分析文档"""
        print("\n" + "="*60)
        print("🔍 分析Markdown文档")
        print("="*60)
        
        path = input("\n请输入Markdown文件或目录路径: ").strip()
        
        if not os.path.exists(path):
            print(f"❌ 路径不存在: {path}")
            return
        
        print(f"\n⏳ 正在分析: {path}")
        print("-" * 40)
        
        try:
            from core.analyzer import MarkdownAnalyzer
            analyzer = MarkdownAnalyzer(self.config, verbose=True)
            result = analyzer.analyze(path)
            
            print(f"\n✅ 分析完成!")
            print(f"📊 发现问题: {result.total_issues} 个")
            print(f"   ❌ 错误: {result.error_count}")
            print(f"   ⚠️  警告: {result.warning_count}")
            print(f"   ℹ️  提示: {result.info_count}")
            
            if result.issues:
                print("\n🔍 主要问题:")
                for i, issue in enumerate(result.issues[:5], 1):
                    emoji = {'error': '❌', 'warning': '⚠️', 'info': 'ℹ️'}.get(issue.severity, '•')
                    print(f"   {i}. {emoji} [{issue.rule_id}] 行{issue.line}: {issue.message[:50]}...")
                
                if len(result.issues) > 5:
                    print(f"   ... 还有 {len(result.issues) - 5} 个问题")
            else:
                print("\n✨ 文档质量良好，未发现问题!")
            
            save = input("\n是否保存详细报告? (y/n): ").strip().lower()
            if save == 'y':
                output = input("输出文件路径 (默认: analysis_result.md): ").strip()
                if not output:
                    output = "analysis_result.md"
                
                with open(output, 'w', encoding='utf-8') as f:
                    f.write(result.to_format('markdown'))
                print(f"✅ 报告已保存: {output}")
                
        except Exception as e:
            print(f"❌ 分析失败: {e}")
    
    def _optimize_document(self):
        """优化文档"""
        print("\n" + "="*60)
        print("✨ 优化Markdown文档")
        print("="*60)
        
        path = input("\n请输入Markdown文件路径: ").strip()
        
        if not os.path.exists(path):
            print(f"❌ 文件不存在: {path}")
            return
        
        output = input("输出文件路径 (默认: optimized.md): ").strip()
        if not output:
            output = "optimized.md"
        
        print("\n优化级别:")
        print("  1. safe    - 安全优化（仅修复明显问题）")
        print("  2. normal  - 标准优化（推荐）")
        print("  3. aggressive - 激进优化（可能改变结构）")
        
        level_choice = input("请选择优化级别 (1-3, 默认: 2): ").strip()
        level_map = {'1': 'safe', '2': 'normal', '3': 'aggressive'}
        level = level_map.get(level_choice, 'normal')
        
        print(f"\n⏳ 正在优化: {path}")
        print(f"   优化级别: {level}")
        print("-" * 40)
        
        try:
            from core.optimizer import MarkdownOptimizer
            optimizer = MarkdownOptimizer(self.config, verbose=True)
            result = optimizer.optimize(path, output, fix_level=level)
            
            print(f"\n✅ 优化完成!")
            print(f"📄 输出文件: {result.output_path}")
            print(f"🔧 应用优化: {result.changes_count} 处")
            
            if result.changes:
                print("\n📋 优化详情:")
                for change in result.changes[:10]:
                    emoji = {'fix': '🔧', 'improve': '✨', 'format': '🎨'}.get(change.type, '•')
                    print(f"   {emoji} {change.description}")
                
                if len(result.changes) > 10:
                    print(f"   ... 还有 {len(result.changes) - 10} 处优化")
                    
        except Exception as e:
            print(f"❌ 优化失败: {e}")
    
    def _generate_report(self):
        """生成报告"""
        print("\n" + "="*60)
        print("📊 生成分析报告")
        print("="*60)
        
        path = input("\n请输入Markdown文件或目录路径: ").strip()
        
        if not os.path.exists(path):
            print(f"❌ 路径不存在: {path}")
            return
        
        print("\n报告格式:")
        print("  1. html     - HTML格式（美观，推荐）")
        print("  2. json     - JSON格式（便于程序处理）")
        print("  3. markdown - Markdown格式")
        
        format_choice = input("请选择报告格式 (1-3, 默认: 1): ").strip()
        format_map = {'1': 'html', '2': 'json', '3': 'markdown'}
        format_type = format_map.get(format_choice, 'html')
        
        output = input("输出目录 (默认: markdownmind-report): ").strip()
        if not output:
            output = "markdownmind-report"
        
        print(f"\n⏳ 正在生成报告...")
        print("-" * 40)
        
        try:
            from core.analyzer import MarkdownAnalyzer
            from core.reporter import ReportGenerator
            
            analyzer = MarkdownAnalyzer(self.config, verbose=True)
            reporter = ReportGenerator(self.config)
            
            result = analyzer.analyze(path)
            report_path = reporter.generate(result, output, format=format_type)
            
            print(f"\n✅ 报告生成完成!")
            print(f"📄 报告路径: {report_path}")
            print(f"📊 文档评分: {self._calculate_score(result)} / 100")
            
        except Exception as e:
            print(f"❌ 报告生成失败: {e}")
    
    def _calculate_score(self, result) -> int:
        """计算文档质量评分"""
        base_score = 100
        base_score -= result.error_count * 10
        base_score -= result.warning_count * 3
        base_score -= result.info_count * 1
        return max(0, base_score)
    
    def _show_settings(self):
        """显示设置"""
        print("\n" + "="*60)
        print("⚙️  设置")
        print("="*60)
        print()
        print("当前配置:")
        print(f"  配置文件: {self.config.config_path if hasattr(self.config, 'config_path') else '默认'}")
        print()
        print("提示: 编辑 .markdownmind.yml 文件可自定义配置")
        input("\n按回车键返回主菜单...")
    
    def _exit(self):
        """退出应用"""
        print("\n👋 感谢使用 MarkdownMind!")
        print("   让每一篇文档都更出色\n")
        self.running = False
