#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期权计算器 (Option Calculator)
一个完整的期权分析工具包，包含收益率计算和价格反推功能

主要功能:
- 期权收益率计算：根据期权价格计算年化收益率
- 期权价格计算：根据目标收益率反推期权价格
- 支持看涨和看跌期权
- 支持多种日期格式输入
- 双重目标收益率设置
- 交互式和命令行两种使用模式

作者: Apollo Yang
日期: 2025-12-04
版本: 2.0.0
"""

from .core import YieldCalculator, PriceCalculator, OptionType
from .utils import (
    calculate_days_to_expiry,
    calculate_annualized_yield,
    validate_positive_number,
    validate_positive_int,
    validate_yield,
    validate_date,
    format_currency,
    format_percentage
)

__version__ = "2.0.0"
__author__ = "Apollo Yang"
__email__ = "apollo@example.com"

__all__ = [
    # 核心计算器类
    "YieldCalculator",
    "PriceCalculator",
    "OptionType",
    
    # 工具函数
    "calculate_days_to_expiry",
    "calculate_annualized_yield",
    "validate_positive_number",
    "validate_positive_int", 
    "validate_yield",
    "validate_date",
    "format_currency",
    "format_percentage",
]