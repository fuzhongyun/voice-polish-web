# 使用官方 Python 3.12 精简版镜像
FROM python:3.12-slim

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    # 设置时区
    TZ=Asia/Shanghai \
    # 配置 pip/uv 镜像源 (阿里云)
    UV_INDEX_URL=https://mirrors.aliyun.com/pypi/simple/

# 替换 apt 源为阿里云镜像 (Debian 12 bookworm)
RUN sed -i 's/deb.debian.org/mirrors.aliyun.com/g' /etc/apt/sources.list.d/debian.sources

# 安装系统依赖 (FFmpeg 用于音频转码)
RUN apt-get update && \
    apt-get install -y --no-install-recommends ffmpeg && \
    rm -rf /var/lib/apt/lists/*

# 安装 uv 包管理器
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# 设置工作目录
WORKDIR /app

# 复制依赖定义文件
COPY pyproject.toml uv.lock ./

# 使用 uv 安装依赖 (生成 .venv)
# --frozen: 严格按照 lock 文件安装
# --no-cache: 减小镜像体积
RUN uv sync --frozen --no-cache

# 将虚拟环境加入 PATH
ENV PATH="/app/.venv/bin:$PATH"

# 复制项目代码 (注意 .dockerignore 会排除不必要的文件)
COPY . .

# 暴露端口
EXPOSE 8000

# 启动命令 (使用 uvicorn 启动 FastAPI)
# 注意：app.main:app 指向 app/main.py 中的 app 对象
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
