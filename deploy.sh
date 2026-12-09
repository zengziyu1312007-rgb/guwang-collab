#!/bin/bash
# 蛊王平台后端部署脚本（在服务器上以 root 执行：bash deploy.sh）
# 代码：https://github.com/zengziyu1312007-rgb/guwang-collab
# 线上地址：https://peter-ai.cn/guwang/
# 数据目录：/var/lib/guwang/data.json（与代码分离，git 更新不丢记录）
set -e

APP_DIR=/var/www/guwang
DATA_DIR=/var/lib/guwang
PORT=8765

echo "=== 1. 拉取代码 ==="
if [ -d "$APP_DIR/.git" ]; then
  git -C "$APP_DIR" pull
else
  git clone https://github.com/zengziyu1312007-rgb/guwang-collab.git "$APP_DIR"
fi

echo "=== 2. 准备数据目录 ==="
mkdir -p "$DATA_DIR"
chown www-data:www-data "$DATA_DIR"
chmod 755 "$DATA_DIR"
[ -f "$DATA_DIR/data.json" ] || printf "[]" > "$DATA_DIR/data.json"
chown www-data:www-data "$DATA_DIR/data.json"
chmod 644 "$DATA_DIR/data.json"

echo "=== 3. 安装并启动 systemd 服务（开机自启） ==="
cat > /etc/systemd/system/guwang.service <<'EOF'
[Unit]
Description=Guwang Platform Backend
After=network.target

[Service]
Type=simple
User=www-data
Group=www-data
WorkingDirectory=/var/www/guwang
Environment=PORT=8765
Environment=HOST=127.0.0.1
Environment=DATA_FILE=/var/lib/guwang/data.json
ExecStart=/usr/bin/python3 /var/www/guwang/app.py
Restart=always
RestartSec=3
UMask=0077
NoNewPrivileges=true
ProtectHome=true
ProtectSystem=strict
ReadWritePaths=/var/lib/guwang
RestrictAddressFamilies=AF_INET AF_INET6

[Install]
WantedBy=multi-user.target
EOF

systemctl daemon-reload
systemctl enable guwang
systemctl restart guwang

echo "=== 4. 验证后端 ==="
sleep 1.5
if curl -s "http://127.0.0.1:$PORT/api/works" >/dev/null; then
  echo "后端 OK：127.0.0.1:$PORT"
else
  echo "后端未起来，查看日志：journalctl -u guwang -n 30"
  exit 1
fi

echo "=== 5. nginx 反代（已在 sites-available/peter-ai-https 配置） ==="
echo "  location ^~ /guwang/ { proxy_pass http://127.0.0.1:8765/; ... }"
echo "  首次部署若缺该段，补入后执行：nginx -t && systemctl reload nginx"
echo ""
echo "完成：https://peter-ai.cn/guwang/"
