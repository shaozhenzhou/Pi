"""
高精度Pi计算模块
使用Chudnovsky算法计算Pi的小数位数
"""

import decimal
from decimal import Decimal, getcontext
import math
from typing import Generator, Tuple


class PiCalculator:
    def __init__(self):
        self.progress_callback = None
    
    def set_progress_callback(self, callback):
        """设置进度回调函数"""
        self.progress_callback = callback
    
    def calculate_pi_chudnovsky(self, precision: int) -> str:
        """
        使用Chudnovsky算法计算Pi
        Args:
            precision: 需要计算的小数位数
        Returns:
            Pi的字符串表示，包含指定精度的小数位
        """
        # 设置decimal精度，需要比目标精度高一些以确保准确性
        getcontext().prec = precision + 50
        
        # Chudnovsky算法常数
        C = Decimal(426880) * Decimal(10005).sqrt()
        
        # 计算需要的项数 (每项大约提供14.18位精度)
        terms_needed = max(1, (precision // 14) + 5)
        
        pi_sum = Decimal(0)
        
        for k in range(terms_needed):
            # 计算进度
            if self.progress_callback:
                progress = (k + 1) / terms_needed * 100
                self.progress_callback(progress)
            
            # 计算阶乘
            numerator = self._factorial(6 * k) * (13591409 + 545140134 * k)
            denominator = self._factorial(3 * k) * (self._factorial(k) ** 3) * ((-262537412640768000) ** k)
            
            term = Decimal(numerator) / Decimal(denominator)
            pi_sum += term
        
        # 计算最终结果
        pi = C / pi_sum
        
        # 转换为字符串并截取到指定精度
        pi_str = str(pi)
        if '.' in pi_str:
            integer_part, decimal_part = pi_str.split('.')
            if len(decimal_part) > precision:
                decimal_part = decimal_part[:precision]
            result = f"{integer_part}.{decimal_part}"
        else:
            result = pi_str
        
        return result
    
    def calculate_pi_machin(self, precision: int) -> str:
        """
        使用Machin公式计算Pi (备用算法)
        π/4 = 4*arctan(1/5) - arctan(1/239)
        """
        getcontext().prec = precision + 50
        
        progress_counter = 0
        total_operations = precision + 20  # 估算总操作数
        
        def update_progress():
            nonlocal progress_counter
            progress_counter += 1
            if self.progress_callback:
                progress = min(100, (progress_counter / total_operations) * 100)
                self.progress_callback(progress)
        
        def arctan(x, terms=None):
            """计算arctan(x)"""
            if terms is None:
                terms = precision // 2 + 10
            
            x_decimal = Decimal(1) / Decimal(x)
            x_squared = x_decimal * x_decimal
            
            result = Decimal(0)
            term = x_decimal
            
            for i in range(terms):
                update_progress()
                
                if i % 2 == 0:
                    result += term / (2 * i + 1)
                else:
                    result -= term / (2 * i + 1)
                
                term *= x_squared
        
            return result
        
        # Machin公式: π/4 = 4*arctan(1/5) - arctan(1/239)
        pi_quarter = 4 * arctan(5) - arctan(239)
        pi = 4 * pi_quarter
        
        # 格式化输出
        pi_str = str(pi)
        if '.' in pi_str:
            integer_part, decimal_part = pi_str.split('.')
            if len(decimal_part) > precision:
                decimal_part = decimal_part[:precision]
            result = f"{integer_part}.{decimal_part}"
        else:
            result = pi_str
        
        # 确保进度达到100%
        if self.progress_callback:
            self.progress_callback(100.0)
        
        return result
    
    def _factorial(self, n):
        """计算阶乘"""
        if n <= 1:
            return 1
        result = 1
        for i in range(2, n + 1):
            result *= i
        return result
    
    def calculate_pi_simple(self, precision: int) -> str:
        """
        使用简单的级数算法计算Pi (用于快速测试)
        使用Leibniz公式: π/4 = 1 - 1/3 + 1/5 - 1/7 + ...
        """
        getcontext().prec = precision + 50
        
        # 估算需要的项数
        terms_needed = precision * 10  # 这个算法收敛很慢，需要很多项
        
        pi_quarter = Decimal(0)
        progress_update_interval = max(1, terms_needed // 100)  # 最多更新100次
        
        for i in range(terms_needed):
            if self.progress_callback and i % progress_update_interval == 0:
                progress = (i + 1) / terms_needed * 100
                self.progress_callback(progress)
            
            denominator = 2 * i + 1
            if i % 2 == 0:
                pi_quarter += Decimal(1) / Decimal(denominator)
            else:
                pi_quarter -= Decimal(1) / Decimal(denominator)
        
        pi = 4 * pi_quarter
        
        # 格式化输出
        pi_str = str(pi)
        if '.' in pi_str:
            integer_part, decimal_part = pi_str.split('.')
            if len(decimal_part) > precision:
                decimal_part = decimal_part[:precision]
            result = f"{integer_part}.{decimal_part}"
        else:
            result = pi_str
        
        # 确保进度达到100%
        if self.progress_callback:
            self.progress_callback(100.0)
        
        return result


def calculate_pi_with_progress(precision: int, progress_callback=None) -> str:
    """
    便捷函数：计算Pi并提供进度回调
    """
    calculator = PiCalculator()
    if progress_callback:
        calculator.set_progress_callback(progress_callback)
    
    # 根据精度选择算法
    if precision <= 100:
        return calculator.calculate_pi_simple(precision)
    elif precision <= 10000:
        return calculator.calculate_pi_machin(precision)
    else:
        return calculator.calculate_pi_chudnovsky(precision)


if __name__ == "__main__":
    # 测试代码
    def test_progress(progress):
        print(f"Progress: {progress:.1f}%")
    
    print("Testing Pi calculation...")
    result = calculate_pi_with_progress(50, test_progress)
    print(f"Pi (50 decimal places): {result}")