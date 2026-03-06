from langchain_chroma import Chroma
from langchain_ollama import OllamaEmbeddings
import os
import shutil
import time
from langchain_text_splitters import RecursiveCharacterTextSplitter
from .load_doc_service import load_document

# ===================== 配置核心参数 =====================
CHUNK_SIZE = 500  # 每个文本片段的长度（字符数）
CHUNK_OVERLAP = 50  # 片段重叠长度（保证上下文连贯）
RETRIEVE_TOP_K = 4  # 只取和问题最相关的4个片段
#按文件MD5生成唯一向量库目录（避免多文件冲突）
VECTOR_DB_CACHE_DIR = "./chroma_cache"
MAX_CONTENT_LENGTH = 2000  # 最终内容长度限制

# 全局缓存：向量库实例（避免重复创建）
vector_db_cache = {}


# ===================== 工具函数：安全删除文件夹 =====================
def safe_remove_dir(dir_path):
    """安全删除文件夹（处理Windows文件占用问题）"""
    if not os.path.exists(dir_path):
        return
    # 先尝试正常删除
    try:
        shutil.rmtree(dir_path)
    except PermissionError:
        # 遇到文件占用，延迟1秒重试
        time.sleep(1)
        try:
            shutil.rmtree(dir_path)
        except Exception as e:
            print(f"警告：清理文件夹 {dir_path} 失败（不影响功能）：{str(e)}")
    except Exception as e:
        print(f"清理文件夹 {dir_path} 异常：{str(e)}")


# ===================== 工具函数：生成文件唯一标识 =====================
def get_file_unique_key(file_paths):
    """根据文件路径列表生成唯一标识（用于缓存）"""
    import hashlib
    # 排序后拼接，避免路径顺序不同导致标识不同
    sorted_paths = sorted(file_paths)
    key_str = "|".join(sorted_paths)
    return hashlib.md5(key_str.encode()).hexdigest()

#===================== 工具函数：清理向量库 =====================
def clear_vector_db_cache():
    vector_db_cache.clear()  # 清空内存缓存
    safe_remove_dir(VECTOR_DB_CACHE_DIR)  # 清理磁盘缓存
    print("向量库缓存已全部清理")
# ===================== 核心函数定义 =====================
def load_and_retrieve_relevant_content(file_paths, question, use_cache=True):
    """
    加载文件并检索和问题最相关的内容（优化向量库管理）
    :param file_paths: 文件路径列表
    :param question: 用户问题
    :param use_cache: 是否使用缓存（重复调用同一文件时跳过重新创建向量库）
    :return: 相关文本片段拼接结果
    """
    # -------------------- 初始化文本分片器 --------------------
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n\n", "\n", "。", "！", "？", "，", "、"]
    )

    # -------------------- 加载所有文件并分片 --------------------
    all_chunks = []
    for file_path in file_paths:
        try:
            doc_content = load_document(file_path)
            if not doc_content.strip():
                print(f"文件 {file_path} 内容为空，跳过")
                continue
            chunks = text_splitter.split_text(doc_content)
            all_chunks.extend(chunks)
            print(f"文件 {file_path} 加载完成，分片数量：{len(chunks)}")
        except Exception as e:
            print(f"加载文件 {file_path} 失败：{str(e)}，跳过该文件")
            continue

    if not all_chunks:
        return ""

    # -------------------- 初始化嵌入模型 --------------------
    embeddings = OllamaEmbeddings(model="qwen2.5:0.5b-instruct-q4_k_m")

    # -------------------- 优化：向量库复用 + 避免文件占用 --------------------
    file_key = get_file_unique_key(file_paths)
    vector_db = None

    if use_cache and file_key in vector_db_cache:
        # 复用缓存的向量库（避免重复创建）
        vector_db = vector_db_cache[file_key]
        print(f"复用缓存的向量库（文件标识：{file_key}）")
    else:
        # 新创建向量库：使用唯一缓存目录（避免多调用冲突）
        unique_db_dir = os.path.join(VECTOR_DB_CACHE_DIR, file_key)
        # 先清理旧的同名目录（避免残留）
        safe_remove_dir(unique_db_dir)

        # 创建向量库（使用唯一目录，避免多线程冲突）
        vector_db = Chroma.from_texts(
            texts=all_chunks,
            embedding=embeddings,
            persist_directory=unique_db_dir  # 每个文件组合用独立目录
        )

        # 加入缓存（可选：设置缓存过期时间，避免内存泄漏）
        if use_cache:
            vector_db_cache[file_key] = vector_db
        print(f"创建新向量库（存储路径：{unique_db_dir}）")

    # -------------------- 检索相关片段 --------------------
    retriever = vector_db.as_retriever(search_kwargs={"k": RETRIEVE_TOP_K})
    relevant_docs = retriever.invoke(question)
    relevant_content = "\n\n".join([doc.page_content for doc in relevant_docs])

    # -------------------- 长度限制 --------------------
    if len(relevant_content) > MAX_CONTENT_LENGTH:
        relevant_content = relevant_content[:MAX_CONTENT_LENGTH]
        print(f"检索结果过长，截取前 {MAX_CONTENT_LENGTH} 字符")

    # -------------------- 非缓存模式下清理临时文件 --------------------
    if not use_cache:
        # 先删除集合（释放文件锁），再删文件夹
        try:
            vector_db.delete_collection()
        except Exception as e:
            print(f"删除向量库集合失败：{str(e)}")
        # 安全删除目录（处理Windows文件占用）
        if file_key in vector_db_cache:
            del vector_db_cache[file_key]
        unique_db_dir = os.path.join(VECTOR_DB_CACHE_DIR, file_key)
        safe_remove_dir(unique_db_dir)

    print(f"检索到相关内容长度：{len(relevant_content)}")
    return relevant_content