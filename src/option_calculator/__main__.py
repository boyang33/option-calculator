#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期权计算器主入口
提供统一的命令行接口

作者: Apollo Yang
日期: 2025-12-04
"""

import argparse
import sys
from .yield_calculator import main as yield_main
from .price_calculator import main as price_main


def create_main_parser():
    """创建主命令行解析器"""
    parser = argparse.ArgumentParser(
        description='期权计算器 - 完整的期权分析工具包',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
工具说明:
  yield     期权收益率计算器 - 根据期权价格计算年化收益率
  price     期权价格计算器 - 根据目标收益率反推期权价格

使用示例:
  # 收益率计算
  python3 -m option_calculator yield call --option-price 3.2 --strike-price 32.0 --expiry-date 3m --contracts 10 --current-price 31.0
  
  # 价格计算
  python3 -m option_calculator price call --current-price 47.0 --strike-price 50.0 --expiry-date 3m --target-yield 0.20
  
  # 交互式模式
  python3 -m option_calculator yield
  python3 -m option_calculator price
        """
    )
    
    subparsers = parser.add_subparsers(
        dest='tool',
        title='可用工具',
        description='选择要使用的计算工具',
        help='工具选择'
    )
    
    # 收益率计算器子命令
    yield_parser = subparsers.add_parser(
        'yield',
        help='期权收益率计算器',
        description='根据期权价格计算年化收益率'
    )
    
    # 价格计算器子命令
    price_parser = subparsers.add_parser(
        'price',
        help='期权价格计算器', 
        description='根据目标收益率反推期权价格'
    )
    
    return parser


def main():
    """主函数"""
    if len(sys.argv) == 1:
        # 没有参数时显示帮助
        parser = create_main_parser()
        parser.print_help()
        return
    
    # 解析第一级命令
    if len(sys.argv) >= 2:
        tool = sys.argv[1]
        
        if tool == 'yield':
            # 移除第一级命令，传递给收益率计算器
            sys.argv = [sys.argv[0]] + sys.argv[2:]
            yield_main()
        elif tool == 'price':
            # 移除第一级命令，传递给价格计算器
            sys.argv = [sys.argv[0]] + sys.argv[2:]
            price_main()
        elif tool in ['-h', '--help']:
            parser = create_main_parser()
            parser.print_help()
        else:
            print(f"❌ 未知工具: {tool}")
            print("可用工具: yield, price")
            print("使用 --help 查看详细帮助")
            sys.exit(1)
    else:
        parser = create_main_parser()
        parser.print_help()


if __name__ == "__main__":
    main()