#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期权计算器用户界面模块
包含交互式界面和结果显示功能

作者: Apollo Yang
日期: 2025-12-04
"""

from typing import Dict, Any
from .utils import (
    get_user_input, validate_positive_number, validate_date, 
    validate_positive_int, validate_yield, format_currency, 
    format_percentage, print_section_header
)
from .core import YieldCalculator, PriceCalculator


def interactive_yield_calculation():
    """交互式期权收益率计算"""
    print_section_header("期权收益率计算器 - 交互式模式")
    print("欢迎使用交互式计算模式！我将引导您逐步输入参数。")
    print("提示：按 Ctrl+C 可随时退出")
    print()
    
    try:
        # 1. 选择期权类型
        print("📊 第一步：选择期权类型")
        print("1. 看涨期权 (Call) - 备兑开仓策略")
        print("2. 看跌期权 (Put) - 现金担保策略")
        
        while True:
            choice = input("请选择期权类型 (1/2): ").strip()
            if choice == "1":
                option_type = "call"
                print("✅ 已选择：看涨期权 (备兑开仓)")
                break
            elif choice == "2":
                option_type = "put"
                print("✅ 已选择：看跌期权 (现金担保)")
                break
            else:
                print("❌ 请输入 1 或 2")
        
        print()
        
        # 2. 基本参数输入
        print("📋 第二步：输入基本参数")
        
        option_price = get_user_input(
            "期权价格（每张期权的价格，元）",
            float,
            validator=validate_positive_number
        )
        
        strike_price = get_user_input(
            "行权价（元）",
            float,
            validator=validate_positive_number
        )
        
        expiry_date = get_user_input(
            "期权到期日期（支持格式：2026-03-15、30d、3m、1y）",
            str,
            validator=validate_date
        )
        
        contracts = get_user_input(
            "卖出期权张数（每张对应100股）",
            int,
            validator=validate_positive_int
        )
        
        current_price = get_user_input(
            "当前股价（每股价格，元）",
            float,
            validator=validate_positive_number
        )
        
        print()
        
        # 3. 期权类型特定参数
        calculator = YieldCalculator()
        
        if option_type == "call":
            print("📈 第三步：看涨期权特定参数")
            
            stock_cost = get_user_input(
                "股票成本价（每股价格，元）",
                float,
                default=current_price,
                validator=validate_positive_number
            )
            
            default_quantity = contracts * 100
            stock_quantity = get_user_input(
                "持有股票数量（股）",
                int,
                default=default_quantity,
                validator=validate_positive_int
            )
            
            risk_free_rate = get_user_input(
                "无风险利率（年化，小数形式，如0.03表示3%）",
                float,
                default=0.03,
                validator=validate_positive_number
            )
            
            print()
            print("🔄 正在计算收益率...")
            
            yields, details = calculator.calculate_call_option_yield(
                option_price=option_price,
                strike_price=strike_price,
                expiry_date=expiry_date,
                option_contracts=contracts,
                stock_quantity=stock_quantity,
                stock_cost=stock_cost,
                current_stock_price=current_price,
                risk_free_rate=risk_free_rate
            )
            
        else:  # put
            print("📉 第三步：看跌期权特定参数")
            
            default_cash = strike_price * contracts * 100
            cash_reserved = get_user_input(
                "预留现金金额（元）",
                float,
                default=default_cash,
                validator=validate_positive_number
            )
            
            risk_free_rate = get_user_input(
                "无风险利率（年化，小数形式，如0.03表示3%）",
                float,
                default=0.03,
                validator=validate_positive_number
            )
            
            print()
            print("🔄 正在计算收益率...")
            
            yields, details = calculator.calculate_put_option_yield(
                option_price=option_price,
                strike_price=strike_price,
                expiry_date=expiry_date,
                option_contracts=contracts,
                cash_reserved=cash_reserved,
                current_stock_price=current_price,
                risk_free_rate=risk_free_rate
            )
        
        # 4. 显示结果
        print()
        display_yield_result(yields, details, option_type)
        
        # 5. 询问是否继续
        print("\n是否继续计算其他期权收益率？")
        continue_calc = input("输入 'y' 继续，其他任意键退出: ").strip().lower()
        if continue_calc == 'y':
            print("\n" + "="*60 + "\n")
            return interactive_yield_calculation()  # 递归调用
        else:
            print("感谢使用期权收益率计算器！")
            return
            
    except KeyboardInterrupt:
        print("\n\n👋 用户取消操作，退出程序")
        return
    except Exception as e:
        print(f"\n❌ 计算过程中发生错误: {e}")
        print("请检查输入参数后重试")
        return


def interactive_price_calculation():
    """交互式期权价格计算"""
    print_section_header("期权价格计算器 - 交互式模式")
    print("根据预期年化收益率反推期权价格")
    print("提示：按 Ctrl+C 可随时退出")
    print()
    
    try:
        # 1. 选择期权类型
        print("📊 第一步：选择期权类型")
        print("1. 看涨期权 (Call) - 备兑开仓策略")
        print("2. 看跌期权 (Put) - 现金担保策略")
        
        while True:
            choice = input("请选择期权类型 (1/2): ").strip()
            if choice == "1":
                option_type = "call"
                print("✅ 已选择：看涨期权 (备兑开仓)")
                break
            elif choice == "2":
                option_type = "put"
                print("✅ 已选择：看跌期权 (现金担保)")
                break
            else:
                print("❌ 请输入 1 或 2")
        
        print()
        
        # 2. 基本参数输入
        print("📋 第二步：输入基本参数")
        
        current_price = get_user_input(
            "当前股价（每股价格，元）",
            float,
            validator=validate_positive_number
        )
        
        strike_price = get_user_input(
            "行权价（元）",
            float,
            validator=validate_positive_number
        )
        
        expiry_date = get_user_input(
            "期权到期日期（支持格式：2026-03-15、30d、3m、1y）",
            str,
            validator=validate_date
        )
        
        target_yield = get_user_input(
            "行权时的目标年化收益率（小数形式，如0.2表示20%）",
            float,
            validator=validate_yield
        )
        
        no_exercise_target_yield = get_user_input(
            "不行权时的目标年化收益率（小数形式，如0.15表示15%）",
            float,
            default=target_yield,
            validator=validate_yield
        )
        
        contracts = get_user_input(
            "期权张数（每张对应100股）",
            int,
            default=10,
            validator=validate_positive_int
        )
        
        print()
        
        # 3. 期权类型特定参数
        calculator = PriceCalculator()
        
        if option_type == "call":
            print("📈 第三步：看涨期权特定参数")
            
            stock_cost = get_user_input(
                "股票成本价（每股价格，元）",
                float,
                default=current_price,
                validator=validate_positive_number
            )
            
            default_quantity = contracts * 100
            stock_quantity = get_user_input(
                "持有股票数量（股）",
                int,
                default=default_quantity,
                validator=validate_positive_int
            )
            
            print()
            print("🔄 正在计算期权价格...")
            
            result = calculator.calculate_call_option_price(
                current_stock_price=current_price,
                strike_price=strike_price,
                expiry_date=expiry_date,
                target_yield=target_yield,
                option_contracts=contracts,
                stock_quantity=stock_quantity,
                stock_cost=stock_cost,
                no_exercise_target_yield=no_exercise_target_yield
            )
            
        else:  # put
            print("📉 第三步：看跌期权特定参数")
            
            default_cash = strike_price * contracts * 100
            cash_reserved = get_user_input(
                "预留现金金额（元）",
                float,
                default=default_cash,
                validator=validate_positive_number
            )
            
            print()
            print("🔄 正在计算期权价格...")
            
            result = calculator.calculate_put_option_price(
                current_stock_price=current_price,
                strike_price=strike_price,
                expiry_date=expiry_date,
                target_yield=target_yield,
                option_contracts=contracts,
                cash_reserved=cash_reserved,
                no_exercise_target_yield=no_exercise_target_yield
            )
        
        # 4. 显示结果
        print()
        display_price_result(result, option_type)
        
        # 5. 询问是否继续
        print("\n是否继续计算其他期权价格？")
        continue_calc = input("输入 'y' 继续，其他任意键退出: ").strip().lower()
        if continue_calc == 'y':
            print("\n" + "="*60 + "\n")
            return interactive_price_calculation()  # 递归调用
        else:
            print("感谢使用期权价格计算器！")
            return
            
    except KeyboardInterrupt:
        print("\n\n👋 用户取消操作，退出程序")
        return
    except Exception as e:
        print(f"\n❌ 计算过程中发生错误: {e}")
        print("请检查输入参数后重试")
        return


def display_yield_result(yields: Dict[str, float], details: Dict[str, Any], option_type: str):
    """显示收益率计算结果"""
    print_section_header(f"{'看涨' if option_type == 'call' else '看跌'}期权年化收益率计算结果")
    
    print("基本信息:")
    print(f"  期权总收入:     {format_currency(details['期权总收入'])}")
    print(f"  投入资本:       {format_currency(details['投入资本'])}")
    print(f"  到期天数:       {details['到期天数']} 天")
    print(f"  行权价:         {format_currency(details['行权价'])}")
    print(f"  当前股价:       {format_currency(details['当前股价'])}")
    
    if option_type == "call":
        print(f"  股票成本价:     {format_currency(details['股票成本价'])}")
    
    print(f"\n收益率分析:")
    print(f"  不行权年化收益率: {format_percentage(yields['不行权年化收益率'])}")
    print(f"  行权年化收益率:   {format_percentage(yields['行权年化收益率'])}")
    print(f"  最大年化收益率:   {format_percentage(yields['最大年化收益率'])}")
    
    print(f"\n情况分析:")
    if option_type == "call":
        print(f"  不行权情况 (股价 > {details['行权价']}不满足):")
        print(f"    - 收益: {format_currency(details['不行权收益'])} (仅期权收入)")
        print(f"    - 年化收益率: {format_percentage(yields['不行权年化收益率'])}")
        
        print(f"\n  行权情况 (股价 > {details['行权价']}):")
        print(f"    - 期权收入: {format_currency(details['期权总收入'])}")
        print(f"    - 股票收益: {format_currency(details['行权股票收益'])}")
        print(f"    - 总收益: {format_currency(details['行权总收益'])}")
        print(f"    - 年化收益率: {format_percentage(yields['行权年化收益率'])}")
        
        print(f"\n  盈亏平衡点: {format_currency(details['盈亏平衡点'])}")
    else:
        print(f"  不行权情况 (股价 >= {details['行权价']}):")
        print(f"    - 收益: {format_currency(details['不行权收益'])} (仅期权收入)")
        print(f"    - 年化收益率: {format_percentage(yields['不行权年化收益率'])}")
        
        print(f"\n  行权情况 (股价 < {details['行权价']}):")
        print(f"    - 期权收入: {format_currency(details['期权总收入'])}")
        print(f"    - 行权收益: {format_currency(details['行权收益'])}")
        print(f"    - 年化收益率: {format_percentage(yields['行权年化收益率'])}")
        
        print(f"\n  有效成本价: {format_currency(details['有效成本价'])}")
    
    print("=" * 60)


def display_price_result(result: Dict[str, Any], option_type: str):
    """显示价格计算结果"""
    print_section_header(f"{'看涨' if option_type == 'call' else '看跌'}期权价格计算结果")
    
    print("💰 价格计算结果:")
    print(f"  建议期权价格:     {format_currency(result['期权价格'])} /张")
    print(f"  期权总收入:       {format_currency(result['期权总收入'])}")
    print(f"  投入资本:         {format_currency(result['投入资本'])}")
    print(f"  到期天数:         {result['到期天数']} 天")
    
    print(f"\n📊 收益率设置与验证:")
    print(f"  行权目标收益率:   {format_percentage(result['行权目标收益率'])}")
    print(f"  不行权目标收益率: {format_percentage(result['不行权目标收益率'])}")
    print(f"  实际不行权收益率: {format_percentage(result['实际不行权年化收益率'])}")
    print(f"  实际行权收益率:   {format_percentage(result['实际行权年化收益率'])}")
    
    print(f"\n🎯 策略分析:")
    print(f"  选择策略:         {result['选择策略']}")
    print(f"  策略描述:         {result['策略描述']}")
    
    # 显示可行方案详情
    if result.get('可行方案'):
        print(f"\n📋 可行方案详情:")
        for i, scenario in enumerate(result['可行方案'], 1):
            print(f"  方案{i}: {scenario['类型']}")
            print(f"    触发条件: {scenario['条件']}")
            print(f"    所需期权价格: {format_currency(scenario['期权价格'])}/张")
            print(f"    目标收益率: {format_percentage(scenario['目标收益率'])}")
    
    if option_type == "call" and result.get('行权股票收益', 0) != 0:
        print(f"\n💼 股票收益分析:")
        print(f"  行权股票收益:     {format_currency(result['行权股票收益'])}")
    
    print(f"\n💡 使用建议:")
    current_price = result['验证详情']['当前股价']
    price_ratio = result['期权价格'] / current_price
    
    if option_type == "call":
        if price_ratio > 0.1:
            print("  ⚠️  期权价格较高，市场可能难以接受")
        else:
            print("  ✅ 期权价格合理，具有市场竞争力")
    else:
        if price_ratio > 0.08:
            print("  ⚠️  期权价格较高，市场可能难以接受")
        else:
            print("  ✅ 期权价格合理，具有市场竞争力")
    
    # 给出策略建议
    if result['选择策略'] == "双重保障":
        print("  🎯 当前价格能同时满足两种情况的目标收益率")
        print("  📈 建议：这是一个平衡的策略选择")
    elif len(result.get('可行方案', [])) == 1:
        print("  ⚠️  只有一种情况能满足目标收益率")
        print("  💭 建议：考虑调整目标收益率以获得更多策略选择")
    
    print("=" * 60)