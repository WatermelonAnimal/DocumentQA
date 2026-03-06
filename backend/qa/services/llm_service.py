from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import PromptTemplate
from langchain_ollama import OllamaLLM
from .load_doc_service import load_document
from .load_retrieve_service import load_and_retrieve_relevant_content
from django.conf import settings
import os
llm = OllamaLLM(model="qwen2.5:0.5b-instruct-q4_k_m")

def generate_answer_based_on_docs(question):
    # 核心业务逻辑（加载文档+调用大模型）
    # 获取media目录（使用Django配置的绝对路径，避免拼接错误）
    media_dir = settings.MEDIA_ROOT

    # 检查media目录是否存在
    if not os.path.exists(media_dir):
        return {
            "is_success": False,
            "code": 500,
            "msg":f"media目录不存在：{media_dir}"
        }

    #查找文件
    file_paths = []
    all_files = os.listdir(media_dir)

    for f_name in all_files:
        file_paths.append(os.path.join(media_dir, f_name))

    # 检查文件是否找到
    if not file_paths or not all(os.path.exists(f_path) for f_path in file_paths):
        return {
            "is_success": False,
            "code": 404,
            "msg": f"现在还没有参考文件，请先添加参考文件"
        }
    print("找到的文件路径：", file_paths)

    #加载文档内容
    total_doc_content = load_and_retrieve_relevant_content(file_paths,question)

    #构造提示词
    prompt_template = """
    请严格基于以下文档内容回答问题，不要使用文档外的任何信息。
    如果文档中没有相关内容，请明确说明“文档中未找到相关答案”。

    文档内容：
    {document}

    用户问题：
    {question}

    回答：
    """
    prompt = PromptTemplate(
        input_variables=["document", "question"],
        template=prompt_template
    )

    # 4.5 调用大模型生成回答
    chain = prompt | llm | StrOutputParser()
    answer = chain.invoke({
        "document": total_doc_content,
        "question": question
    })

    return {
        "is_success": True,
        "code": 200,
        "msg":"请求成功",
        "answer": answer
    }
