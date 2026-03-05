import json
import traceback

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import os
import uuid
from langchain_ollama import OllamaLLM
from langchain_core.prompts import PromptTemplate
from django.conf import settings

# Create your views here.
from langchain_community.document_loaders import (
    PyPDFLoader,  # PDF 加载器
    Docx2txtLoader,  # Word 加载器
    TextLoader  # 文本文件加载器
)
from langchain_text_splitters import RecursiveCharacterTextSplitter

llm = OllamaLLM(model="qwen2.5:0.5b-instruct-q4_k_m")


def hello_world(request):
    # 核心：接收到请求后，在后端控制台打印 hello_world
    print("hello_world")  # 简单打印（终端能直接看到）

    # 返回数据给前端（告诉前端请求成功）
    return JsonResponse({
        "message": "后端已收到请求，控制台已打印 hello_world",
        "status": "success"
    })



# ========== 文档加载函数（逻辑不变，导入改了即可） ==========
def load_document(file_path):
    """加载并分割文档（独立函数，避免嵌套缩进问题）"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    # 根据文件类型选择加载器
    if ext == '.pdf':
        loader = PyPDFLoader(file_path)
    elif ext == '.docx':
        loader = Docx2txtLoader(file_path)
    elif ext == '.txt':
        loader = TextLoader(file_path, encoding='utf-8')
    else:
        raise ValueError(f"不支持的文件类型：{ext}")

    # 加载并分割文档
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    splits = text_splitter.split_documents(documents)
    doc_content = "\n".join([chunk.page_content for chunk in splits])
    return doc_content


# ========== 1. 文档上传接口（完整代码） ==========
@csrf_exempt  # 本地开发关闭CSRF校验
def upload_document(request):
    if request.method != 'POST':
        return JsonResponse({"code": 400, "msg": "仅支持POST请求"}, status=400)

    # 检查是否有文件
    if 'document' not in request.FILES:
        return JsonResponse({"code": 400, "msg": "请上传文档"}, status=400)

    file = request.FILES['document']
    # 检查文件类型
    ext = os.path.splitext(file.name)[1].lower()
    allowed_exts = ['.pdf', '.txt', '.docx']
    if ext not in allowed_exts:
        return JsonResponse({"code": 400, "msg": f"仅支持{allowed_exts}格式"}, status=400)

    # 生成唯一文件名，避免重复
    file_id = str(uuid.uuid4())
    file_name = f"{file_id}{ext}"
    # 拼接文件保存路径（media目录在backend下）
    media_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'media')
    file_path = os.path.join(media_dir, file_name)

    # 创建media目录（如果不存在）
    os.makedirs(media_dir, exist_ok=True)

    # 保存文件
    with open(file_path, 'wb') as f:
        for chunk in file.chunks():
            f.write(chunk)

    return JsonResponse({
        "code": 200,
        "msg": "上传成功",
        "data": {"file_id": file_id, "file_name": file.name}
    })


# ========== 2. 聊天接口（调用大模型，完整代码） ==========
@csrf_exempt
def chat_with_model(request):
    # 1. 校验请求方法
    if request.method != 'POST':
        return JsonResponse({"code": 400, "msg": "仅支持POST请求"}, status=400)

    # 2. 解析参数
    data = {}
    try:
        request_body = request.body.decode('utf-8')
        print("原始请求体：", request_body)
        if request_body:
            data = json.loads(request_body)
    except json.JSONDecodeError as e:
        print("JSON解析失败：", str(e))
        data = request.POST.dict()
    except Exception as e:
        print("参数解析异常：", str(e))
        return JsonResponse({"code": 400, "msg": f"参数解析失败：{str(e)}"}, status=400)

    # 3. 提取并校验参数
    question = data.get('question', '').strip()
    file_id = data.get('file_id', '').strip()
    print("解析后的data：", data)
    print("最终拿到的question：", question)
    print("最终拿到的file_id：", file_id)

    if not question and not file_id:
        return JsonResponse({"code": 400, "msg": "问题和文件ID都不能为空"}, status=400)
    elif not question:
        return JsonResponse({"code": 400, "msg": "问题不能为空"}, status=400)
    elif not file_id:
        return JsonResponse({"code": 400, "msg": "文件ID不能为空"}, status=400)

    # 4. 核心业务逻辑（加载文档+调用大模型）
    try:
        # 4.1 获取media目录（使用Django配置的绝对路径，避免拼接错误）
        media_dir = settings.MEDIA_ROOT
        print("MEDIA_ROOT路径：", media_dir)

        # 检查media目录是否存在
        if not os.path.exists(media_dir):
            return JsonResponse({"code": 500, "msg": f"media目录不存在：{media_dir}"}, status=500)

        # 4.2 查找file_id对应的文件
        file_path = None
        all_files = os.listdir(media_dir)
        print("media目录下的文件：", all_files)

        for fname in all_files:
            if fname.startswith(file_id):
                file_path = os.path.join(media_dir, fname)
                break

        # 检查文件是否找到
        if not file_path or not os.path.exists(file_path):
            return JsonResponse({
                "code": 404,
                "msg": f"文件不存在！file_id={file_id}，media目录文件：{all_files}"
            }, status=404)
        print("找到的文件路径：", file_path)

        # 4.3 加载文档内容
        doc_content = load_document(file_path)
        print("文档内容长度：", len(doc_content))  # 打印内容长度，确认加载成功

        # 4.4 构造提示词
        prompt_template = """
        请严格基于以下文档内容回答问题，不要使用文档外的任何信息。
        如果文档中没有相关内容，请明确说明“文档中未找到相关答案”。

        文档内容：
        {document}

        用户问题：
        {question}

        回答：
        """
        prompt = PromptTemplate(
            input_variables=["document", "question"],
            template=prompt_template
        )

        # 4.5 调用大模型生成回答
        chain = prompt | llm
        answer = chain.invoke({
            "document": doc_content,
            "question": question
        })
        answer = answer.strip()

        # 4.6 返回成功结果
        return JsonResponse({
            "code": 200,
            "msg": "成功",
            "data": {"answer": answer}
        })

    # 5. 捕获所有异常，确保有返回值
    except Exception as e:
        print("完整异常信息：", str(e))
        print("异常堆栈：", traceback.format_exc())
        return JsonResponse({
            "code": 500,
            "msg": f"回答失败：{str(e)}",
            "data": None
        }, status=500)