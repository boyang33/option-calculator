#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期权收益率计算器
根据期权价格计算年化收益率

作者: Apollo Yang
日期: 2025-12-04
"""

import argparse
import sys
from .core import YieldCalculator
from .ui import interactive_yield_calculation, display_yield_result


def create_parser():
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description='期权收益率计算器 - 根据期权价格计算年化收益率',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
计算原理:
  根据期权价格和相关参数，计算期权的年化收益率。
  分别分析行权和不行权两种情况，给出详细的收益分析。

使用示例:
  # 默认交互式模式
  python3 -m option_calculator.yield_calculator

  # 看涨期权收益率计算（使用相对日期格式）
  python3 -m option_calculator.yield_calculator call \\
    --option-price 3.2 --strike-price 32.0 --expiry-date 3m \\
    --contracts 10 --current-price 31.0 --stock-cost 30.0

  # 看跌期权收益率计算
  python3 -m option_calculator.yield_calculator put \\
    --option-price 2.5 --strike-price 28.0 --expiry-date 30d \\
    --contracts 5 --current-price 29.0 --cash-reserved 14000
        """
    )
    
    # 子命令：期权类型
    subparsers = parser.add_subparsers(
        dest='option_type', 
        title='期权类型',
        description='选择要计算收益率的期权类型',
        help='期权类型选择'
    )
    
    # 看涨期权子命令
    call_parser = subparsers.add_parser(
        'call', 
        help='计算看涨期权收益率',
        description='计算卖出看涨期权的年化收益率'
    )
    add_call_arguments(call_parser)
    
    # 看跌期权子命令
    put_parser = subparsers.add_parser(
        'put', 
        help='计算看跌期权收益率',
        description='计算卖出看跌期权的年化收益率'
    )
    add_put_arguments(put_parser)
    
    return parser


def add_call_arguments(parser):
    """添加看涨期权参数"""
    parser.add_argument('--option-price', type=float, required=True, help='期权价格（每张，元）')
    parser.add_argument('--strike-price', type=float, required=True, help='行权价（元）')
    parser.add_argument('--expiry-date', type=str, required=True, help='到期日期，支持格式：2026-03-15、30d、3m、1y')
    parser.add_argument('--contracts', type=int, required=True, help='期权张数')
    parser.add_argument('--current-price', type=float, required=True, help='当前股价（元）')
    parser.add_argument('--stock-cost', type=float, help='股票成本价（默认：当前股价）')
    parser.add_argument('--stock-quantity', type=int, help='股票数量（默认：期权张数×100）')
    parser.add_argument('--risk-free-rate', type=float, default=0.03, help='无风险利率（默认：0.03）')


def add_put_arguments(parser):
    """添加看跌期权参数"""
    parser.add_argument('--option-price', type=float, required=True, help='期权价格（每张，元）')
    parser.add_argument('--strike-price', type=float, required=True, help='行权价（元）')
    parser.add_argument('--expiry-date', type=str, required=True, help='到期日期，支持格式：2026-03-15、30d、3m、1y')
    parser.add_argument('--contracts', type=int, required=True, help='期权张数')
    parser.add_argument('--current-price', type=float, required=True, help='当前股价（元）')
    parser.add_argument('--cash-reserved', type=float, help='预留现金（默认：行权价×期权张数×100）')
    parser.add_argument('--risk-free-rate', type=float, default=0.03, help='无风险利率（默认：0.03）')


def main():
    """主函数"""
    # 如果没有参数，直接进入交互式模式
    if len(sys.argv) == 1:
        print("=" * 60)
        print("期权收益率计算器")
        print("=" * 60)
        print("欢迎使用！将为您启动交互式计算模式。")
        print("如需使用命令行参数，请运行：python3 -m option_calculator.yield_calculator --help")
        print("=" * 60)
        print()
        interactive_yield_calculation()
        return
    
    parser = create_parser()
    args = parser.parse_args()
    
    try:
        calculator = YieldCalculator()
        
        if args.option_type == 'call':
            # 设置默认值
            stock_cost = args.stock_cost if args.stock_cost is not None else args.current_price
            stock_quantity = args.stock_quantity if args.stock_quantity is not None else args.contracts * 100
            
            yields, details = calculator.calculate_call_option_yield(
                option_price=args.option_price,
                strike_price=args.strike_price,
                expiry_date=args.expiry_date,
                option_contracts=args.contracts,
                stock_quantity=stock_quantity,
                stock_cost=stock_cost,
                current_stock_price=args.current_price,
                risk_free_rate=args.risk_free_rate
            )
        else:  # put
            # 设置默认值
            cash_reserved = args.cash_reserved if args.cash_reserved is not None else args.strike_price * args.contracts * 100
            
            yields, details = calculator.calculate_put_option_yield(
                option_price=args.option_price,
                strike_price=args.strike_price,
                expiry_date=args.expiry_date,
                option_contracts=args.contracts,
                cash_reserved=cash_reserved,
                current_stock_price=args.current_price,
                risk_free_rate=args.risk_free_rate
            )
        
        # 显示结果
        display_yield_result(yields, details, args.option_type)
        
    except Exception as e:
        print(f"❌ 计算出错: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()