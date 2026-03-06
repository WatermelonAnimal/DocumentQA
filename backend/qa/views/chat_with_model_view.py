import os
import traceback
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.conf import settings
from ..services.load_doc_service import load_document
from ..services.llm_service import generate_answer_based_on_docs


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
        #调用大模型来回答问题
        answer = generate_answer_based_on_docs(question)
        if answer['is_success']:
            # 4.6 返回成功结果
            return JsonResponse({
                "code": answer['code'],
                "msg": answer['msg'],
                "data": {"answer": answer['answer'].strip()},
            })
        return JsonResponse({
            "code": answer['code'],
            "msg": answer['msg'],
        })
    # 5. 捕获所有异常，确保有返回值
    except Exception as e:
        return JsonResponse({
            "code": 500,
            "msg": f"回答失败：{str(e)}",
            "data": None
        }, status=500)