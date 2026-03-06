from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from ..services.upload_doc_service import upload_service

@csrf_exempt  # 本地开发关闭CSRF校验
def upload_document(request):
    if request.method != 'POST':
        return JsonResponse({"code": 400, "msg": "仅支持POST请求"}, status=400)

    # 检查是否有文件
    if 'documents' not in request.FILES:
        return JsonResponse({"code": 400, "msg": "请上传文档"}, status=400)
    #调用上传文件服务
    service_res = upload_service(request.FILES.getlist('documents'))

    if service_res["is_success"]:
        return JsonResponse({
            "code": service_res["code"],
            "msg": service_res["msg"],
            "success_count": service_res["success_count"],
            "file_list": service_res["file_list"]
        })

    return JsonResponse({"code":service_res["code"],"msg":service_res["msg"]},status=service_res["code"])
