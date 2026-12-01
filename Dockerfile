# 基础镜像：官方精简版 Python（与 CI 中的 Python 版本保持一致）
FROM python:3.12-slim

WORKDIR /app

# 先只复制依赖清单再安装，利用 Docker 层缓存：
# 之后改代码重新构建时，依赖没变就不会重新下载安装
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 再复制其余代码
COPY . .

EXPOSE 5000

CMD ["python", "app.py"]
