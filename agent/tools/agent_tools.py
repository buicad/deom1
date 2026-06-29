from langchain_core.tools import tool                  # 导入tool装饰器，将普通函数注册为LangChain可调用工具
from langgraph.prebuilt.tool_node import ToolCallRequest  # 导入工具调用请求类型，用于中间件中获取工具调用信息

from rag.vector_store import VectorStoreService        # 导入向量存储服务类，用于知识库的向量检索
from rag.rag_service import RagSummarizeService        # 导入RAG摘要服务类，封装检索+生成完整流程
import random, os                                     # 导入随机数模块和操作系统模块
from utils.config_handler import agent_conf            # 导入Agent配置字典，读取外部数据路径等参数
from utils.path_tools import get_abs_path              # 导入路径工具函数，将相对路径转为绝对路径
from utils.logger_handler import logger                # 导入日志器实例，用于记录工具调用的日志


vector_store = VectorStoreService()                    # 创建向量存储服务实例，初始化Chroma向量数据库和文本分割器
rag = RagSummarizeService(vector_store)                # 创建RAG摘要服务实例，传入向量存储服务，初始化检索链

user_ids = ["1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010",]  # 模拟用户ID列表，供get_user_id工具随机选取
month_arr = ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06",  # 模拟月份列表，供get_current_month工具随机选取
             "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", ]

external_data = {}                                    # 外部数据缓存字典，按用户ID和月份索引使用记录，延迟加载

@tool(description="从向量存储中检索参考资料")           # 注册为LangChain工具，描述供LLM判断何时调用
def rag_summarize(query: str) -> str:                  # RAG摘要工具，传入用户查询，返回基于知识库的摘要回答
    return rag.rag_summarize(query)                    # 调用RAG服务的rag_summarize方法，执行检索+生成


@tool(description="获取指定城市的天气，以消息字符形式返回")  # 注册为工具，供LLM查询天气信息
def get_weather(city: str) -> str:                     # 天气查询工具，传入城市名，返回天气信息字符串
    return f"城市{city}天气为晴天，气温26摄氏度，空气湿度50%，南风1级，AQI21，最近6小时内降雨概率极低"  # 返回模拟的天气数据（固定值）


@tool(description="获取用户所在城市名称，以纯字符形式返回")  # 注册为工具，供LLM获取用户位置
def get_user_location() -> str:                        # 用户位置工具，无参数，返回用户所在城市
    return random.choice(["深圳", "合肥", "杭州"])       # 从三个城市中随机选取一个返回（模拟数据）


@tool(description="获取用户ID，以纯字符形式返回")        # 注册为工具，供LLM获取当前用户ID
def get_user_id() -> str:                              # 用户ID工具，无参数，返回用户ID字符串
    return random.choice(user_ids)                     # 从预设用户ID列表中随机选取一个返回（模拟数据）


@tool(description="获取当前月份，以纯字符形式返回")       # 注册为工具，供LLM获取当前月份
def get_current_month() -> str:                        # 当前月份工具，无参数，返回月份字符串
    return random.choice(month_arr)                    # 从预设月份列表中随机选取一个返回（模拟数据）


def generate_external_data():                          # 外部数据加载函数，从CSV文件读取使用记录并缓存到字典
    if not external_data:                              # 如果缓存字典为空，才执行加载（避免重复读取文件）
        if "external_data_path" not in agent_conf:     # 检查配置中是否包含外部数据路径字段
            raise KeyError("配置中缺少 external_data_path 字段")  # 缺少配置则抛出键错误异常

        external_data_path = get_abs_path(agent_conf["external_data_path"])  # 将配置中的相对路径转为绝对路径

        if not os.path.exists(external_data_path):     # 检查外部数据文件是否存在
            raise FileNotFoundError(f"外部数据文件不存在: {external_data_path}")  # 文件不存在则抛出异常

        with open(external_data_path, "r", encoding="utf-8") as f:  # 以UTF-8编码打开CSV文件
            for line in f.readlines()[1:]:             # 跳过首行（表头），逐行读取CSV数据
                arr = line.strip().split(",")          # 去除首尾空白后按逗号分割为字段数组

                user_id = arr[0].replace('"', "")      # 第1列：用户ID，去除可能的双引号
                feature = arr[1].replace('"', "")      # 第2列：特征描述，去除双引号
                efficiency = arr[2].replace('"', "")   # 第3列：效率数据，去除双引号
                consumables = arr[3].replace('"', "")  # 第4列：耗材数据，去除双引号
                comparison = arr[4].replace('"', "")   # 第5列：对比数据，去除双引号
                time = arr[5].replace('"', "")         # 第6列：时间（月份），去除双引号

                if user_id not in external_data:       # 如果该用户ID尚未在字典中创建键
                    external_data[user_id] = {}        # 为该用户创建嵌套字典，以月份为二级键

                external_data[user_id][time] = {       # 按用户ID和月份存储使用记录
                    "特征": feature,                    # 特征字段
                    "效率": efficiency,                 # 效率字段
                    "耗材": consumables,                # 耗材字段
                    "对比": comparison,                 # 对比字段
                }



@tool(description="检索指定用户在指定月份的扫地/扫拖机器人完整使用记录，以纯字符形式返回，如未检索到返回空字符串")  # 注册为工具，供LLM查询用户使用记录
def fetch_external_data(user_id: str, month: str) -> str:  # 外部数据检索工具，传入用户ID和月份
    generate_external_data()                           # 确保外部数据已加载（首次调用时从CSV读取并缓存）
    try:                                               # 尝试从缓存字典中检索数据
        return external_data[user_id][month]           # 返回指定用户在指定月份的使用记录字典
    except KeyError:                                   # 如果用户ID或月份不存在于字典中
        logger.warn(f"[fetch_external_data]未能检索到用户:{user_id}在{month}的数据。")  # 记录警告日志
        return ""                                      # 返回空字符串，表示未检索到数据


@tool(description="无入参，无返回值，调用后触发中间件自动为报告生成场景动态注入上下文信息，为后续提示词切换提供上下文支撑")  # 注册为工具，调用后触发报告上下文注入
def fill_context_for_report():                         # 报告上下文填充工具，无参数无实质逻辑，仅作为中间件触发信号
    return "fill_context_for_report已调用"              # 返回确认字符串，中间件monitor_tool会检测到此工具名并注入report=True
