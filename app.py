"""最简 CI/CD 演示应用：两个接口就够用了。"""
from flask import Flask, jsonify

app = Flask(__name__)


@app.route("/")
def index():
    """首页：返回一句问候，用来验证服务活着。"""
    return jsonify(message="CI/CD Demo is running!")


@app.route("/health")
def health():
    """健康检查接口：生产环境部署后常用来做存活探测。"""
    return jsonify(status="ok")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
