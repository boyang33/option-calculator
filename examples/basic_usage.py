#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期权计算器基本使用示例

作者: Apollo Yang
日期: 2025-12-04
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from option_calculator import YieldCalculator, PriceCalculator


def example_yield_calculation():
    """收益率计算示例"""
    print("=" * 60)
    print("期权收益率计算示例")
    print("=" * 60)
    
    calculator = YieldCalculator()
    
    # 看涨期权收益率计算
    print("\n📈 看涨期权收益率计算:")
    yields, details = calculator.calculate_call_option_yield(
        option_price=3.2,
        strike_price=32.0,
        expiry_date="3m",  # 3个月后到期
        option_contracts=10,
        stock_quantity=1000,
        stock_cost=30.0,
        current_stock_price=31.0
    )
    
    print(f"期权价格: ¥{details['期权总收入']/1000:.2f}/张")
    print(f"不行权年化收益率: {yields['不行权年化收益率']:.2%}")
    print(f"行权年化收益率: {yields['行权年化收益率']:.2%}")
    print(f"最大年化收益率: {yields['最大年化收益率']:.2%}")
    
    # 看跌期权收益率计算
    print("\n📉 看跌期权收益率计算:")
    yields, details = calculator.calculate_put_option_yield(
        option_price=2.5,
        strike_price=28.0,
        expiry_date="30d",  # 30天后到期
        option_contracts=5,
        cash_reserved=14000,
        current_stock_price=29.0
    )
    
    print(f"期权价格: ¥{details['期权总收入']/500:.2f}/张")
    print(f"不行权年化收益率: {yields['不行权年化收益率']:.2%}")
    print(f"行权年化收益率: {yields['行权年化收益率']:.2%}")
    print(f"最大年化收益率: {yields['最大年化收益率']:.2%}")


def example_price_calculation():
    """价格计算示例"""
    print("\n" + "=" * 60)
    print("期权价格计算示例")
    print("=" * 60)
    
    calculator = PriceCalculator()
    
    # 看涨期权价格计算
    print("\n📈 看涨期权价格计算:")
    result = calculator.calculate_call_option_price(
        current_stock_price=47.0,
        strike_price=50.0,
        expiry_date="30d",  # 30天后到期
        target_yield=0.20,  # 行权目标收益率20%
        no_exercise_target_yield=0.15,  # 不行权目标收益率15%
        option_contracts=3
    )
    
    print(f"建议期权价格: ¥{result['期权价格']:.2f}/张")
    print(f"选择策略: {result['选择策略']}")
    print(f"实际不行权收益率: {result['实际不行权年化收益率']:.2%}")
    print(f"实际行权收益率: {result['实际行权年化收益率']:.2%}")
    
    # 看跌期权价格计算
    print("\n📉 看跌期权价格计算:")
    result = calculator.calculate_put_option_price(
        current_stock_price=47.0,
        strike_price=45.0,
        expiry_date="3m",  # 3个月后到期
        target_yield=0.25,  # 行权目标收益率25%
        no_exercise_target_yield=0.20,  # 不行权目标收益率20%
        option_contracts=3
    )
    
    print(f"建议期权价格: ¥{result['期权价格']:.2f}/张")
    print(f"选择策略: {result['选择策略']}")
    print(f"实际不行权收益率: {result['实际不行权年化收益率']:.2%}")
    print(f"实际行权收益率: {result['实际行权年化收益率']:.2%}")


def example_date_formats():
    """日期格式示例"""
    print("\n" + "=" * 60)
    print("支持的日期格式示例")
    print("=" * 60)
    
    calculator = YieldCalculator()
    
    # 基本参数
    base_params = {
        "option_price": 3.0,
        "strike_price": 50.0,
        "option_contracts": 5,
        "stock_quantity": 500,
        "stock_cost": 48.0,
        "current_stock_price": 49.0
    }
    
    # 不同日期格式
    date_formats = [
        ("7d", "7天后"),
        ("30d", "30天后"),
        ("3m", "3个月后"),
        ("1y", "1年后"),
        ("2026-06-15", "2026年6月15日")
    ]
    
    print("\n📅 不同日期格式的收益率对比:")
    for date_format, description in date_formats:
        try:
            yields, details = calculator.calculate_call_option_yield(
                expiry_date=date_format,
                **base_params
            )
            
            print(f"{date_format:12} ({description:12}) -> "
                  f"到期{details['到期天数']:3}天, "
                  f"最大收益率{yields['最大年化收益率']:6.1%}")
                  
        except Exception as e:
            print(f"{date_format:12} -> 错误: {e}")


if __name__ == "__main__":
    print("🚀 期权计算器使用示例")
    
    example_yield_calculation()
    example_price_calculation()
    example_date_formats()
    
    print("\n" + "=" * 60)
    print("✅ 示例运行完成！")
    print("\n💡 更多使用方法:")
    print("  python3 -m option_calculator yield    # 交互式收益率计算")
    print("  python3 -m option_calculator price    # 交互式价格计算")
    print("  python3 -m option_calculator --help   # 查看帮助")
    print("=" * 60)