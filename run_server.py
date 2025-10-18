#!/usr/bin/env python3
"""
Pi计算器Web服务器启动脚本
"""

from app import app, socketio
import webbrowser
import threading
import time

def open_browser():
    """延迟后打开浏览器"""
    time.sleep(2)
    try:
        webbrowser.open("http://localhost:9091")
        print("🔍 已在浏览器中打开Web界面")
    except:
        print("⚠️  无法自动打开浏览器，请手动访问: http://localhost:9091")

def main():
    print("🌐 启动Pi计算器Web服务器...")
    print("🔗 访问地址: http://localhost:9091")
    print("🔗 测试页面: http://localhost:9091/test")
    print("💡 按 Ctrl+C 停止服务器")
    print("-" * 60)
    
    # 启动浏览器打开线程
    browser_thread = threading.Thread(target=open_browser)
    browser_thread.daemon = True
    browser_thread.start()
    
    try:
        # 启动服务器
        socketio.run(
            app, 
            host='0.0.0.0', 
            port=9091, 
            debug=False,
            use_reloader=False,
            log_output=True
        )
    except KeyboardInterrupt:
        print("\n\n🛑 Web服务器已停止")
    except Exception as e:
        print(f"❌ 服务器启动失败: {e}")

if __name__ == '__main__':
    main()