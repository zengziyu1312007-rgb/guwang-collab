# 蛊王合作 · 资源与记录平台

蛊王矩阵IP合作体系的整体资源入口：史官记录、方法论、张景南Agent分身商业版、切片矩阵作品榜与提交入口。

## 项目结构

```
蛊王中台/
├── platform.html   # 蛊王合作资源平台首页（史官记录/方法论/张景南分身/切片矩阵入口）
├── rank.html       # 单条作品影响力排行榜（tab切换/排序维度/平台筛选）
├── submit.html     # 作品提交入口（粘贴链接自动抓封面/标题/平台，手动填互动数据）
├── index.html      # 切片分发中台展示页（作品矩阵/如何加入/联系管理）
├── app.py          # 后端服务：链接解析(og:image/meta) + 作品入库 + 排行榜读取
├── style.css       # 全站样式（深色品牌风，响应式）
├── data.json       # 提交的作品数据（运行时生成；线上落在 /var/lib/guwang/data.json）
└── README.md       # 本文件
```

## 功能模块

| 模块 | 页面 | 说明 |
|---|---|---|
| 资源平台首页 | platform.html | 蛊王合作整体入口，聚合所有模块 |
| 史官记录 | platform.html#system | 蛊王体系事件编年（时间线） |
| 方法论 | platform.html#system | 切片三原则、影响力公式、矩阵漏斗 |
| 张景南Agent分身 | platform.html#agent | AI分身商业版介绍与入口 |
| 作品排行榜 | rank.html | 单条影响力/点赞/收藏/评论/转发排序 |
| 作品提交 | submit.html | 粘贴链接→自动抓封面→填数据→上榜 |
| 切片中台 | index.html | 作品矩阵展示与招募 |

## 本地运行

需 Python 3（后端依赖标准库，无需安装）：

```bash
cd 蛊王中台
python3 app.py
# 浏览器访问 http://localhost:3000
```

## 影响力指数公式（暂定）

```
影响力指数 = 点赞×0.1 + 收藏×0.2 + 评论×0.5 + 转发×1.0
```

权重待确认后可在 `app.py` 的 `calc_impact` 函数调整。

## 链接解析说明

`/api/parse` 接收作品链接，请求页面并解析 `og:image` / `og:title` 等 meta 标签，自动获取封面图、标题、平台。封面图由平台主动放出于分享预览用途，相比互动数据更易获取；个别链接可能因反爬抓取失败，此时回退占位图。

## 待接入 / 占位说明

- 史官记录、方法论、张景南Agent分身介绍为示例设计，待替换真实内容与链接。
- 互动数据（点赞/收藏/评论/转发）目前手动填报；后续可接第三方数据API实现自动抓取。
- 切片中台的注册/分佣后端待搭建。

## 部署

线上地址：https://peter-ai.cn/guwang/

- 后端：Python 标准库 `app.py`，systemd 服务 `guwang.service`，监听 `127.0.0.1:8765`，开机自启。
- 数据：`/var/lib/guwang/data.json`（环境变量 `DATA_FILE` 指定，与代码目录分离，git 更新不丢记录）。
- 反代：nginx 在 443 站点以 `location ^~ /guwang/` 代理到 `127.0.0.1:8765/`；80 端口 301 到 HTTPS。
- 服务器部署：以 root 跑 `bash deploy.sh`（拉代码、建数据目录、起服务、自检）。

本地静态预览：

```bash
python3 -m http.server 8089
```
