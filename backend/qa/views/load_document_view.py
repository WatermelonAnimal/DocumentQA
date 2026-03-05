import os
from langchain_community.document_loaders import (
    PyPDFLoader,  # PDF 加载器
    Docx2txtLoader,  # Word 加载器
    TextLoader  # 文本文件加载器
)
from langchain_text_splitters import RecursiveCharacterTextSplitter


def load_document(file_path):
    """加载并分割文档（独立函数，避免嵌套缩进问题）"""
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"文件不存在：{file_path}")

    ext = os.path.splitext(file_path)[1].lower()
    # 根据文件类型选择加载器
    if ext == '.pdf':
        loader = PyPDFLoader(file_path)
    elif ext == '.docx':
        loader = Docx2txtLoader(file_path)
    elif ext == '.txt':
        loader = TextLoader(file_path, encoding='utf-8')
    else:
        raise ValueError(f"不支持的文件类型：{ext}")

    # 加载并分割文档
    documents = loader.load()
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )
    splits = text_splitter.split_documents(documents)
    doc_content = "\n".join([chunk.page_content for chunk in splits])
    return doc_content
