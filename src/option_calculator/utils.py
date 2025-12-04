#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期权计算器公共工具函数
包含日期处理、输入验证、用户交互等通用功能

作者: Apollo Yang
日期: 2025-12-04
"""

import datetime
from typing import Tuple, Any, Callable, Optional


def calculate_days_to_expiry(expiry_date: str) -> int:
    """
    计算到期天数，支持多种日期格式
    
    Args:
        expiry_date: 到期日期，支持格式：
                   - 绝对日期：YYYY-MM-DD (如：2026-01-02)
                   - 相对天数：Xd (如：7d, 30d)
                   - 相对月数：Xm (如：1m, 3m)
                   - 相对年数：Xy (如：1y, 2y)
        
    Returns:
        到期天数
    """
    expiry_date = expiry_date.strip().lower()
    
    try:
        # 处理相对日期格式
        if expiry_date.endswith('d'):
            # 天数格式：7d, 30d
            days = int(expiry_date[:-1])
            if days <= 0:
                raise ValueError("天数必须大于0")
            return days
            
        elif expiry_date.endswith('m'):
            # 月数格式：1m, 3m
            months = int(expiry_date[:-1])
            if months <= 0:
                raise ValueError("月数必须大于0")
            # 按30天/月计算
            return months * 30
            
        elif expiry_date.endswith('y'):
            # 年数格式：1y, 2y
            years = int(expiry_date[:-1])
            if years <= 0:
                raise ValueError("年数必须大于0")
            # 按365天/年计算
            return years * 365
            
        else:
            # 绝对日期格式：YYYY-MM-DD
            expiry = datetime.datetime.strptime(expiry_date, "%Y-%m-%d")
            today = datetime.datetime.now()
            days = (expiry - today).days
            if days <= 0:
                raise ValueError("到期日期必须在未来")
            return days
            
    except ValueError as e:
        if "time data" in str(e):
            raise ValueError("日期格式错误，支持格式：YYYY-MM-DD、7d、1m、1y")
        else:
            raise ValueError(str(e))


def calculate_annualized_yield(profit: float, invested_capital: float, days: int, days_per_year: int = 365) -> float:
    """
    计算年化收益率
    
    Args:
        profit: 收益金额
        invested_capital: 投入资本
        days: 持有天数
        days_per_year: 每年天数（默认365）
        
    Returns:
        年化收益率（小数形式）
    """
    if invested_capital <= 0:
        raise ValueError("投入资本必须大于0")
    if days <= 0:
        raise ValueError("持有天数必须大于0")
    
    return (profit / invested_capital) * (days_per_year / days)


# 验证函数
def validate_positive_number(value: float) -> Tuple[bool, str]:
    """验证正数"""
    if value <= 0:
        return False, "数值必须大于0"
    return True, ""


def validate_positive_int(value: int) -> Tuple[bool, str]:
    """验证正整数"""
    if value <= 0:
        return False, "数量必须大于0"
    return True, ""


def validate_yield(value: float) -> Tuple[bool, str]:
    """验证收益率"""
    if value <= 0:
        return False, "年化收益率必须大于0"
    if value > 2.0:  # 200%
        return False, "年化收益率过高，请输入合理值（如0.2表示20%）"
    return True, ""


def validate_date(date_str: str) -> Tuple[bool, str]:
    """验证日期格式，支持多种格式"""
    date_str = date_str.strip().lower()
    
    try:
        # 处理相对日期格式
        if date_str.endswith('d'):
            # 天数格式：7d, 30d
            days = int(date_str[:-1])
            if days <= 0:
                return False, "天数必须大于0"
            return True, ""
            
        elif date_str.endswith('m'):
            # 月数格式：1m, 3m
            months = int(date_str[:-1])
            if months <= 0:
                return False, "月数必须大于0"
            return True, ""
            
        elif date_str.endswith('y'):
            # 年数格式：1y, 2y
            years = int(date_str[:-1])
            if years <= 0:
                return False, "年数必须大于0"
            return True, ""
            
        else:
            # 绝对日期格式：YYYY-MM-DD
            date_obj = datetime.datetime.strptime(date_str, "%Y-%m-%d")
            if date_obj <= datetime.datetime.now():
                return False, "到期日期必须是未来日期"
            return True, ""
            
    except ValueError:
        return False, "日期格式错误，支持格式：YYYY-MM-DD、7d、1m、1y（如：2026-03-15、30d、3m、1y）"


# 用户交互函数
def get_user_input(
    prompt: str,
    input_type: type,
    default: Any = None,
    validator: Optional[Callable[[Any], Tuple[bool, str]]] = None
) -> Any:
    """
    获取用户输入并进行验证
    
    Args:
        prompt: 提示信息
        input_type: 期望的输入类型
        default: 默认值
        validator: 验证函数，返回(是否有效, 错误信息)
        
    Returns:
        验证后的用户输入
    """
    while True:
        try:
            # 构建提示信息
            if default is not None:
                full_prompt = f"{prompt} (默认: {default}): "
            else:
                full_prompt = f"{prompt}: "
            
            # 获取用户输入
            user_input = input(full_prompt).strip()
            
            # 如果输入为空且有默认值，使用默认值
            if not user_input and default is not None:
                return default
            
            # 类型转换
            if input_type == str:
                value = user_input
            elif input_type == float:
                value = float(user_input)
            elif input_type == int:
                value = int(user_input)
            else:
                raise ValueError(f"不支持的输入类型: {input_type}")
            
            # 验证输入
            if validator:
                is_valid, error_msg = validator(value)
                if not is_valid:
                    print(f"❌ 输入错误: {error_msg}")
                    continue
            
            return value
            
        except ValueError as e:
            if "could not convert" in str(e):
                print(f"❌ 输入格式错误，请输入有效的{input_type.__name__}")
            else:
                print(f"❌ 输入错误: {e}")
        except KeyboardInterrupt:
            print("\n\n👋 用户取消操作，退出程序")
            raise
        except EOFError:
            print("\n\n👋 输入结束，退出程序")
            raise


def format_currency(amount: float) -> str:
    """格式化货币显示"""
    return f"¥{amount:,.2f}"


def format_percentage(rate: float) -> str:
    """格式化百分比显示"""
    return f"{rate:.2%}"


def print_section_header(title: str, width: int = 60):
    """打印章节标题"""
    print("=" * width)
    print(title)
    print("=" * width)


def print_subsection_header(title: str, width: int = 60):
    """打印子章节标题"""
    print("-" * width)
    print(title)
    print("-" * width)