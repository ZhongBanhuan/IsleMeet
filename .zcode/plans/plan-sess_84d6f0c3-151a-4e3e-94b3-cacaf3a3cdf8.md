# 恋爱交友游戏网站 - 实施计划

## 项目总览
做一个**竖屏（手机端）**恋爱交友游戏。男/女用户注册时选择性别，以不同视角答题（同一套题，但男女看到的题干表述不同）。答题为**单选题**，匹配逻辑基于选择重合度。游戏结束后展示匹配结果，匹配 tab 展示匹配成功的异性信息块。

技术栈：FastAPI + React(Vite) + SQLite，单仓库前后端分离。

---

## 一、目录结构
```
D:\桌面\123\
├── backend/
│   ├── main.py              # FastAPI 入口，注册路由、CORS
│   ├── database.py          # SQLite 连接 + 建表
│   ├── models.py            # SQLAlchemy 模型
│   ├── schemas.py           # Pydantic 请求/响应模型
│   ├── crud.py              # 数据库操作函数
│   ├── routers/
│   │   ├── auth.py          # 按 id 登录
│   │   ├── users.py         # 用户信息增改查
│   │   ├── games.py        # 游戏列表/详情/提交答案
│   │   └── matches.py       # 匹配计算
│   ├── games/               # 游戏关卡 JSON 文件夹
│   │   ├── first_date.json
│   │   ├── values.json
│   │   └── lifestyle.json
│   └── requirements.txt     # fastapi, uvicorn, sqlalchemy, pydantic
├── frontend/
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   └── src/
│       ├── main.jsx
│       ├── App.jsx           # 路由 + 底部 tab 框架
│       ├── api.js            # axios 实例
│       ├── App.css           # 全局竖屏样式
│       └── pages/
│           ├── Login.jsx          # 登录页（输入 id）
│           ├── Register.jsx       # 新用户填写基本信息（性别/昵称必填）
│           ├── GamePlaza.jsx      # 游戏广场 tab
│           ├── GameDetail.jsx     # 游戏详情弹窗/页
│           ├── GamePlay.jsx       # 答题过程（竖屏全屏）
│           ├── GameResult.jsx     # 单局结束匹配结果
│           ├── Matches.jsx        # 匹配 tab（异性信息块）
│           └── Profile.jsx        # 个人中心 tab
```

---

## 二、数据库设计（SQLite）

**表1 users（用户表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | TEXT PK | 用户 id（登录用） |
| gender | TEXT | 性别 male/female（**必填**） |
| nickname | TEXT | 昵称（**必填**） |
| height | INTEGER | 身高（选填） |
| weight | INTEGER | 体重（选填） |
| age | INTEGER | 年龄（选填） |
| education | TEXT | 学历（选填） |
| created_at | DATETIME | 注册时间 |

**表2 answers（用户回答表）**
| 字段 | 类型 | 说明 |
|------|------|------|
| id | INTEGER PK | 自增 |
| user_id | TEXT FK | 关联 users.id |
| game_id | TEXT | 游戏标识（对应 json 文件名） |
| level_id | TEXT | 关卡标识 |
| option_id | TEXT | 用户选择的选项 id |
| created_at | DATETIME | 答题时间 |

（匹配表 matches 不单独建表，匹配实时计算，避免数据冗余/不一致。）

---

## 三、游戏 JSON 文件结构
`backend/games/first_date.json` 示例：
```json
{
  "id": "first_date",
  "name": "初次约会",
  "description": "测试你们对初次约会的默契程度",
  "cover": "💕",
  "levels": [
    {
      "id": "q1",
      "male_prompt": "作为男生，第一次约会你会选什么地点？",
      "female_prompt": "作为女生，你希望第一次约会去哪里？",
      "options": [
        {"id": "A", "text": "浪漫餐厅"},
        {"id": "B", "text": "咖啡厅"},
        {"id": "C", "text": "电影院"},
        {"id": "D", "text": "公园散步"}
      ]
    }
  ]
}
```
- 预置 **3 个游戏**，每个 5-8 关。
- `male_prompt`/`female_prompt` 实现男女不同视角：男用户看到 male_prompt，女用户看到 female_prompt，但**选项相同**（保证可比性）。

---

## 四、后端 API（FastAPI）

| 方法 | 路径 | 功能 |
|------|------|------|
| POST | `/api/auth/login` | 传 {id}，返回 {exists, gender}；不存在则前端去注册 |
| POST | `/api/users` | 创建用户 {id, gender, nickname, height?, weight?, age?, education?} |
| GET | `/api/users/{id}` | 查询用户信息 |
| PUT | `/api/users/{id}` | 更新用户基本信息 |
| GET | `/api/games` | 游戏列表（读取 games 文件夹所有 json） |
| GET | `/api/games/{game_id}` | 单个游戏详情（含全部关卡，按用户性别返回对应 prompt） |
| POST | `/api/games/{game_id}/answers` | 提交本局答案 [{level_id, option_id}]，返回匹配结果 |
| GET | `/api/matches/{user_id}` | 该用户所有匹配记录（跨游戏聚合的异性信息块） |

**匹配算法**（在提交答案时计算）：
1. 取出所有**异性**用户对本游戏所有关卡的回答。
2. 对每个异性用户，计算重合度 = (两人选了相同 option 的关卡数 / 总关卡数) × 100%。
3. 按重合度降序返回前 N 个，并在 GameResult 页展示"你和 XX 的选择重合度达 70%"。

---

## 五、前端页面（竖屏 React）

**全局竖屏适配**：根容器 `max-width: 480px; margin: 0 auto; min-height: 100vh`，桌面端居中显示一条竖屏；移动端全宽。底部 tab 固定定位。

**路由**（react-router-dom）：
- `/login` → Login
- `/register` → Register（新用户）
- `/` → 主框架（含底部 tab），默认游戏广场
  - `/` GamePlaza（游戏广场）
  - `/matches` Matches（匹配）
  - `/profile` Profile（个人中心）
- `/game/:gameId` → GamePlay（答题）
- `/game/:gameId/result` → GameResult（单局匹配结果）

**各页面说明**：
1. **Login**：输入 id，点登录。调 `/auth/login`，存在则跳主界面，不存在则跳 Register。
2. **Register**：性别（必选，单选男/女）、昵称（必填）、身高/体重/年龄/学历（选填）、"跳过"按钮直接进主界面。提交后存 localStorage 并跳主界面。
3. **GamePlaza**：卡片列表展示所有游戏（封面 emoji + 名称 + 简介），每卡两按钮：**查看详情**（弹出关卡预览/介绍）、**进入游戏**（跳 GamePlay）。
4. **GamePlay**：竖屏全屏答题。顶部进度条（第 x/共 y 关），中间题干（按性别显示对应 prompt），下方选项卡片可点选。选完进入下一关，最后一关提交答案。
5. **GameResult**：展示匹配结果——"你和 [昵称] 的选择重合度达 70%"，列出前几名匹配异性。底部按钮"返回广场"。
6. **Matches**：展示该用户在所有玩过的游戏中匹配到的异性信息块（昵称、性别、匹配度、基本信息）。**块可点击但点击后的详情页不做**（占位）。
7. **Profile**：展示当前用户 id 对应的全部信息（性别、昵称、身高体重年龄学历），可编辑基本信息。

**视觉风格**：恋爱主题，柔和粉/紫渐变背景，圆角卡片，emoji 点缀，移动端竖屏优先。

---

## 六、实施步骤
1. 创建 `backend/`：requirements.txt、database.py、models.py、schemas.py、crud.py、main.py 及 4 个路由文件。
2. 创建 `backend/games/` 下 3 个游戏 json 文件。
3. 创建 `frontend/`：package.json、vite.config.js、index.html、src 全部代码。
4. 后端启动 `uvicorn main:app --reload`，前端 `npm install && npm run dev`。
5. 提供启动说明（README 或直接告知命令）。

---

## 七、备注
- 参考图 1.png 无法读取，UI 按上述恋爱主题竖屏风格设计。
- 匹配页面：按你的要求，游戏结束后展示匹配比例；匹配 tab 展示异性信息块，点击块后续不做。
- 登录无密码，仅凭 id；新用户必须选性别+昵称，其余可跳过。