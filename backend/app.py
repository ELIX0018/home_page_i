from flask import Flask, jsonify, request
from flask_cors import CORS
import json
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

# 配置文件路径
CONFIG_PATH = os.path.join(os.path.dirname(__file__), '..', 'config', 'config.json')
# 留言文件路径
MESSAGES_PATH = os.path.join(os.path.dirname(__file__), '..', 'data', 'messages.json')

# 确保data目录存在
os.makedirs(os.path.dirname(MESSAGES_PATH), exist_ok=True)

# 初始化留言文件
if not os.path.exists(MESSAGES_PATH):
    with open(MESSAGES_PATH, 'w', encoding='utf-8') as f:
        json.dump([], f)

@app.route('/api/config', methods=['GET'])
def get_config():
    """获取个人主页配置"""
    try:
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return jsonify(config)
    except FileNotFoundError:
        return jsonify({"error": "配置文件未找到"}), 404
    except json.JSONDecodeError:
        return jsonify({"error": "配置文件格式错误"}), 500

@app.route('/api/config', methods=['POST'])
def update_config():
    """更新个人主页配置"""
    try:
        new_config = request.get_json()
        
        if not isinstance(new_config, dict):
            return jsonify({"success": False, "error": "配置格式错误，必须是对象"}), 400
        
        with open(CONFIG_PATH, 'r', encoding='utf-8') as f:
            json.load(f)
        
        with open(CONFIG_PATH, 'w', encoding='utf-8') as f:
            json.dump(new_config, f, ensure_ascii=False, indent=2)
        
        return jsonify({"success": True, "message": "配置已更新"})
    except json.JSONDecodeError as e:
        return jsonify({"success": False, "error": f"JSON 格式错误: {str(e)}"}), 400
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/messages', methods=['GET'])
def get_messages():
    """获取所有留言"""
    try:
        with open(MESSAGES_PATH, 'r', encoding='utf-8') as f:
            messages = json.load(f)
        return jsonify(messages)
    except FileNotFoundError:
        return jsonify([])

@app.route('/api/messages', methods=['POST'])
def add_message():
    """添加新留言"""
    try:
        data = request.get_json()
        content = data.get('content', '').strip()
        
        if not content:
            return jsonify({"error": "留言内容不能为空"}), 400
        
        # 读取现有留言
        with open(MESSAGES_PATH, 'r', encoding='utf-8') as f:
            messages = json.load(f)
        
        # 创建新留言
        new_message = {
            'id': len(messages) + 1,
            'content': content,
            'created_at': datetime.now().isoformat()
        }
        
        # 添加到列表并保存
        messages.append(new_message)
        with open(MESSAGES_PATH, 'w', encoding='utf-8') as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
        
        return jsonify(new_message), 201
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/messages/<int:message_id>', methods=['DELETE'])
def delete_message(message_id):
    """删除留言"""
    try:
        with open(MESSAGES_PATH, 'r', encoding='utf-8') as f:
            messages = json.load(f)
        
        # 查找并删除留言
        messages = [m for m in messages if m['id'] != message_id]
        
        with open(MESSAGES_PATH, 'w', encoding='utf-8') as f:
            json.dump(messages, f, ensure_ascii=False, indent=2)
        
        return jsonify({"success": True})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
