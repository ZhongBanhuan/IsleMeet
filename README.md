# 💘 心动匹配 · 恋爱交友游戏

一个竖屏（手机端优先）的恋爱交友剧情游戏。男/女用户注册时选择性别，以不同视角体验同一套剧情：剧情类似 galgame，点击继续推进、在关键节点做选择，分支会影响剧情走向并合流到不同结局。游戏结束后按"选择重合度"匹配异性用户。

## 技术栈
- 后端：FastAPI + SQLAlchemy + SQLite
- 前端：React 18 + Vite 5 + react-router-dom 6 + axios
- 剧情：树状（DAG）JSON 结构，详见 [`backend/GAME_DESIGN.md`](backend/GAME_DESIGN.md)

## 目录结构
```
123/
├── backend/
│   ├── main.py              # FastAPI 入口
│   ├── database.py          # SQLite 连接
│   ├── models.py            # 数据模型（User / Answer）
│   ├── schemas.py           # Pydantic 模型
│   ├── crud.py              # 数据库操作 + 匹配计算
│   ├── game_loader.py       # 游戏 JSON 加载与性别解析
│   ├── routers/             # auth / users / games / matches
│   ├── games/               # 游戏 JSON 文件
│   │   ├── first_date.json  # 初次约会（分支+合流+多结局）
│   │   ├── values.json      # 三观碰撞
│   │   └── lifestyle.json   # 周末默契
│   ├── GAME_DESIGN.md       # ★ 树状 JSON 设计文档
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── App.jsx          # 路由 + 底部 tab
│   │   ├── App.css          # 竖屏全局样式
│   │   ├── api.js           # axios 封装
│   │   └── pages/           # 8 个页面组件
│   └── package.json
└── README.md
```

## 快速启动

### 1. 启动后端（端口 8000）
```bash
cd backend
pip install -r requirements.txt
python main.py
# 或：python -m uvicorn main:app --reload --port 8000
```
首次运行会自动创建 `backend/app.db`。

### 2. 启动前端（端口 5173）
```bash
cd frontend
npm install
npm run dev
```
打开浏览器访问 `http://localhost:5173`。Vite 已配置代理，前端 `/api` 请求自动转发到 `http://localhost:8000`。

## 玩法说明
1. 登录页输入 id。新 id 进入注册，需选择性别（男/女）和昵称（必填），其他信息选填或跳过。
2. 主页三个底部 tab：**游戏广场**、**匹配**、**个人中心**。
3. 游戏广场点击「查看详情」预览剧情，点击「进入游戏」开始答题。
4. 游戏页面类似 galgame：
   - dialog 节点点击「继续」推进剧情；
   - choice 节点选择选项，剧情按 `next` 分支/合流；
   - 到达 ending 节点结束，点击「查看匹配结果」提交。
5. 结果页展示本次匹配到的异性及重合度百分比。
6. 匹配 tab 聚合所有游戏中的匹配记录（点击块后续详情暂未实现）。

## 男女视角机制
- 同一套剧情，题干/对话用 `{"male":..,"female":..}` 区分视角。
- **选项 id 男女一致**，保证选择可比性：选同一个 option id 即视为选择相同。
- 后端按用户性别解析后返回前端，前端无需自行判断。

## 如何编写新游戏
在 `backend/games/` 下新建 `.json` 文件，按 [`GAME_DESIGN.md`](backend/GAME_DESIGN.md) 描述的树状结构编写。核心：
- `start_node` 指向第一个节点；
- `nodes` 是字典，key 为节点 id；
- 节点 type：`dialog`（点击继续）/ `choice`（选择分支）/ `ending`（结局）；
- 分支 = 选项指向不同 next；合流 = 多个 next 指向同一节点 id；
- 想参与匹配的选项标 `match_point: true`。

## API 一览
| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/auth/login` | 按 id 登录 |
| POST | `/api/users` | 创建用户 |
| GET/PUT | `/api/users/{id}` | 查询/更新用户 |
| GET | `/api/games` | 游戏列表 |
| GET | `/api/games/{id}?gender=` | 单游戏详情（按性别解析） |
| POST | `/api/games/{id}/answers` | 提交答案并匹配 |
| GET | `/api/matches/{user_id}` | 跨游戏匹配聚合 |
