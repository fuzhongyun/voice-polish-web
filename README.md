# 小美 · 语音润色 (Voice Polish Web)

一个移动端优先的 Web 应用，通过长按录音，自动将口语转化为书面语，并按指定风格（平和、简洁、强势等）进行润色优化。

![Screenshot](docs/screenshot_placeholder.png)

## 功能特性

- **长按录音**：仿微信语音体验，松开即发。
- **多种风格**：支持平和、简洁、不拖沓、礼貌、强势、可执行等多种优化风格。
- **强度调节**：支持轻柔、标准、强化三档优化强度。
- **隐私安全**：无账号体系，不保存录音和文本，阅后即焚。
- **移动端适配**：针对 iOS/Android 优化，支持 PWA 体验。

## 技术栈

- **前端**：原生 HTML/CSS/JS (无框架依赖)
- **后端**：Python FastAPI
- **ASR**：阿里云 FunASR (Paraformer)
- **LLM**：字节跳动豆包 (Doubao-Pro)
- **部署**：Docker + Nginx

## 快速开始

### 1. 准备工作

确保已安装：
- Python 3.12+
- FFmpeg (用于音频转码)
- `uv` (推荐) 或 `pip`

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填入 Key：

```bash
cp .env.example .env
```

```ini
# .env
ALIYUN_ASR_API_KEY=your_aliyun_key
DOUBAO_API_KEY=your_doubao_key
DOUBAO_MODEL_ID=your_model_id
```

### 3. 本地运行 (开发模式)

本项目采用混合开发模式：
- **开发阶段**：使用全局虚拟环境 (`/home/lsxd/global-venv`)
- **生产阶段**：使用 Docker 容器

#### 首次设置

```bash
# 1. 激活全局环境
source /home/lsxd/global-venv/bin/activate

# 2. 安装项目依赖 (使用 uv 加速)
cd /mnt/d/code/IDE/voice-polish-web
uv pip install -e .  # -e 开启编辑模式，代码修改即时生效
```

#### 启动服务

```bash
# 确保已激活环境
# source /home/lsxd/global-venv/bin/activate

# 启动 FastAPI 服务
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

访问 `http://localhost:8000` 即可开始调试。

## 生产环境部署 (Docker)

推荐使用 Docker 进行部署，无需手动安装 Python 和 FFmpeg。

### 1. 构建与启动

将项目代码上传至服务器，运行：

```bash
# 添加执行权限
chmod +x deploy.sh

# 一键部署
./deploy.sh
```

### 2. 配置 HTTPS (必须)

由于浏览器安全限制，**录音功能 (getUserMedia) 必须在 HTTPS 环境下才能使用**（localhost 除外）。
请配置 Nginx 反向代理并启用 SSL。

**Nginx 配置示例：**

```nginx
server {
    listen 443 ssl;
    server_name your-domain.com;

    # SSL 证书路径
    ssl_certificate /etc/nginx/cert/your-domain.pem;
    ssl_certificate_key /etc/nginx/cert/your-domain.key;

    location / {
        proxy_pass http://127.0.0.1:8000;
        
        # 传递真实 IP 和协议头
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        
        # 支持 WebSocket (如果需要)
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
    }
}
```

### 3. 常见问题

**Q: 局域网访问 (192.168.x.x) 无法录音？**
A: 浏览器限制非 HTTPS 环境下禁用麦克风。
- **解决方案 A (生产)**: 配置 HTTPS 域名。
- **解决方案 B (调试)**: 在 Chrome/Edge 打开 `chrome://flags/#unsafely-treat-insecure-origin-as-secure`，填入 `http://192.168.x.x:8000` 并启用。

**Q: 上传空音频报错？**
A: 请确保麦克风正常工作。如果录音时间过短或无声，ASR 可能无法识别内容。
