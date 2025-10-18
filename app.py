"""
Pi计算Web应用
使用Flask和SocketIO实现实时进度更新
"""

from flask import Flask, render_template, request, jsonify
from flask_socketio import SocketIO, emit
import threading
import time
from pi_calculator import calculate_pi_with_progress

app = Flask(__name__)
app.config['SECRET_KEY'] = 'pi-calculator-secret-key'

# 配置Socket.IO
socketio = SocketIO(
    app, 
    cors_allowed_origins="*",
    logger=False,  # 在生产环境中关闭日志
    engineio_logger=False,
    async_mode='threading'
)

# Socket.IO初始化完成

# 全局变量存储计算状态
calculation_status = {
    'is_calculating': False,
    'current_precision': 0,
    'result': '',
    'progress': 0,
    'error': None
}


@app.route('/')
def index():
    """主页"""
    return render_template('index.html')


@app.route('/test')
def test_page():
    """测试页面"""
    return app.send_static_file('test.html')


@app.route('/api/status')
def get_status():
    """获取当前计算状态"""
    return jsonify(calculation_status)


@socketio.on('start_calculation')
def handle_calculation(data):
    """处理开始计算请求"""
    try:
        precision = int(data.get('precision', 10))
        
        if calculation_status['is_calculating']:
            emit('error', {'message': '已有计算任务在进行中，请等待完成'})
            return
        
        if precision <= 0 or precision > 100000:
            emit('error', {'message': '精度必须在1-100000之间'})
            return
        
        # 重置状态
        calculation_status.update({
            'is_calculating': True,
            'current_precision': precision,
            'result': '',
            'progress': 0,
            'error': None
        })
        
        emit('calculation_started', {'precision': precision})
        
        # 在新线程中执行计算
        thread = threading.Thread(target=calculate_pi_thread, args=(precision,))
        thread.daemon = True
        thread.start()
        
    except ValueError:
        emit('error', {'message': '精度必须是有效的数字'})
    except Exception as e:
        emit('error', {'message': f'启动计算时发生错误: {str(e)}'})


def calculate_pi_thread(precision):
    """在后台线程中计算Pi"""
    try:
        def progress_callback(progress):
            """进度回调函数"""
            calculation_status['progress'] = progress
            socketio.emit('progress_update', {
                'progress': progress,
                'precision': precision
            })
            time.sleep(0.005)  # 小延迟以避免过频更新
        
        # 通知计算开始
        socketio.emit('calculation_status', {'status': '开始计算Pi...', 'progress': 0})
        
        # 执行计算
        result = calculate_pi_with_progress(precision, progress_callback)
        
        # 更新状态
        calculation_status.update({
            'is_calculating': False,
            'result': result,
            'progress': 100,
            'error': None
        })
        
        # 通知计算完成
        socketio.emit('calculation_complete', {
            'result': result,
            'precision': precision,
            'status': '计算完成！'
        })
        
    except Exception as e:
        # 处理错误
        error_msg = f'计算过程中发生错误: {str(e)}'
        calculation_status.update({
            'is_calculating': False,
            'result': '',
            'progress': 0,
            'error': error_msg
        })
        
        socketio.emit('calculation_error', {
            'error': error_msg,
            'precision': precision
        })


@socketio.on('stop_calculation')
def handle_stop_calculation():
    """处理停止计算请求"""
    if calculation_status['is_calculating']:
        calculation_status.update({
            'is_calculating': False,
            'result': '',
            'progress': 0,
            'error': '计算被用户停止'
        })
        emit('calculation_stopped', {'message': '计算已停止'})
    else:
        emit('error', {'message': '没有正在进行的计算任务'})


@socketio.on('connect')
def handle_connect():
    """客户端连接处理"""
    emit('connected', {
        'message': '已连接到Pi计算服务器',
        'status': calculation_status
    })


@socketio.on('disconnect')
def handle_disconnect():
    """客户端断开连接处理"""
    pass


@app.route('/api/calculate', methods=['POST'])
def api_calculate():
    """RESTful API接口计算Pi"""
    try:
        data = request.get_json()
        precision = int(data.get('precision', 10))
        
        if precision <= 0 or precision > 100000:
            return jsonify({'error': '精度必须在1-100000之间'}), 400
        
        if calculation_status['is_calculating']:
            return jsonify({'error': '已有计算任务在进行中'}), 409
        
        # 简单计算（不支持实时进度）
        result = calculate_pi_with_progress(precision)
        
        return jsonify({
            'result': result,
            'precision': precision,
            'status': 'success'
        })
        
    except ValueError:
        return jsonify({'error': '精度必须是有效的数字'}), 400
    except Exception as e:
        return jsonify({'error': f'计算错误: {str(e)}'}), 500


if __name__ == '__main__':
    print("启动Pi计算Web服务器...")
    print("访问地址: http://localhost:9091")
    print("按 Ctrl+C 停止服务器")
    
    try:
        socketio.run(app, host='0.0.0.0', port=9091, debug=True)
    except KeyboardInterrupt:
        print("\n服务器已停止")
    except Exception as e:
        print(f"服务器启动失败: {e}")