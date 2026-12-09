#!/bin/bash
# 蛊王平台一键部署脚本（后端部分）
# 用法：在服务器上以 root 或 sudo 用户执行 bash deploy.sh
set -e

echo "=== 1. 备份 nginx 配置 ==="
sudo cp -r /etc/nginx /etc/nginx.bak.$(date +%Y%m%d)
echo "已备份到 /etc/nginx.bak.$(date +%Y%m%d)"

echo ""
echo "=== 2. 拉取蛊王代码 ==="
sudo mkdir -p /var/www/guwang
sudo chown $USER:$USER /var/www/guwang
if [ -d /var/www/guwang/.git ]; then
  cd /var/www/guwang && git pull
else
  git clone https://github.com/zengziyu1312007-rgb/guwang-collab.git /var/www/guwang
fi
echo "代码已就位 /var/www/guwang"

echo ""
echo "=== 3. 创建后端服务（开机自启） ==="
sudo tee /etc/systemd/system/guwang.service > /dev/null <<'EOF'
[Unit]
Description=Guwang Platform Backend
After=network.target
[Service]
User=www-data
WorkingDirectory=/var/www/guwang
Environment=PORT=8765
ExecStart=/usr/bin/python3 /var/www/guwang/app.py
Restart=always
[Install]
WantedBy=multi-user.target
EOF
sudo chown -R www-data:www-data /var/www/guwang
sudo systemctl daemon-reload
sudo systemctl enable guwang
sudo systemctl restart guwang
echo "后端服务已启动"

echo ""
echo "=== 4. 验证后端在跑 ==="
sleep 1
if curl -s http://127.0.0.1:8765/api/works; then
  echo ""
  echo "后端OK，返回了数据"
else
  echo "后端可能没起来，查看日志：sudo journalctl -u guwang -n 20"
  exit 1
fi

echo ""
echo "=== 5. 查找 peter-ai 的 nginx 配置文件 ==="
CONF=$(sudo grep -rl "peter-ai" /etc/nginx/sites-available /etc/nginx/conf.d 2>/dev/null | head -1)
if [ -n "$CONF" ]; then
  echo "找到了：$CONF"
  if sudo grep -q "location /guwang/" "$CONF"; then
    echo "该文件已包含 /guwang/ 配置，无需重复添加"
  else
    echo "需要手动在该文件的 server { ... } 块内加入 location /guwang/（见下方说明）"
  fi
else
  echo "没在 sites-available/conf.d 找到 peter-ai 配置，试试：sudo grep -rl peter-ai /etc/nginx/"
  CONF="（未找到，需手动定位）"
fi

echo ""
echo "========================================"
echo "后端部署完成。还差最后一步：配 nginx 反代"
echo "========================================"
echo ""
echo "编辑这个文件：sudo nano $CONF"
echo "在 server { ... } 块里面加入："
echo ""
echo "    location /guwang/ {"
echo "        proxy_pass http://127.0.0.1:8765/;"
echo "        proxy_set_header Host \$host;"
echo "        proxy_set_header X-Real-IP \$remote_addr;"
echo "        proxy_set_header X-Forwarded-For \$proxy_add_x_forwarded_for;"
echo "    }"
echo ""
echo "保存后执行：sudo nginx -t && sudo systemctl reload nginx"
echo ""
echo "然后访问 https://peter-ai.cn/guwang/ 看排行榜"
