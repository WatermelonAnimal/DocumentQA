import os
from django.conf import settings


def get_service():
    # 获取media路径下的所有文件名
    media_dir = settings.MEDIA_ROOT

    if not os.path.exists(media_dir):
        return {
            "is_success": False,
            "code": 500,
            "msg":f"media目录不存在：{media_dir}"
        }

    files_name = []
    all_files = os.listdir(media_dir)
    try:
        files_name = []
        all_files = os.listdir(media_dir)
        for file in all_files:
            # 跳过隐藏文件/目录（上传不会产生，但系统可能生成）
            if file.startswith('.') or os.path.isdir(os.path.join(media_dir, file)):
                continue
            # 无&的情况（上传环节不会有，但防止手动改文件名）
            if '&' in file:
                f_name = file.split("&")[0]
            else:
                f_name = os.path.splitext(file)[0]

            f_ext = os.path.splitext(file)[1].lower()
            files_name.append(f"{f_name}{f_ext}")
    except Exception as e:
        return {
            "is_success": False,
            "code": 500,
            "msg":f"获取文件列表失败：{str(e)}"
        }

    return {
        "is_success": True,
        "code": 200,
        "msg": "获取文件列表成功",
        "files_name_list": files_name,
        "name_list_count": len(files_name),
    }