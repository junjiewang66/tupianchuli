import json
import requests
from flask import Flask, request, jsonify, send_file

app = Flask(__name__, static_url_path='', static_folder='.', template_folder='.')

# 1. 主页路由
@app.route('/')
def home():
    # Render 会自动寻找当前目录下的 index.html
    return send_file('index.html')

# 2. 代理请求接口
@app.route('/proxy_request', methods=['POST'])
def proxy_request():
    try:
        frontend_data = request.json
        api_key = request.headers.get('Authorization')
        
        # 阿里云 API 地址
        aliyun_url = "https://dashscope.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation"
        
        # 构造请求头 (注意：已移除 X-DashScope-WorkSpace 以防止权限错误)
        headers = {
            "Content-Type": "application/json",
            "Authorization": api_key
        }

        print(f"🔄 收到请求，正在转发... 模型: {frontend_data.get('model')}")

        # 发送请求给阿里云
        resp = requests.post(aliyun_url, headers=headers, json=frontend_data)
        
        # 如果阿里云返回错误，打印并透传给前端
        if resp.status_code != 200:
            print(f"❌ 阿里云报错: {resp.text}")
            return jsonify({
                "code": "AliyunError", 
                "message": f"阿里云报错 ({resp.status_code}): {resp.text}"
            }), resp.status_code

        # 成功，返回 JSON
        return jsonify(resp.json())

    except Exception as e:
        print(f"❌ 服务器内部错误: {e}")
        return jsonify({"code": "ServerError", "message": str(e)}), 500

if __name__ == '__main__':
    # 本地运行时使用，Render 会使用 Gunicorn 启动，忽略这里
    app.run(port=5000, debug=True)