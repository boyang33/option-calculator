#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
期权计算器核心类
包含期权收益率计算和价格计算的核心逻辑

作者: Apollo Yang
日期: 2025-12-04
"""

from typing import Tuple, Optional, Dict, Any
from enum import Enum
from .utils import calculate_days_to_expiry, calculate_annualized_yield


class OptionType(Enum):
    """期权类型"""
    CALL = "call"  # 看涨期权
    PUT = "put"    # 看跌期权


class OptionCalculator:
    """期权计算器基类"""
    
    def __init__(self):
        self.days_per_year = 365
    
    def _validate_inputs(self, option_price: float, strike_price: float, 
                        option_contracts: int, stock_quantity: int, 
                        stock_cost: float, current_stock_price: float):
        """验证输入参数"""
        if option_price <= 0:
            raise ValueError("期权价格必须大于0")
        if strike_price <= 0:
            raise ValueError("行权价必须大于0")
        if option_contracts <= 0:
            raise ValueError("期权张数必须大于0")
        if stock_quantity < 0:
            raise ValueError("股票数量不能为负数")
        if stock_cost < 0:
            raise ValueError("股票成本价不能为负数")
        if current_stock_price <= 0:
            raise ValueError("当前股价必须大于0")


class YieldCalculator(OptionCalculator):
    """期权收益率计算器"""
    
    def calculate_call_option_yield(
        self,
        option_price: float,
        strike_price: float,
        expiry_date: str,
        option_contracts: int,
        stock_quantity: int,
        stock_cost: float,
        current_stock_price: float,
        risk_free_rate: float = 0.03
    ) -> Tuple[Dict[str, float], Dict[str, Any]]:
        """
        计算卖出看涨期权的年化收益率
        
        Args:
            option_price: 期权价格（每张）
            strike_price: 行权价
            expiry_date: 到期日期
            option_contracts: 卖出期权张数
            stock_quantity: 当前正股数量
            stock_cost: 当前正股成本（每股）
            current_stock_price: 当前股价
            risk_free_rate: 无风险利率（年化）
            
        Returns:
            年化收益率字典, 详细计算信息
        """
        # 输入验证
        self._validate_inputs(option_price, strike_price, option_contracts, 
                            stock_quantity, stock_cost, current_stock_price)
        
        # 计算到期天数
        days_to_expiry = calculate_days_to_expiry(expiry_date)
        
        # 计算期权总收入
        total_option_income = option_price * option_contracts * 100
        
        # 计算投入资本（使用当前市价，反映机会成本）
        invested_capital = stock_quantity * current_stock_price
        
        # 情况1：到期不行权（股价 <= 行权价）
        # 收益 = 期权收入
        no_exercise_profit = total_option_income
        no_exercise_yield = calculate_annualized_yield(
            no_exercise_profit, invested_capital, days_to_expiry, self.days_per_year)
        
        # 情况2：到期行权（股价 > 行权价）
        # 收益 = 期权收入 + (行权价 - 成本价) * 股数
        exercise_stock_profit = (strike_price - stock_cost) * stock_quantity
        exercise_total_profit = total_option_income + exercise_stock_profit
        exercise_yield = calculate_annualized_yield(
            exercise_total_profit, invested_capital, days_to_expiry, self.days_per_year)
        
        # 计算盈亏平衡点
        breakeven_price = stock_cost + (option_price * option_contracts * 100 / stock_quantity)
        
        yields = {
            "不行权年化收益率": no_exercise_yield,
            "行权年化收益率": exercise_yield,
            "最大年化收益率": max(no_exercise_yield, exercise_yield)
        }
        
        details = {
            "期权类型": "看涨期权",
            "期权总收入": total_option_income,
            "投入资本": invested_capital,
            "到期天数": days_to_expiry,
            "行权价": strike_price,
            "当前股价": current_stock_price,
            "股票成本价": stock_cost,
            "不行权收益": no_exercise_profit,
            "行权股票收益": exercise_stock_profit,
            "行权总收益": exercise_total_profit,
            "盈亏平衡点": breakeven_price,
            "行权条件": f"股价 > {strike_price}",
            "无风险利率": risk_free_rate
        }
        
        return yields, details
    
    def calculate_put_option_yield(
        self,
        option_price: float,
        strike_price: float,
        expiry_date: str,
        option_contracts: int,
        cash_reserved: float,
        current_stock_price: float,
        risk_free_rate: float = 0.03
    ) -> Tuple[Dict[str, float], Dict[str, Any]]:
        """
        计算卖出看跌期权的年化收益率
        
        Args:
            option_price: 期权价格（每张）
            strike_price: 行权价
            expiry_date: 到期日期
            option_contracts: 卖出期权张数
            cash_reserved: 预留现金（用于可能的股票购买）
            current_stock_price: 当前股价
            risk_free_rate: 无风险利率（年化）
            
        Returns:
            年化收益率字典, 详细计算信息
        """
        # 输入验证
        if cash_reserved <= 0:
            raise ValueError("预留现金必须大于0")
        self._validate_inputs(option_price, strike_price, option_contracts, 
                            0, 0, current_stock_price)
        
        # 计算到期天数
        days_to_expiry = calculate_days_to_expiry(expiry_date)
        
        # 计算期权总收入
        total_option_income = option_price * option_contracts * 100
        
        # 投入资本是预留现金
        invested_capital = cash_reserved
        
        # 情况1：到期不行权（股价 >= 行权价）
        # 收益 = 期权收入
        no_exercise_profit = total_option_income
        no_exercise_yield = calculate_annualized_yield(
            no_exercise_profit, invested_capital, days_to_expiry, self.days_per_year)
        
        # 情况2：到期行权（股价 < 行权价）
        # 需要以行权价买入股票，实际成本 = 行权价 - 期权收入/股数
        stocks_to_buy = option_contracts * 100
        effective_cost_per_share = strike_price - (total_option_income / stocks_to_buy)
        
        # 如果当前股价低于有效成本，则有浮亏
        exercise_stock_value = current_stock_price * stocks_to_buy
        exercise_cost = strike_price * stocks_to_buy
        exercise_net_cost = exercise_cost - total_option_income
        
        # 行权情况下的收益（考虑当前股价）
        exercise_profit = exercise_stock_value - exercise_net_cost
        exercise_yield = calculate_annualized_yield(
            exercise_profit, invested_capital, days_to_expiry, self.days_per_year)
        
        yields = {
            "不行权年化收益率": no_exercise_yield,
            "行权年化收益率": exercise_yield,
            "最大年化收益率": max(no_exercise_yield, exercise_yield)
        }
        
        details = {
            "期权类型": "看跌期权",
            "期权总收入": total_option_income,
            "投入资本": invested_capital,
            "到期天数": days_to_expiry,
            "行权价": strike_price,
            "当前股价": current_stock_price,
            "不行权收益": no_exercise_profit,
            "行权股票价值": exercise_stock_value,
            "行权净成本": exercise_net_cost,
            "行权收益": exercise_profit,
            "有效成本价": effective_cost_per_share,
            "行权条件": f"股价 < {strike_price}",
            "无风险利率": risk_free_rate
        }
        
        return yields, details


class PriceCalculator(OptionCalculator):
    """期权价格计算器"""
    
    def calculate_call_option_price(
        self,
        current_stock_price: float,
        strike_price: float,
        expiry_date: str,
        target_yield: float,
        option_contracts: int = 10,
        stock_quantity: Optional[int] = None,
        stock_cost: Optional[float] = None,
        no_exercise_target_yield: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        计算看涨期权价格
        
        Args:
            current_stock_price: 当前股价
            strike_price: 行权价
            expiry_date: 到期日期
            target_yield: 行权时的目标年化收益率（小数形式，如0.2表示20%）
            option_contracts: 期权张数
            stock_quantity: 股票数量（默认为期权张数×100）
            stock_cost: 股票成本价（默认为当前股价）
            no_exercise_target_yield: 不行权时的目标年化收益率（默认与target_yield相同）
            
        Returns:
            计算结果字典
        """
        # 设置默认值
        if stock_quantity is None:
            stock_quantity = option_contracts * 100
        if stock_cost is None:
            stock_cost = current_stock_price
        if no_exercise_target_yield is None:
            no_exercise_target_yield = target_yield
        
        # 计算到期天数
        days_to_expiry = calculate_days_to_expiry(expiry_date)
        
        # 投入资本（使用当前市价）
        invested_capital = stock_quantity * current_stock_price
        
        # 计算两种情况下所需的期权收入
        
        # 1. 不行权情况：根据不行权目标收益率计算所需期权收入
        no_exercise_target_profit = invested_capital * no_exercise_target_yield * (days_to_expiry / self.days_per_year)
        no_exercise_required_income = no_exercise_target_profit
        
        # 2. 行权情况：根据行权目标收益率计算所需期权收入
        exercise_target_profit = invested_capital * target_yield * (days_to_expiry / self.days_per_year)
        exercise_stock_profit = (strike_price - stock_cost) * stock_quantity
        exercise_required_income = exercise_target_profit - exercise_stock_profit
        
        # 分析两种情况的可行性
        scenarios = []
        
        if no_exercise_required_income > 0:
            no_exercise_price = no_exercise_required_income / (option_contracts * 100)
            scenarios.append({
                "类型": "不行权情况",
                "条件": f"股价 <= {strike_price}",
                "期权价格": no_exercise_price,
                "期权收入": no_exercise_required_income,
                "目标收益率": no_exercise_target_yield,
                "股票收益": 0,
                "总收益": no_exercise_required_income
            })
        
        if exercise_required_income > 0:
            exercise_price = exercise_required_income / (option_contracts * 100)
            scenarios.append({
                "类型": "行权情况", 
                "条件": f"股价 > {strike_price}",
                "期权价格": exercise_price,
                "期权收入": exercise_required_income,
                "目标收益率": target_yield,
                "股票收益": exercise_stock_profit,
                "总收益": exercise_required_income + exercise_stock_profit
            })
        
        # 如果两种情况都不可行，给出错误信息
        if not scenarios:
            no_exercise_min_yield = 0  # 不行权最低收益率为0（仅期权收入）
            exercise_min_yield = exercise_stock_profit / invested_capital * (self.days_per_year / days_to_expiry)
            
            error_msg = f"目标收益率设置过低，无法实现：\n"
            error_msg += f"  不行权最低收益率: {no_exercise_min_yield:.2%}\n"
            error_msg += f"  行权最低收益率: {exercise_min_yield:.2%}\n"
            error_msg += f"  当前设置 - 不行权目标: {no_exercise_target_yield:.2%}, 行权目标: {target_yield:.2%}"
            raise ValueError(error_msg)
        
        # 选择策略：如果两种情况都可行，需要找到一个平衡点
        if len(scenarios) == 2:
            # 两种情况都可行，需要找到合适的期权价格
            # 使用加权平均或选择更保守的价格
            no_ex_price = scenarios[0]["期权价格"]
            ex_price = scenarios[1]["期权价格"]
            
            # 选择较高的价格以确保两种情况都能满足最低要求
            option_price_per_contract = max(no_ex_price, ex_price)
            selected_scenario = "双重保障"
            scenario_desc = f"不行权和行权都能满足各自目标收益率"
            
            # 重新计算实际收入
            required_option_income = option_price_per_contract * option_contracts * 100
            
        else:
            # 只有一种情况可行
            scenario = scenarios[0]
            option_price_per_contract = scenario["期权价格"]
            required_option_income = scenario["期权收入"]
            selected_scenario = scenario["类型"]
            scenario_desc = scenario["条件"]
        
        # 验证计算结果
        yield_calc = YieldCalculator()
        yields, details = yield_calc.calculate_call_option_yield(
            option_price=option_price_per_contract,
            strike_price=strike_price,
            expiry_date=expiry_date,
            option_contracts=option_contracts,
            stock_quantity=stock_quantity,
            stock_cost=stock_cost,
            current_stock_price=current_stock_price
        )
        
        return {
            "期权价格": option_price_per_contract,
            "期权总收入": required_option_income,
            "投入资本": invested_capital,
            "行权目标收益率": target_yield,
            "不行权目标收益率": no_exercise_target_yield,
            "实际最大年化收益率": yields["最大年化收益率"],
            "实际不行权年化收益率": yields["不行权年化收益率"],
            "实际行权年化收益率": yields["行权年化收益率"],
            "到期天数": days_to_expiry,
            "选择策略": selected_scenario,
            "策略描述": scenario_desc,
            "行权股票收益": exercise_stock_profit,
            "可行方案": scenarios,
            "验证详情": details
        }
    
    def calculate_put_option_price(
        self,
        current_stock_price: float,
        strike_price: float,
        expiry_date: str,
        target_yield: float,
        option_contracts: int = 10,
        cash_reserved: Optional[float] = None,
        no_exercise_target_yield: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        计算看跌期权价格
        
        Args:
            current_stock_price: 当前股价
            strike_price: 行权价
            expiry_date: 到期日期
            target_yield: 行权时的目标年化收益率（小数形式）
            option_contracts: 期权张数
            cash_reserved: 预留现金（默认为行权价×期权张数×100）
            no_exercise_target_yield: 不行权时的目标年化收益率（默认与target_yield相同）
            
        Returns:
            计算结果字典
        """
        # 设置默认值
        if cash_reserved is None:
            cash_reserved = strike_price * option_contracts * 100
        if no_exercise_target_yield is None:
            no_exercise_target_yield = target_yield
        
        # 计算到期天数
        days_to_expiry = calculate_days_to_expiry(expiry_date)
        
        # 投入资本
        invested_capital = cash_reserved
        
        # 计算两种情况下所需的期权收入
        
        # 1. 不行权情况：根据不行权目标收益率计算所需期权收入
        no_exercise_target_profit = invested_capital * no_exercise_target_yield * (days_to_expiry / self.days_per_year)
        no_exercise_required_income = no_exercise_target_profit
        
        # 2. 行权情况：根据行权目标收益率计算所需期权收入
        exercise_target_profit = invested_capital * target_yield * (days_to_expiry / self.days_per_year)
        
        # 行权时的股票损益（基于当前股价）
        stocks_to_buy = option_contracts * 100
        exercise_cost = strike_price * stocks_to_buy
        exercise_stock_value = current_stock_price * stocks_to_buy
        # 行权净成本 = 行权成本 - 期权收入，但期权收入还未确定，所以先计算股票部分的损益
        exercise_stock_loss = exercise_cost - exercise_stock_value  # 如果为正表示损失
        
        # 行权情况下需要的期权收入 = 目标利润 + 股票损失
        exercise_required_income = exercise_target_profit + exercise_stock_loss
        
        # 分析两种情况的可行性
        scenarios = []
        
        if no_exercise_required_income > 0:
            no_exercise_price = no_exercise_required_income / (option_contracts * 100)
            scenarios.append({
                "类型": "不行权情况",
                "条件": f"股价 >= {strike_price}",
                "期权价格": no_exercise_price,
                "期权收入": no_exercise_required_income,
                "目标收益率": no_exercise_target_yield,
                "股票损益": 0,
                "总收益": no_exercise_required_income
            })
        
        if exercise_required_income > 0:
            exercise_price = exercise_required_income / (option_contracts * 100)
            scenarios.append({
                "类型": "行权情况",
                "条件": f"股价 < {strike_price}",
                "期权价格": exercise_price,
                "期权收入": exercise_required_income,
                "目标收益率": target_yield,
                "股票损益": -exercise_stock_loss,  # 转为收益表示
                "总收益": exercise_target_profit
            })
        
        # 如果两种情况都不可行，给出错误信息
        if not scenarios:
            no_exercise_min_yield = 0  # 不行权最低收益率为0
            exercise_min_yield = -exercise_stock_loss / invested_capital * (self.days_per_year / days_to_expiry)
            
            error_msg = f"目标收益率设置过低，无法实现：\n"
            error_msg += f"  不行权最低收益率: {no_exercise_min_yield:.2%}\n"
            error_msg += f"  行权最低收益率: {exercise_min_yield:.2%}\n"
            error_msg += f"  当前设置 - 不行权目标: {no_exercise_target_yield:.2%}, 行权目标: {target_yield:.2%}"
            raise ValueError(error_msg)
        
        # 选择策略
        if len(scenarios) == 2:
            # 两种情况都可行
            no_ex_price = scenarios[0]["期权价格"]
            ex_price = scenarios[1]["期权价格"]
            
            option_price_per_contract = max(no_ex_price, ex_price)
            selected_scenario = "双重保障"
            scenario_desc = f"不行权和行权都能满足各自目标收益率"
            
            required_option_income = option_price_per_contract * option_contracts * 100
            
        else:
            # 只有一种情况可行
            scenario = scenarios[0]
            option_price_per_contract = scenario["期权价格"]
            required_option_income = scenario["期权收入"]
            selected_scenario = scenario["类型"]
            scenario_desc = scenario["条件"]
        
        # 验证计算结果
        yield_calc = YieldCalculator()
        yields, details = yield_calc.calculate_put_option_yield(
            option_price=option_price_per_contract,
            strike_price=strike_price,
            expiry_date=expiry_date,
            option_contracts=option_contracts,
            cash_reserved=cash_reserved,
            current_stock_price=current_stock_price
        )
        
        return {
            "期权价格": option_price_per_contract,
            "期权总收入": required_option_income,
            "投入资本": invested_capital,
            "行权目标收益率": target_yield,
            "不行权目标收益率": no_exercise_target_yield,
            "实际不行权年化收益率": yields["不行权年化收益率"],
            "实际行权年化收益率": yields["行权年化收益率"],
            "到期天数": days_to_expiry,
            "选择策略": selected_scenario,
            "策略描述": scenario_desc,
            "可行方案": scenarios,
            "验证详情": details
        }