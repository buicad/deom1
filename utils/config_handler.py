import yaml                                            # 导入YAML解析库，用于读取yml配置文件
from utils.path_tools import get_abs_path              # 导入路径工具函数，将相对路径转为绝对路径

class ConfigHandler(object):                           # 配置处理器类，提供静态方法加载各类YAML配置文件
    @staticmethod                                      # 标记为静态方法，无需实例化即可调用
    def load_rag_config(config_path: str=get_abs_path("config/rag.yml"), encoding="utf-8"):  # 加载RAG配置文件，默认路径为config/rag.yml
        with open(config_path, "r", encoding=encoding) as f:  # 以指定编码打开配置文件
            return yaml.load(f.read(), Loader=yaml.FullLoader)  # 读取文件内容并用FullLoader解析YAML，返回字典

    @staticmethod                                      # 标记为静态方法
    def load_chroma_config(config_path: str=get_abs_path("config/chroma.yml"), encoding="utf-8"):  # 加载Chroma向量数据库配置文件
        with open(config_path, "r", encoding=encoding) as f:  # 以指定编码打开配置文件
            return yaml.load(f.read(), Loader=yaml.FullLoader)  # 解析YAML并返回字典

    @staticmethod                                      # 标记为静态方法
    def load_prompts_config(config_path: str=get_abs_path("config/prompts.yml"), encoding="utf-8"):  # 加载提示词配置文件
        with open(config_path, "r", encoding=encoding) as f:  # 以指定编码打开配置文件
            return yaml.load(f.read(), Loader=yaml.FullLoader)  # 解析YAML并返回字典

    @staticmethod                                      # 标记为静态方法
    def load_agent_config(config_path: str = get_abs_path("config/agent.yml"), encoding="utf-8"):  # 加载Agent配置文件
        with open(config_path, "r", encoding=encoding) as f:  # 以指定编码打开配置文件
            return yaml.load(f.read(), Loader=yaml.FullLoader)  # 解析YAML并返回字典


rag_conf = ConfigHandler.load_rag_config()             # 模块加载时立即读取RAG配置，得到包含chat_model_name和embedding_model_name的字典
chroma_conf = ConfigHandler.load_chroma_config()        # 模块加载时立即读取Chroma配置，得到包含集合名、分片参数等的字典
prompts_conf = ConfigHandler.load_prompts_config()      # 模块加载时立即读取提示词配置，得到包含各提示词文件路径的字典
agent_conf = ConfigHandler.load_agent_config()          # 模块加载时立即读取Agent配置，得到包含外部数据路径等的字典
