```markdown
# DocumentQA 📄🤖

一个基于 **Django + Vue + langchain** 的文档智能问答系统，支持多文档上传、本地知识库管理，并可灵活对接任意大模型（本地 Ollama / 远程 API）进行智能问答。

---

## ✨ 功能特性

- 📁 **多文档管理**：批量上传 PDF/TXT/DOCX 文档，自动解析与存储
- 🧠 **灵活大模型接入**：支持本地 Ollama 模型或远程 API（如通义千问、OpenAI 等）
- 💬 **智能问答**：基于上传文档进行检索增强生成（RAG），精准回答文档相关问题
- 🎨 **友好界面**：Vue 3 前端，支持文件上传、列表管理、删除、返回等操作

---

## 📋 环境要求

- Python 3.9+
- Node.js 16+
- （可选）Ollama（用于本地大模型部署）

---

## 🚀 快速开始

### 1. 克隆项目

```bash
git clone https://gitee.com/WatermelonAnimal/document-qa.git
cd document-qa
```

### 2. 后端配置（Django）

1.  创建并激活虚拟环境（根目录下）：
    ```bash
    # 在 DocumentQA 根目录执行
    python -m venv .venv
    
    # Windows 激活虚拟环境
    .venv\Scripts\activate
    # macOS/Linux 激活虚拟环境
    source .venv/bin/activate
    ```

2.  进入后端目录并安装依赖：
    ```bash
    cd backend
    pip install -r ../requirements.txt
    ```

3.  初始化数据库：
    ```bash
    python manage.py migrate
    ```

4.  启动后端服务：
    ```bash
    python manage.py runserver
    ```
    > 默认地址：`http://127.0.0.1:8000`

### 3. 前端配置（Vue）

1.  回到根目录，进入前端目录：
    ```bash
    cd ../front_qa
    ```

2.  安装依赖：
    ```bash
    npm install
    ```

3.  启动前端开发服务：
    ```bash
    npm run dev
    ```
    > 默认地址：`http://localhost:5173`

---

## ⚙️ 核心配置说明

### 1. Django 配置文件（`backend/documentQA/settings.py`）

- **媒体文件路径**：
  ```python
  # 上传的文档将存储在此目录
  MEDIA_ROOT = os.path.join(BASE_DIR, 'media')
  MEDIA_URL = '/media/'
  ```

- **跨域配置**（已集成 `django-cors-headers`）：
  ```python
  CORS_ALLOWED_ORIGINS = [
      "http://localhost:5173",  # 前端地址
  ]
  CORS_ALLOW_CREDENTIALS = True
  ```

### 2. 大模型配置（关键！）

项目支持两种大模型接入方式，你可以根据自己的环境选择：

#### 方式 A：使用本地 Ollama 模型（推荐）

1.  安装 Ollama：
    - 官网下载：https://ollama.com/
    - 拉取模型（以 `qwen:7b` 为例）：
      ```bash
      ollama pull qwen:7b
      ```

2.  在后端视图中修改模型名称：
    打开 `backend/qa/views/chat.py`，找到模型调用处：
    ```python
    # 示例：使用本地 Ollama 模型
    from langchain_community.llms import Ollama

    llm = Ollama(model="qwen:7b")  # 改为你本地的模型名
    ```

#### 方式 B：使用远程 API（如通义千问、OpenAI）

1.  安装对应 SDK（虚拟环境激活状态下）：
    ```bash
    # 通义千问示例
    pip install dashscope
    ```

2.  在 `chat.py` 中替换为 API 调用：
    ```python
    # 通义千问示例
    from langchain_community.llms import Tongyi

    llm = Tongyi(
        model_name="qwen-turbo",
        dashscope_api_key="你的API_KEY",  # 从环境变量读取更安全
        temperature=0.7
    )
    ```

> 💡 最佳实践：将 API Key 等敏感信息存入环境变量或 `.env` 文件，不要硬编码到代码中。

---

## 📝 项目结构

```
DocumentQA/  # 项目根目录
├── .venv/                # 虚拟环境（根目录下）
├── backend/              # Django 后端
│   ├── documentQA/       # 项目配置
│   ├── qa/               # 核心应用（上传、聊天、文件管理）
│   │   ├── views/        # 拆分的视图函数
│   │   └── urls.py       # 路由配置
│   └── manage.py
├── front_qa/             # Vue 3 前端
│   ├── src/
│   │   ├── components/   # 组件（如 DocumentLibrary.vue）
│   │   └── views/        # 页面
│   └── package.json
└── requirements.txt      # Python 依赖
```

---

## 🤝 贡献与扩展

- 如需支持更多文档格式，可在 `backend/qa/views/upload.py` 中扩展解析逻辑。
- 如需优化 RAG 效果，可调整向量数据库（如替换为 FAISS / Chroma）或检索策略。
- 如需部署到生产环境，可使用 Gunicorn + Nginx 部署 Django，前端打包后静态部署。

---

## 📄 License

MIT License
