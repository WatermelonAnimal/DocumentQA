import os
from django.conf import settings

def delete_service(file_name):
    if not file_name:
        return {
            "is_success": False,
            "code": 400,
            "msg":"文件名不能为空"
        }

    media_dir = settings.MEDIA_ROOT
    # 注意：前端展示的是「原文件名+扩展名」，需匹配media里的真实文件名
    # 遍历media目录，找到匹配的真实文件
    target_file_path = None
    for real_file in os.listdir(media_dir):
        # 解析真实文件名的展示名（和前端一致）
        if '&' in real_file:
            show_name = real_file.split("&")[0] + os.path.splitext(real_file)[1]
        else:
            show_name = real_file
        if show_name == file_name:
            target_file_path = os.path.join(media_dir, real_file)
            break

    if not target_file_path or not os.path.exists(target_file_path):
        return {
            "is_success": False,
            "code": 400,
            "msg":"文件不存在"
        }

    # 删除文件
    os.remove(target_file_path)
    return {
        "is_success": True,
        "code": 200,
        "msg":"删除成功"
    }