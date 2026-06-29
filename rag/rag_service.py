from langchain_core.documents import Document          # 导入LangChain文档对象类型，用于封装文本内容和元数据
from langchain_core.prompts import PromptTemplate      # 导入提示词模板类，用于定义变量占位符的提示词
from langchain_core.output_parsers import PydanticOutputParser, StrOutputParser  # 导入输出解析器：Pydantic结构化解析和字符串解析
from rag.vector_store import VectorStoreService        # 导入向量存储服务类，用于知识库的向量检索
from utils.logger_handler import logger                # 导入日志器实例，记录RAG服务执行日志
from utils.config_handler import prompts_conf          # 导入提示词配置字典，读取提示词文件路径
from langchain_core.runnables import RunnableLambda    # 导入Lambda Runnable，将普通函数包装为可链式调用的Runnable
from utils.chain_debug import print_prompt             # 导入提示词调试打印函数，用于调试时查看完整提示词
from model.factory import chat_model                   # 导入全局聊天模型实例（本地Ollama的qwen3:4b）
from utils.path_tools import get_abs_path              # 导入路径工具函数，将相对路径转为绝对路径


class RagSummarizeService:                             # RAG摘要服务类，封装检索增强生成的完整流程
    _PROMPT_TEXT: str = None                           # 类变量缓存提示词文本，所有实例共用，避免重复读文件

    def __init__(self, vector_store: VectorStoreService):  # 初始化方法，传入向量存储服务实例
        self.vector_store = vector_store               # 保存向量存储服务引用
        self.retriever = self.vector_store.get_retriever()  # 从向量存储服务获取检索器，用于相似度检索
        self.prompt_text = self._load_prompt_text()    # 加载RAG摘要提示词文本
        self.prompt_template = PromptTemplate.from_template(self.prompt_text)  # 根据提示词文本创建PromptTemplate实例
        self.model = chat_model                        # 使用全局聊天模型实例（本地Ollama的qwen3:4b）
        self.chain = self._init_chain()                # 初始化并构建完整的执行链

    def _load_prompt_text(self) -> str:                # 加载提示词文本的私有方法，带缓存机制
        if self._PROMPT_TEXT is not None:              # 如果类变量缓存已有值（之前已加载过）
            return self._PROMPT_TEXT                   # 直接返回缓存的提示词文本，避免重复读文件

        path = get_abs_path(prompts_conf["rag_summarize_prompt_path"])  # 从配置中获取提示词文件路径并转为绝对路径
        try:                                           # 捕获文件读取过程中的异常
            with open(path, "r", encoding="utf-8") as f:  # 以UTF-8编码打开提示词文件
                prompt_text = f.read().strip()         # 读取全部内容并去除首尾空白
        except PermissionError:                        # 捕获权限错误
            logger.error(f"无权限读取提示词文件：{path}")  # 记录错误日志
            raise PermissionError(f"无权限读取提示词文件：{path}")  # 重新抛出权限异常
        except UnicodeDecodeError:                     # 捕获编码错误
            logger.error(f"提示词文件编码错误（需UTF-8）：{path}")  # 记录错误日志
            raise ValueError(f"提示词文件编码错误（需UTF-8）：{path}")  # 抛出值错误异常
        except Exception as e:                         # 捕获其他异常
            logger.error(f"读取提示词文件失败：{str(e)}")  # 记录错误日志
            raise RuntimeError(f"读取提示词文件失败：{str(e)}")  # 抛出运行时异常

        if not prompt_text:                            # 检查提示词内容是否为空
            logger.error(f"提示词文件内容为空：{path}")  # 记录错误日志
            raise ValueError(f"提示词文件内容为空：{path}")  # 抛出值错误异常

        self._PROMPT_TEXT = prompt_text                # 将加载的提示词文本缓存到类变量
        return prompt_text                             # 返回提示词文本

    def _init_chain(self):                             # 初始化执行链的私有方法，组装提示词→模型→解析的完整链
        chain = self.prompt_template | self.model | StrOutputParser()  # 用LCEL语法串联：提示词模板 → 聊天模型 → 字符串输出解析器
        return chain                                   # 返回构建好的执行链

    def retrieve_docs(self, query: str) -> list[Document]:  # 检索文档方法，传入用户查询，返回相关文档列表
        return self.retriever.invoke(query)            # 调用检索器的invoke方法，返回与查询最相似的文档列表

    def rag_summarize(self, query: str) -> str:        # RAG摘要方法，传入用户查询，返回基于知识库的摘要回答
        input_dict = {}                                # 初始化输入字典，用于填充提示词模板的变量

        context_docs = self.retrieve_docs(query)       # 调用检索方法，获取与用户查询相关的文档列表
        context = ""                                   # 初始化上下文字符串，用于拼接所有参考资料的文本
        counter = 0                                    # 初始化计数器，用于编号参考资料
        for doc in context_docs:                       # 遍历每个检索到的文档
            counter += 1                               # 计数器递增
            context += f"【参考资料{counter}】：参考资料：{doc.page_content} | 参考元数据：{doc.metadata}\n"  # 将文档内容和元数据格式化拼接到上下文字符串中
        input_dict["input"] = query                    # 将用户查询填入input变量
        input_dict["context"] = context                # 将拼接好的参考资料填入context变量

        return self.chain.invoke(input_dict)           # 调用执行链的invoke方法，传入填充好的变量字典，返回LLM生成的摘要回答


if __name__ == '__main__':                            # 直接运行本文件时的测试入口
    vs = VectorStoreService()                          # 创建向量存储服务实例
    rag = RagSummarizeService(vs)                      # 创建RAG摘要服务实例，传入向量存储服务

    print(rag.rag_summarize("小户型适合哪种扫地机器人？"))  # 测试：查询"小户型适合哪种扫地机器人？"并打印结果
