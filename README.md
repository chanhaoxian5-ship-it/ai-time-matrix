# AI Time Matrix ⏳

**四象限时间管理 + LLM Agent 协作** — 一个轻量级的时间/事件管理程序，支持四象限时间轴和日历双视图，可与 Agent 对话交互。

## 功能

| 功能 | 说明 |
|---|---|
| 📊 **四象限时间轴** | 横轴=时间紧迫性（左急右不急），纵轴=重要性（上高下低），实时"现在"竖线 |
| 🗓️ **日历视图** | 月历网格，事件按重要性颜色渐变 |
| 🔄 **滚轮缩放** | 时间轴支持缩放（月→周→天→小时） |
| 🗣️ **Agent 协作** | 通过 Reasonix Skill 与 Agent 对话管理事件 |
| 📋 **批量导入** | 结构化文本 / Markdown 表格 / JSON |
| 📱 **手机访问** | 部署到云服务器后，手机浏览器即可访问 |

## 快速开始

### 本地运行

```bash
pip install -r requirements.txt
python app.py
```

浏览器打开 `http://localhost:8080`

### Docker 部署（推荐用于云服务器）

```bash
docker build -t ai-time-matrix .
docker run -d -p 8080:8080 -v ./data:/app/data ai-time-matrix
```

### 同 WiFi 手机访问（本地）

1. 运行 `firewall.bat`（以管理员身份）开放 8080 端口
2. 启动服务后，查看本机局域网 IP：
   ```
   ipconfig
   ```
3. 手机浏览器访问 `http://<你的IP>:8080`

> ⚠️ 如果手机打不开：① 确认手机和电脑在同一个 WiFi 网络；② 以管理员身份运行 `firewall.bat`；③ 检查电脑系统防火墙是否拦截 Python；④ 在手机上用 Chrome/Safari，不要用微信内置浏览器

### 云服务器部署

```bash
docker build -t ai-time-matrix .
docker run -d -p 8080:8080 -v ./data:/app/data ai-time-matrix
```

然后在云服务器安全组开放 8080 端口，手机访问 `http://<服务器公网IP>:8080`

## 架构

```
ai-time-matrix/
├── app.py              # Flask 后端 (RESTful API)
├── event_store.py      # JSON 文件 CRUD
├── requirements.txt    # Python 依赖
├── Dockerfile          # Docker 部署
├── start.bat / .sh     # 启动脚本
├── firewall.bat         # 开放防火墙端口（手机访问用）
├── data/
│   └── events.json     # 事件存储
└── static/
    ├── matrix.html     # 🏠 首页 — 全屏四象限时间轴（Chart.js）
    ├── calendar.html   # 日历视图
    ├── index.html      # 批量导入页面（/batch）
    └── style.css       # 全局样式
```

## 页面路由

| 路径 | 说明 |
|---|---|
| `/` | 全屏四象限时间轴 |
| `/calendar` | 日历视图 |
| `/batch` | 批量导入事件（结构化文本/Markdown/JSON） |

## API 接口

| 方法 | 路径 | 说明 |
|---|---|---|
| GET | `/api/events` | 获取全部事件 |
| GET | `/api/events?quadrant=Q2&status=todo` | 筛选查询 |
| POST | `/api/events` | 创建事件 |
| PUT | `/api/events/<id>` | 修改事件 |
| DELETE | `/api/events/<id>` | 删除事件 |
| POST | `/api/events/batch` | 批量导入 |
| GET | `/api/now` | 服务器当前时间 |

## 与 Agent 协作

本项目内置 [Reasonix Skill](https://reasonix.dev)，你可以在聊天中直接管理事件：

```
用户：我下周要交论文，今天下午有个会
Agent：已为您添加两个事件：
  - 写论文 (Q2 重要不紧急，截止6月15日)
  - 今天开会 (Q1 紧急重要，截止今天18:00)
```

启动 Skill：

```
/event-manager 帮我看看这周有什么重要的事
```

## 技术栈

- **后端**: Python + Flask
- **前端**: 原生 HTML/CSS/JS + Chart.js
- **可视化**: Chart.js (scatter) + chartjs-plugin-annotation + chartjs-plugin-zoom
- **存储**: JSON 文件
- **Agent**: Reasonix Skill 接口
