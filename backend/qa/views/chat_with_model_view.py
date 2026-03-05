import os
import traceback

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.conf import settings
from langchain_core.prompts import PromptTemplate
from langchain_ollama import OllamaLLM
from qa.views.load_document_view import load_document

llm = OllamaLLM(model="qwen2.5:0.5b-instruct-q4_k_m")

@csrf_exempt
def chat_with_model(request):
    # 1. 校验请求方法
    if request.method != 'POST':
        return JsonResponse({"code": 400, "msg": "仅支持POST请求"}, status=400)

    # 2. 解析参数
    data = {}
    try:
        request_body = request.body.decode('utf-8')
        if request_body:
            data = json.loads(request_body)
    except json.JSONDecodeError as e:
        data = request.POST.dict()
    except Exception as e:
        return JsonResponse({"code": 400, "msg": f"参数解析失败：{str(e)}"}, status=400)

    # 3. 提取并校验参数
    question = data.get('question', '').strip()

    if not question:
        return JsonResponse({"code": 400, "msg": "问题不能为空"}, status=400)

    # 4. 核心业务逻辑（加载文档+调用大模型）
    try:
        # 4.1 获取media目录（使用Django配置的绝对路径，避免拼接错误）
        media_dir = settings.MEDIA_ROOT

        # 检查media目录是否存在
        if not os.path.exists(media_dir):
            return JsonResponse({"code": 500, "msg": f"media目录不存在：{media_dir}"}, status=500)

        # 4.2 查找file_id对应的文件
        file_paths = []
        all_files = os.listdir(media_dir)

        for f_name in all_files:
            file_paths.append(os.path.join(media_dir, f_name))

        # 检查文件是否找到
        if not file_paths or not all(os.path.exists(f_path) for f_path in file_paths):
            return JsonResponse({
                "code": 404,
                "msg": f"现在还没有参考文件，请先添加参考文件"
            }, status=404)
        print("找到的文件路径：", file_paths)

        # 4.3 加载文档内容

        total_doc_content = ''
        for file_path in file_paths:
            try:
                doc_content = load_document(file_path)
                total_doc_content += doc_content
                print(f"加载文件完成，内容长度：{len(doc_content)}")
            except Exception as e:
                print(f"加载文件 {file_path} 失败：{str(e)}，跳过该文件")
                continue  # 单个文件加载失败，跳过，不影响其他文件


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
            "document": total_doc_content,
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