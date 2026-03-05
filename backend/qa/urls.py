
from django.urls import path
from . import views

urlpatterns = [
    path('hello/', views.hello_world, name='hello'),
    path('upload/', views.upload_document, name='upload'),  # 文档上传
    path('chat/', views.chat_with_model, name='chat'),  # 聊天接口
]
