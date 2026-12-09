# 蛊王中台 · 切片矩阵分发平台

蛊王矩阵IP的切片分发中台页面：作品展示、切片手招募、加入流程、联系管理。

## 项目结构

```
蛊王中台/
├── index.html      # 单页主体（导航 / Hero / 作品矩阵 / 加入流程 / 联系管理）
├── style.css       # 样式（深色品牌风，响应式）
└── README.md       # 本文件
```

## 本地预览

直接用浏览器打开 `index.html` 即可；或起一个静态服务：

```bash
cd 蛊王中台
python3 -m http.server 8080
# 浏览器访问 http://localhost:8080
```

## 需要填充的占位内容

上线前替换以下占位：

1. **作品矩阵**（`#worksGrid`）：目前是 6 张占位卡。接入后端后用 `/api/works` 动态填充真实作品（封面、标题、账号、播放数）。
2. **数据统计**（`hero__stats`）：`stat-accounts / stat-works / stat-views` 目前是占位 `—`，接入 `/api/stats` 后填充。
3. **联系管理**（`#contact`）：4 张管理卡片的昵称和微信号目前是「待填写」。
4. **注册入口**：`#join` 的注册按钮目前指向 `#contact`，接入注册后端后改为真实注册页/小程序链接。

## 部署

### 方式一：静态托管（最快）
- GitHub Pages / CNB Pages / Vercel：push 后自动部署，绑自定义域名。

### 方式二：自有服务器
- 把 `index.html` + `style.css` 上传到服务器 web 根目录（如 nginx 的 `/var/www/guwang`）。
- nginx 配置 server 块指向该目录，绑域名 + HTTPS（certbot）。

## 后续：接后端

当前是纯静态展示页。要实现「注册 / 数据回传 / 统计 / 分佣」完整中台，需另搭后端（数据库 + API）。
