import os

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import uuid
from django.conf import settings


@csrf_exempt  # 本地开发关闭CSRF校验
def upload_document(request):
    if request.method != 'POST':
        return JsonResponse({"code": 400, "msg": "仅支持POST请求"}, status=400)

    # 检查是否有文件
    if 'documents' not in request.FILES:
        return JsonResponse({"code": 400, "msg": "请上传文档"}, status=400)

    files = request.FILES.getlist('documents')
    # 检查文件类型
    exts = []
    for file in files:
        exts.append(os.path.splitext(file.name)[1].lower())
    allowed_exts = ['.pdf', '.txt', '.docx']
    if not files:  #空文件列表直接报错
        return JsonResponse({"code": 400, "msg": "请至少上传一个文档"}, status=400)

    if not all(ext in allowed_exts for ext in exts): #不符合要求直接报错
        return JsonResponse({"code": 400, "msg": f"仅支持{allowed_exts}格式"}, status=400)

    # 生成唯一文件名，避免重复
    media_dir = settings.MEDIA_ROOT
    # 创建media目录（如果不存在）
    os.makedirs(media_dir, exist_ok=True)
    #循环拼接文件名并把文件保存到规定地址/media
    for file in files:
        f_name = os.path.splitext(file.name)[0].replace('&','_')
        ext = os.path.splitext(file.name)[1].lower()
        file_id = str(uuid.uuid4()).replace('-', '')[:16]
        file_name = f"{f_name}&{file_id}{ext}"
        # 拼接文件保存路径（media目录在backend下）
        file_path = os.path.join(media_dir, file_name)
        # 保存文件
        with open(file_path, 'wb') as f:
            for chunk in file.chunks():
                f.write(chunk)

    return JsonResponse({
        "code": 200,
        "msg": "上传成功",
        "success_count": len(files),
        "file_list": [{"original_name": file.name} for file in files]
    })

