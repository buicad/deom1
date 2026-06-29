# logger_utils.py                                     # 日志工具模块，提供带脱敏功能的日志器
import logging                                         # 导入Python标准日志库
import os                                              # 导入操作系统模块，用于创建日志目录
import re                                              # 导入正则表达式模块，用于敏感信息脱敏匹配
from datetime import datetime                          # 导入日期时间类，用于按日期生成日志文件名
from typing import Optional                            # 导入可选类型，用于标注参数可能为None
from utils.path_tools import get_abs_path              # 导入路径工具函数，将相对路径转为绝对路径

LOG_ROOT = get_abs_path("logs")                        # 日志保存根目录的绝对路径
os.makedirs(LOG_ROOT, exist_ok=True)                   # 确保日志目录存在，exist_ok=True表示目录已存在时不报错

DEFAULT_LOG_FORMAT = logging.Formatter(                 # 日志格式配置对象，定义日志输出的字段和排列
    "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(message)s",  # 格式：时间 - 日志器名 - 级别 - 文件名:行号 - 消息
    datefmt="%Y-%m-%d %H:%M:%S"                        # 日期时间格式：年-月-日 时:分:秒
)


def mask_sensitive_data(text: str) -> str:             # 日志脱敏函数，隐藏API Key、手机号、邮箱等敏感信息
    """
    日志脱敏函数：隐藏API Key、手机号、邮箱等敏感信息
    :param text: 原始文本
    :return: 脱敏后的文本
    """
    if not isinstance(text, str):                      # 如果输入不是字符串类型
        return text                                    # 直接返回原值（非字符串无法脱敏）

    text = re.sub(r"sk-\w+", "sk-******", text)        # 脱敏OpenAI/通义千问API Key，将sk-开头的密钥替换为星号
    text = re.sub(r"1[3-9]\d{9}", "1**********", text)  # 脱敏手机号，将1开头的11位号码替换为星号
    text = re.sub(r"(\w+)@(\w+)\.(\w+)", r"\1****@\2.\3", text)  # 脱敏邮箱，保留用户名首段和域名，中间用星号替换
    text = re.sub(r"(password|key|secret)=[^& ]+", r"\1=******", text)  # 脱敏密码/密钥参数，将password/key/secret=后面的值替换为星号
    return text                                        # 返回脱敏后的文本


class SensitiveDataFilter(logging.Filter):             # 日志过滤器类，自动脱敏日志中的敏感信息
    """日志过滤器：自动脱敏日志中的敏感信息"""

    def filter(self, record: logging.LogRecord) -> bool:  # 过滤方法，每条日志输出前自动调用
        if record.msg:                                 # 如果日志消息不为空
            record.msg = mask_sensitive_data(record.msg)  # 对日志消息进行脱敏处理
        if record.args:                                # 如果日志消息有格式化参数
            record.args = tuple(mask_sensitive_data(arg) for arg in record.args)  # 对每个参数进行脱敏处理，转为元组
        return True                                    # 返回True表示允许该条日志输出（过滤只做脱敏，不过滤掉任何日志）


def get_logger(                                        # 获取配置好的日志器函数，开箱即用
        name: str = "agent",                           # 日志器名称，默认为"agent"，建议按模块命名
        console_level: int = logging.INFO,             # 控制台日志级别，默认INFO，开发时可设为DEBUG查看更多
        file_level: int = logging.DEBUG,               # 文件日志级别，默认DEBUG，记录详细信息供排查问题
        log_file: Optional[str] = None                 # 自定义日志文件名，默认按日期自动生成
) -> logging.Logger:                                   # 返回配置完成的Logger对象
    """
    获取配置好的日志器（开箱即用）
    :param name: 日志器名称（建议按模块命名，如agent.tools/agent.rag/agent.llm）
    :param console_level: 控制台日志级别（默认INFO，开发时可设为DEBUG）
    :param file_level: 文件日志级别（默认DEBUG，记录详细信息）
    :param log_file: 自定义日志文件名（默认按日期生成：agent_20240121.log）
    :return: 配置完成的Logger对象
    """
    logger = logging.getLogger(name)                   # 创建或获取指定名称的日志器实例
    logger.setLevel(logging.DEBUG)                     # 设置全局最低级别为DEBUG，允许所有级别的日志通过
    logger.addFilter(SensitiveDataFilter())            # 添加脱敏过滤器，对所有日志自动脱敏

    if logger.handlers:                                # 检查日志器是否已有处理器（避免多次导入时重复添加）
        return logger                                  # 已有处理器则直接返回，防止日志重复输出

    console_handler = logging.StreamHandler()          # 创建控制台日志处理器，将日志输出到终端
    console_handler.setLevel(console_level)            # 设置控制台处理器的日志级别
    console_handler.setFormatter(DEFAULT_LOG_FORMAT)   # 设置控制台处理器的日志格式
    logger.addHandler(console_handler)                 # 将控制台处理器添加到日志器

    if not log_file:                                   # 如果未指定自定义日志文件名
        log_file = os.path.join(LOG_ROOT, f"{name}_{datetime.now().strftime('%Y%m%d')}.log")  # 按日志器名称和当前日期生成文件名，如agent_20240121.log

    file_handler = logging.FileHandler(log_file, encoding="utf-8")  # 创建文件日志处理器，以UTF-8编码写入文件
    file_handler.setLevel(file_level)                  # 设置文件处理器的日志级别
    file_handler.setFormatter(DEFAULT_LOG_FORMAT)      # 设置文件处理器的日志格式
    logger.addHandler(file_handler)                    # 将文件处理器添加到日志器

    return logger                                      # 返回配置完成的日志器实例


logger = get_logger("agent")                           # 快捷获取默认Agent日志器，供全局直接使用
