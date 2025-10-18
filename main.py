#!/usr/bin/env python3
"""
Pi计算器主程序
命令行界面，询问用户计算精度并启动Web服务器
"""

import sys
import os
import threading
import time
import webbrowser
from pi_calculator import calculate_pi_with_progress
from app import app, socketio


def print_banner():
    """打印程序欢迎界面"""
    banner = """
╔══════════════════════════════════════════════════════════╗
║                    π 高精度计算器                           ║
║                  Pi High-Precision Calculator            ║
╠══════════════════════════════════════════════════════════╣
║  使用高精度算法计算圆周率到任意小数位数                          ║
║  Calculate Pi to arbitrary decimal places                ║
╚══════════════════════════════════════════════════════════╝
"""
    print(banner)


def print_help():
    """打印帮助信息"""
    help_text = """
使用方法:
1. 直接运行: python main.py
   - 启动Web服务器，在浏览器中使用图形界面

2. 命令行模式: python main.py --cli
   - 在命令行中直接计算Pi

3. 指定精度: python main.py --cli --precision 1000
   - 直接计算指定精度的Pi值

4. 帮助信息: python main.py --help
   - 显示此帮助信息

算法说明:
- 精度 <= 100: 使用 Leibniz 级数 (适合演示)
- 精度 <= 10000: 使用 Machin 公式 (高效)
- 精度 > 10000: 使用 Chudnovsky 算法 (极高精度)

快捷键:
- Web界面: Enter键开始计算, Escape键停止计算
- 命令行: Ctrl+C 中断计算

服务器地址: http://localhost:9091
"""
    print(help_text)


def ask_precision():
    """询问用户要计算的精度"""
    while True:
        try:
            print("\n" + "="*60)
            print("计算Pi的小数位数设置")
            print("="*60)
            print("推荐设置:")
            print("  - 快速演示: 50-100 位")
            print("  - 一般使用: 500-1000 位") 
            print("  - 高精度: 5000-10000 位")
            print("  - 极限挑战: 50000+ 位 (需要较长时间)")
            print()
            
            precision_str = input("请输入要计算的小数位数 (1-100000): ").strip()
            
            if not precision_str:
                print("❌ 输入不能为空，请重新输入")
                continue
                
            precision = int(precision_str)
            
            if precision <= 0:
                print("❌ 精度必须大于0，请重新输入")
                continue
            elif precision > 100000:
                print("❌ 精度不能超过100000位，请重新输入")
                continue
            elif precision > 10000:
                confirm = input(f"⚠️  您选择了{precision}位精度，计算可能需要很长时间。确认继续？(y/N): ").strip().lower()
                if confirm not in ['y', 'yes', '是']:
                    continue
            
            return precision
            
        except ValueError:
            print("❌ 请输入有效的数字")
        except KeyboardInterrupt:
            print("\n\n👋 程序已退出")
            sys.exit(0)


def calculate_pi_cli(precision):
    """在命令行中计算Pi"""
    print(f"\n🚀 开始计算Pi到{precision}位小数...")
    print("💡 提示: 按 Ctrl+C 可以中断计算")
    print()
    
    # 进度回调函数
    progress_bar_length = 50
    last_progress = -1
    
    def progress_callback(progress):
        nonlocal last_progress
        if int(progress) != last_progress:
            last_progress = int(progress)
            filled = int(progress_bar_length * progress / 100)
            bar = "█" * filled + "░" * (progress_bar_length - filled)
            print(f"\r📊 计算进度: {bar} {progress:5.1f}%", end="", flush=True)
    
    try:
        start_time = time.time()
        result = calculate_pi_with_progress(precision, progress_callback)
        end_time = time.time()
        
        print()  # 换行
        print("✅ 计算完成!")
        print(f"⏱️  计算用时: {end_time - start_time:.2f} 秒")
        print(f"🎯 计算精度: {precision} 位小数")
        print(f"⚡ 计算速度: {precision / (end_time - start_time):.0f} 位/秒")
        print()
        print("📋 Pi的值:")
        print("-" * 60)
        
        # 格式化输出Pi值
        if len(result) > 100:
            # 如果结果太长，分段显示
            print(f"π = {result[:50]}")
            for i in range(50, len(result), 60):
                chunk = result[i:i+60]
                print(f"    {chunk}")
        else:
            print(f"π = {result}")
        
        print("-" * 60)
        print()
        
        # 询问是否保存结果
        save = input("💾 是否将结果保存到文件？(y/N): ").strip().lower()
        if save in ['y', 'yes', '是']:
            save_result_to_file(result, precision)
        
        # 询问是否启动Web服务器
        web = input("🌐 是否启动Web服务器查看结果？(y/N): ").strip().lower()
        if web in ['y', 'yes', '是']:
            print("🚀 启动Web服务器...")
            return True
            
    except KeyboardInterrupt:
        print("\n\n⚠️  计算被用户中断")
    except Exception as e:
        print(f"\n❌ 计算出错: {e}")
    
    return False


def save_result_to_file(result, precision):
    """将结果保存到文件"""
    try:
        filename = f"pi_{precision}_digits_{int(time.time())}.txt"
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(f"Pi计算结果\n")
            f.write(f"精度: {precision} 位小数\n")
            f.write(f"计算时间: {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"\nπ = {result}\n")
        
        print(f"✅ 结果已保存到文件: {filename}")
    except Exception as e:
        print(f"❌ 保存文件失败: {e}")


def start_web_server():
    """启动Web服务器"""
    print("\n🌐 启动Pi计算Web服务器...")
    print("📱 Web界面功能:")
    print("   - 实时计算进度显示")
    print("   - 动态进度条")
    print("   - 计算统计信息")
    print("   - 支持停止/重新开始计算")
    print()
    print("🔗 访问地址: http://localhost:9091")
    print("💡 按 Ctrl+C 停止服务器")
    print("-" * 60)
    
    try:
        # 尝试自动打开浏览器
        def open_browser():
            time.sleep(1.5)  # 等待服务器启动
            try:
                webbrowser.open("http://localhost:9091")
                print("🔍 已在浏览器中打开Web界面")
            except:
                pass  # 忽略浏览器打开失败
        
        browser_thread = threading.Thread(target=open_browser)
        browser_thread.daemon = True
        browser_thread.start()
        
        # 启动Flask服务器
        socketio.run(app, host='0.0.0.0', port=9091, debug=False, use_reloader=False, log_output=True)
        
    except KeyboardInterrupt:
        print("\n\n🛑 Web服务器已停止")
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")


def main():
    """主函数"""
    # 解析命令行参数
    args = sys.argv[1:]
    
    if '--help' in args or '-h' in args:
        print_banner()
        print_help()
        return
    
    print_banner()
    
    if '--cli' in args:
        # 命令行模式
        precision = None
        
        # 检查是否指定了精度
        for i, arg in enumerate(args):
            if arg == '--precision' and i + 1 < len(args):
                try:
                    precision = int(args[i + 1])
                    if precision <= 0 or precision > 100000:
                        raise ValueError("精度必须在1-100000之间")
                except ValueError as e:
                    print(f"❌ 精度参数错误: {e}")
                    return
                break
        
        if precision is None:
            precision = ask_precision()
        
        start_web = calculate_pi_cli(precision)
        if start_web:
            start_web_server()
    else:
        # Web服务器模式
        print("🌟 选择运行模式:")
        print("  1. 启动Web服务器 (推荐)")
        print("  2. 命令行计算模式") 
        print("  3. 显示帮助信息")
        print()
        
        try:
            choice = input("请选择模式 (1-3) [默认: 1]: ").strip()
            
            if choice == '2':
                precision = ask_precision()
                start_web = calculate_pi_cli(precision)
                if start_web:
                    start_web_server()
            elif choice == '3':
                print_help()
            else:
                # 默认启动Web服务器
                start_web_server()
                
        except KeyboardInterrupt:
            print("\n\n👋 程序已退出")
            return


if __name__ == "__main__":
    main()
