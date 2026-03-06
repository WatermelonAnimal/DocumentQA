
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from ..services.get_doc_service import get_service
@csrf_exempt
def get_documents(request):
    #判断request类型
    if request.method != "GET":
        return JsonResponse({"code": 400, "msg": "仅支持GET请求"}, status=400)

    get_res = get_service()

    if get_res['is_success']:
        #统一返回格式（和上传接口保持一致，前端适配更方便）
        return JsonResponse({
            "code": get_res['code'],
            "msg": get_res['msg'],
            "files_name_list": get_res['files_name_list'],
            "name_list_count": get_res['name_list_count'],
        })
    return JsonResponse({
        "code": get_res['code'],
        "msg": get_res['msg'],
    },status=get_res['code'])