#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MarkdownMind Setup
"""

from setuptools import setup, find_packages
from pathlib import Path

# 读取README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding="utf-8") if readme_path.exists() else ""

setup(
    name="markdownmind",
    version="1.0.0",
    description="AI驱动的Markdown文档智能分析与优化引擎",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="MarkdownMind Team",
    author_email="",
    url="https://github.com/yourusername/markdownmind",
    packages=find_packages(),
    include_package_data=True,
    python_requires=">=3.8",
    install_requires=[
        "PyYAML>=6.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0",
            "pytest-cov>=4.0",
            "black>=22.0",
            "flake8>=5.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "markdownmind=main:main",
            "mdmind=main:main",
        ],
    },
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Topic :: Software Development :: Documentation",
        "Topic :: Text Processing :: Markup",
        "Topic :: Utilities",
    ],
    keywords="markdown documentation analysis optimization cli tool ai",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/markdownmind/issues",
        "Source": "https://github.com/yourusername/markdownmind",
    },
)
