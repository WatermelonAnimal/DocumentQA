import os
from django.conf import settings
import uuid
def upload_service(files):
    exts = []
    for file in files:
        exts.append(os.path.splitext(file.name)[1].lower())
    allowed_exts = ['.pdf', '.txt', '.docx']
    if not files:  # 空文件列表直接报错
        return {
            "is_success": False,
            "code": 400,
            "msg": "请至少上传一个文件"
        }

    if not all(ext in allowed_exts for ext in exts):  # 不符合要求直接报错
        return {
            "is_success": False,
            "code": 400,
            "msg": "文件格式不符合要求"
        }

    # 生成唯一文件名，避免重复
    media_dir = settings.MEDIA_ROOT
    # 创建media目录（如果不存在）
    os.makedirs(media_dir, exist_ok=True)
    # 循环拼接文件名并把文件保存到规定地址/media
    for file in files:
        f_name = os.path.splitext(file.name)[0].replace('&', '_')
        ext = os.path.splitext(file.name)[1].lower()
        file_id = str(uuid.uuid4()).replace('-', '')[:16]
        file_name = f"{f_name}&{file_id}{ext}"
        # 拼接文件保存路径（media目录在backend下）
        file_path = os.path.join(media_dir, file_name)
        # 保存文件
        with open(file_path, 'wb') as f:
            for chunk in file.chunks():
                f.write(chunk)

    return {
        "is_success": True,
        "code": 200,
        "msg": "上传成功",
        "success_count": len(files),
        "file_list": [{"original_name": file.name} for file in files]
    }