#!/bin/bash

# 部署脚本 - 小美·语音润色

APP_NAME="voice-polish-web"
PORT=8200

# 颜色输出
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${GREEN}>>> 开始部署 $APP_NAME ...${NC}"

# 1. 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo "错误: 未找到 Docker，请先安装 Docker。"
    exit 1
fi

# 2. 构建 Docker 镜像
echo -e "${GREEN}>>> 构建 Docker 镜像...${NC}"
docker build -t $APP_NAME:latest .

if [ $? -ne 0 ]; then
    echo "错误: 镜像构建失败"
    exit 1
fi

# 3. 停止并删除旧容器
if [ "$(docker ps -aq -f name=$APP_NAME)" ]; then
    echo -e "${GREEN}>>> 停止旧容器...${NC}"
    docker stop $APP_NAME
    docker rm $APP_NAME
fi

# 4. 检查 .env 文件
if [ ! -f .env ]; then
    echo "警告: 未找到 .env 文件，请确保已配置环境变量，或者在启动时传入。"
    touch .env
fi

# 5. 启动新容器
echo -e "${GREEN}>>> 启动新容器...${NC}"
# --restart unless-stopped: 容器退出后自动重启 (除非手动停止)
# -v $(pwd)/.env:/app/.env: 挂载本地 .env 文件
docker run -d \
  --name $APP_NAME \
  --restart unless-stopped \
  -p $PORT:8000 \
  -v "$(pwd)/.env":/app/.env \
  $APP_NAME:latest

echo -e "${GREEN}>>> 部署完成!${NC}"
echo -e "容器运行在端口: $PORT"
echo -e "查看日志: docker logs -f $APP_NAME"

echo -e "\n${GREEN}>>> 推荐 Nginx 配置 (HTTPS):${NC}"
echo "server {"
echo "    listen 443 ssl;"
echo "    server_name your-domain.com;"
echo "    ssl_certificate /path/to/cert.pem;"
echo "    ssl_certificate_key /path/to/key.pem;"
echo "    "
echo "    location / {"
echo "        proxy_pass http://127.0.0.1:$PORT;"
echo "        proxy_set_header Host \$host;"
echo "        proxy_set_header X-Real-IP \$remote_addr;"
echo "        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;"
echo "        proxy_set_header X-Forwarded-Proto \$scheme;"
echo "    }"
echo "}"
