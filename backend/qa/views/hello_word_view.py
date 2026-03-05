from django.http import JsonResponse


def hello_world(request):
    # 核心：接收到请求后，在后端控制台打印 hello_world
    print("hello_world")  # 简单打印（终端能直接看到）

    # 返回数据给前端（告诉前端请求成功）
    return JsonResponse({
        "message": "后端已收到请求，控制台已打印 hello_world",
        "status": "success"
    })
