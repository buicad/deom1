from abc import ABC                                    # 导入抽象基类，用于定义抽象工厂接口
from abc import abstractmethod                        # 导入抽象方法装饰器，强制子类实现指定方法
from langchain_ollama import ChatOllama, OllamaEmbeddings  # 导入Ollama本地聊天模型和嵌入模型
from langchain_core.language_models.chat_models import BaseChatModel  # 导入聊天模型基类，用于类型标注
from langchain_core.embeddings import Embeddings      # 导入嵌入模型基类，用于类型标注
from typing import Optional                           # 导入可选类型，用于标注返回值可能为None
from utils.config_handler import rag_conf             # 导入RAG配置字典，读取模型名称等参数


class BaseModelFactory(ABC):                          # 模型工厂抽象基类，定义统一的模型生成接口
    @abstractmethod                                   # 标记为抽象方法，子类必须实现
    def generator(self) -> Optional[Embeddings | BaseChatModel]:  # 生成模型实例，返回嵌入模型或聊天模型
        pass                                          # 抽象方法不实现，由子类覆写


class ChatModelFactory(BaseModelFactory):             # 聊天模型工厂，继承抽象基类，专门生成聊天模型
    def generator(self) -> Optional[Embeddings | BaseChatModel]:  # 实现抽象方法，生成Ollama聊天模型
        return ChatOllama(model=rag_conf["chat_model_name"])  # 使用本地Ollama创建聊天模型，模型名从配置读取（qwen3:4b）


class EmbeddingsFactory(BaseModelFactory):            # 嵌入模型工厂，继承抽象基类，专门生成嵌入模型
    def generator(self) -> Optional[Embeddings | BaseChatModel]:  # 实现抽象方法，生成Ollama嵌入模型
        return OllamaEmbeddings(model=rag_conf["embedding_model_name"])  # 使用本地Ollama创建嵌入模型，模型名从配置读取（bge-m3）


chat_model = ChatModelFactory().generator()           # 实例化聊天模型工厂并生成聊天模型实例，供全局使用
embed_model = EmbeddingsFactory().generator()         # 实例化嵌入模型工厂并生成嵌入模型实例，供全局使用
