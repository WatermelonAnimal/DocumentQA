
from django.urls import path
from .views import  hello_word_view,chat_with_model_view,upload_document_view,get_document_view,delete_document_view
urlpatterns = [
    path('hello/',hello_word_view.hello_world , name='hello'),
    path('upload/', upload_document_view.upload_document, name='upload'),  # 文档上传
    path('chat/', chat_with_model_view.chat_with_model, name='chat'),  # 聊天接口
    path('gdocuments/', get_document_view.get_documents, name='g_documents'),
    path('delete_document/', delete_document_view.delete_document, name='delete_document'),
]
