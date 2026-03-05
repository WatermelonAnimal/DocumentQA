from django.http import JsonResponse
import json,os
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt


@csrf_exempt
def delete_document(request):
    if request.method != "POST":
        return JsonResponse({"code": 400, "msg": "仅支持POST请求"}, status=400)
    try:
        # 获取前端传递的文件名
        data = json.loads(request.body.decode('utf-8'))
        file_name = data.get('file_name', '').strip()
        if not file_name:
            return JsonResponse({"code": 400, "msg": "文件名不能为空"}, status=400)

        # 拼接文件完整路径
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
            return JsonResponse({"code": 404, "msg": "文件不存在"}, status=404)

        # 删除文件
        os.remove(target_file_path)
        return JsonResponse({"code": 200, "msg": "删除成功"})

    except PermissionError:
        return JsonResponse({"code": 500, "msg": "无权限删除文件"}, status=500)
    except Exception as e:
        return JsonResponse({"code": 500, "msg": f"删除失败：{str(e)}"}, status=500)