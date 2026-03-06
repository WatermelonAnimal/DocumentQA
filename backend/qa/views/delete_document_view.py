from django.http import JsonResponse
import json
from django.views.decorators.csrf import csrf_exempt
from ..services.delete_doc_service import delete_service
@csrf_exempt
def delete_document(request):
    if request.method != "POST":
        return JsonResponse({"code": 400, "msg": "仅支持POST请求"}, status=400)
    try:
        # 获取前端传递的文件名
        data = json.loads(request.body.decode('utf-8'))
        file_name = data.get('file_name', '').strip()

        delete_res = delete_service(file_name)
        if delete_res['is_success']:
            return JsonResponse({
                "code": delete_res['code'],
                "msg": delete_res['msg'],
            })
        else:
            return JsonResponse({
                "code": delete_res['code'],
                "msg": delete_res['msg'],
            },status=delete_res['code'])

    except PermissionError:
        return JsonResponse({"code": 500, "msg": "无权限删除文件"}, status=500)
    except Exception as e:
        return JsonResponse({"code": 500, "msg": f"删除失败：{str(e)}"}, status=500)