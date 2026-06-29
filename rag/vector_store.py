from langchain_core.documents import Document          # 导入LangChain文档对象类型，用于封装文本内容和元数据
from langchain_text_splitters import RecursiveCharacterTextSplitter  # 导入递归字符文本分割器，用于将长文档拆分为小片段
from model.factory import embed_model                  # 导入全局嵌入模型实例（本地Ollama的bge-m3）
from langchain_chroma import Chroma                    # 导入Chroma向量数据库客户端，用于存储和检索文档向量
from utils.config_handler import chroma_conf           # 导入Chroma配置字典，读取集合名、分片参数等
import os                                              # 导入操作系统模块，用于文件路径检查
from utils.file_handler import get_file_md5_hex, listdir_with_allowed_type, csv_loader, pdf_loader, txt_loader  # 导入文件处理工具：MD5计算、目录遍历、各格式文件加载器
from utils.logger_handler import logger                # 导入日志器实例，记录向量存储服务执行日志
from utils.path_tools import get_abs_path              # 导入路径工具函数，将相对路径转为绝对路径


class VectorStoreService:                              # 向量存储服务类，封装Chroma向量数据库的初始化、文档加载和检索
    def __init__(self):                                # 初始化方法，创建Chroma客户端和文本分割器
        self.vector_store = Chroma(                    # 创建Chroma向量数据库客户端实例
            collection_name=chroma_conf["collection_name"],  # 指定集合名称，类似于数据库的表名
            embedding_function=embed_model,            # 指定嵌入函数，使用本地Ollama的bge-m3模型将文本转为向量
            persist_directory=get_abs_path(chroma_conf["persist_directory"]),  # 指定数据持久化存储目录的绝对路径
        )

        self.spliter = RecursiveCharacterTextSplitter(  # 创建递归字符文本分割器实例
            chunk_size=chroma_conf["chunk_size"],      # 每个文本分段的最大字符数
            chunk_overlap=chroma_conf["chunk_overlap"],  # 相邻分段之间重叠的字符数，保证边界处语义不断裂
            separators=chroma_conf["separators"],      # 分割优先级列表：先按空行，再换行，再句号等
            length_function=len,                       # 使用Python内置len函数计算文本长度
        )

    def get_retriever(self):                           # 获取检索器方法，返回可用于相似度检索的retriever对象
        return self.vector_store.as_retriever(search_kwargs={"k": chroma_conf["k"]})  # 创建检索器，k指定返回最相似的k个文档

    def load_document(self):                           # 文档加载方法，从数据目录读取文件、分片、向量化并存入Chroma

        def check_md5_hex(md5_for_check):              # 内部函数：检查MD5值是否已存在，用于判断文件是否已入库
            if not os.path.exists(get_abs_path(chroma_conf["md5_hex_store"])):  # 检查MD5记录文件是否存在
                open(get_abs_path(chroma_conf["md5_hex_store"]), "w", encoding="utf-8").close()  # 不存在则创建空文件
                return False                           # 文件刚创建，MD5值肯定不存在，返回False

            with open(get_abs_path(chroma_conf["md5_hex_store"]), "r", encoding="utf-8") as f:  # 以UTF-8编码打开MD5记录文件
                for line in f.readlines():             # 逐行读取MD5记录
                    line = line.strip()                # 去除首尾空白
                    if line == md5_for_check:          # 如果找到匹配的MD5值
                        return True                    # 该文件已入库，返回True

            return False                               # 遍历完未找到匹配，返回False

        def save_md5_hex(md5_for_save):                # 内部函数：将新的MD5值追加到MD5记录文件中
            with open(get_abs_path(chroma_conf["md5_hex_store"]), "a", encoding="utf-8") as f:  # 以追加模式打开MD5记录文件
                f.write(md5_for_save+"\n")             # 写入MD5值并换行

        def get_file_documents(read_path: str):        # 内部函数：根据文件扩展名选择对应的加载器读取文件内容
            if read_path.endswith("txt"):              # 如果是txt文件
                return txt_loader(read_path)           # 使用txt加载器读取
            elif read_path.endswith("pdf"):            # 如果是pdf文件
                return pdf_loader(read_path)           # 使用pdf加载器读取
            elif read_path.endswith("csv"):            # 如果是csv文件
                return csv_loader(read_path)           # 使用csv加载器读取
            else:                                      # 其他不支持的文件类型
                return []                              # 返回空列表，跳过该文件

        allowed_files_path = listdir_with_allowed_type(  # 获取数据目录下所有允许类型的文件路径列表
            get_abs_path(chroma_conf["data_path"]),    # 数据目录的绝对路径
            tuple(chroma_conf["allow_knowledge_file_type"])  # 允许的文件类型元组，如("txt","pdf","csv")
        )

        for path in allowed_files_path:                # 遍历每个允许的文件路径
            md5_hex = get_file_md5_hex(path)           # 计算当前文件的MD5哈希值

            if not md5_hex:                            # 如果MD5计算失败（返回None）
                logger.warning(f"[加载知识库] {path} MD5计算失败，跳过")  # 记录警告日志
                continue                               # 跳过当前文件，处理下一个

            if check_md5_hex(md5_hex):                 # 检查该MD5值是否已存在于记录中（文件已入库）
                logger.info(f"[加载知识库] {path} 内容已经存在于知识库，跳过")  # 记录信息日志
                continue                               # 跳过当前文件，避免重复入库

            try:                                       # 捕获文件加载和分片过程中的异常
                documents: list[Document] = get_file_documents(path)  # 使用对应加载器读取文件，返回文档对象列表

                if not documents:                      # 如果加载结果为空列表（文件无有效内容）
                    logger.warning(f"[加载知识库] {path} 无有效文本内容，跳过")  # 记录警告日志
                    continue                           # 跳过当前文件

                split_document: list[Document] = self.spliter.split_documents(documents)  # 使用文本分割器将文档拆分为小片段

                if not split_document:                 # 如果分片结果为空列表
                    logger.warning(f"[加载知识库] {path} 分片后无内容，跳过")  # 记录警告日志
                    continue                           # 跳过当前文件

                self.vector_store.add_documents(split_document)  # 将分片后的文档添加到Chroma向量数据库（自动向量化）

                save_md5_hex(md5_hex)                  # 将当前文件的MD5值保存到记录文件，标记已入库

                logger.info(f"[加载知识库] {path} 内容加载成功")  # 记录加载成功日志
            except Exception as e:                     # 捕获所有异常
                logger.error(f"[加载知识库] {path} 加载失败：{str(e)}", exc_info=True)  # 记录错误日志，exc_info=True输出完整堆栈
                continue                               # 跳过当前文件，继续处理下一个


if __name__ == '__main__':                            # 直接运行本文件时的测试入口
    store = VectorStoreService()                       # 创建向量存储服务实例

    store.load_document()                              # 加载知识库文档到向量数据库

    retriever = store.get_retriever()                  # 获取检索器

    res = retriever.invoke("迷路")                      # 测试检索：查询"迷路"关键词
    for r in res:                                      # 遍历检索结果
        print(r.page_content)                          # 打印文档内容
        print("-" * 20)                                # 打印分隔线
