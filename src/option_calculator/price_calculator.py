#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期权价格计算器
根据预期年化收益率反推期权价格

作者: Apollo Yang
日期: 2025-12-04
"""

import argparse
import sys
from .core import PriceCalculator
from .ui import interactive_price_calculation, display_price_result


def create_parser():
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description='期权价格计算器 - 根据预期年化收益率反推期权价格',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
计算原理:
  根据用户设定的目标年化收益率，反推出需要的期权价格。
  支持分别设置行权和不行权两种情况的目标收益率，避免极端情况。
  系统会分析两种情况的可行性，选择最优策略。

使用示例:
  # 默认交互式模式
  python3 -m option_calculator.price_calculator

  # 看涨期权价格计算（使用相对日期格式）
  python3 -m option_calculator.price_calculator call \\
    --current-price 47.0 --strike-price 50.0 --expiry-date 3m \\
    --target-yield 0.20 --no-exercise-yield 0.15 --contracts 3

  # 看涨期权价格计算（使用绝对日期格式）
  python3 -m option_calculator.price_calculator call \\
    --current-price 47.0 --strike-price 50.0 --expiry-date 2026-09-18 \\
    --target-yield 0.20 --no-exercise-yield 0.15 --contracts 3

  # 看跌期权价格计算（30天后到期）
  python3 -m option_calculator.price_calculator put \\
    --current-price 47.0 --strike-price 45.0 --expiry-date 30d \\
    --target-yield 0.25 --no-exercise-yield 0.20 --contracts 3
        """
    )
    
    # 子命令：期权类型
    subparsers = parser.add_subparsers(
        dest='option_type', 
        title='期权类型',
        description='选择要计算价格的期权类型',
        help='期权类型选择'
    )
    
    # 看涨期权子命令
    call_parser = subparsers.add_parser(
        'call', 
        help='计算看涨期权价格',
        description='根据目标收益率计算看涨期权价格'
    )
    add_call_arguments(call_parser)
    
    # 看跌期权子命令
    put_parser = subparsers.add_parser(
        'put', 
        help='计算看跌期权价格',
        description='根据目标收益率计算看跌期权价格'
    )
    add_put_arguments(put_parser)
    
    return parser


def add_call_arguments(parser):
    """添加看涨期权参数"""
    parser.add_argument('--current-price', type=float, required=True, help='当前股价（元）')
    parser.add_argument('--strike-price', type=float, required=True, help='行权价（元）')
    parser.add_argument('--expiry-date', type=str, required=True, help='到期日期，支持格式：2026-03-15、30d、3m、1y')
    parser.add_argument('--target-yield', type=float, required=True, help='行权时的目标年化收益率（小数形式，如0.2表示20%）')
    parser.add_argument('--no-exercise-yield', type=float, help='不行权时的目标年化收益率（默认与行权目标相同）')
    parser.add_argument('--contracts', type=int, default=10, help='期权张数（默认：10）')
    parser.add_argument('--stock-quantity', type=int, help='股票数量（默认：期权张数×100）')
    parser.add_argument('--stock-cost', type=float, help='股票成本价（默认：当前股价）')


def add_put_arguments(parser):
    """添加看跌期权参数"""
    parser.add_argument('--current-price', type=float, required=True, help='当前股价（元）')
    parser.add_argument('--strike-price', type=float, required=True, help='行权价（元）')
    parser.add_argument('--expiry-date', type=str, required=True, help='到期日期，支持格式：2026-03-15、30d、3m、1y')
    parser.add_argument('--target-yield', type=float, required=True, help='行权时的目标年化收益率（小数形式，如0.2表示20%）')
    parser.add_argument('--no-exercise-yield', type=float, help='不行权时的目标年化收益率（默认与行权目标相同）')
    parser.add_argument('--contracts', type=int, default=10, help='期权张数（默认：10）')
    parser.add_argument('--cash-reserved', type=float, help='预留现金（默认：行权价×期权张数×100）')


def main():
    """主函数"""
    # 如果没有参数，直接进入交互式模式
    if len(sys.argv) == 1:
        print("=" * 60)
        print("期权价格计算器")
        print("=" * 60)
        print("根据预期年化收益率反推期权价格")
        print("如需使用命令行参数，请运行：python3 -m option_calculator.price_calculator --help")
        print("=" * 60)
        print()
        interactive_price_calculation()
        return
    
    parser = create_parser()
    args = parser.parse_args()
    
    try:
        calculator = PriceCalculator()
        
        if args.option_type == 'call':
            result = calculator.calculate_call_option_price(
                current_stock_price=args.current_price,
                strike_price=args.strike_price,
                expiry_date=args.expiry_date,
                target_yield=args.target_yield,
                option_contracts=args.contracts,
                stock_quantity=args.stock_quantity,
                stock_cost=args.stock_cost,
                no_exercise_target_yield=args.no_exercise_yield
            )
        else:  # put
            result = calculator.calculate_put_option_price(
                current_stock_price=args.current_price,
                strike_price=args.strike_price,
                expiry_date=args.expiry_date,
                target_yield=args.target_yield,
                option_contracts=args.contracts,
                cash_reserved=args.cash_reserved,
                no_exercise_target_yield=args.no_exercise_yield
            )
        
        # 显示结果
        display_price_result(result, args.option_type)
        
    except Exception as e:
        print(f"❌ 计算出错: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()