from utils.config_handler import prompts_conf          # 导入提示词配置字典，读取各提示词文件的相对路径
from utils.path_tools import get_abs_path              # 导入路径工具函数，将相对路径转为绝对路径
from utils.logger_handler import logger                # 导入日志器实例，记录提示词加载过程中的错误日志


def load_system_prompt():                              # 加载系统提示词的函数，从文件读取Agent的系统提示词
    try:                                               # 捕获配置键不存在的异常
        system_prompt_path = get_abs_path(prompts_conf["main_prompt_path"])  # 从配置中获取系统提示词文件路径并转为绝对路径
    except KeyError as e:                              # 捕获KeyError，说明配置中缺少main_prompt_path字段
        logger.error(f"[load_system_prompt]解析系统提示词文件路径失败。")  # 记录错误日志
        raise e                                        # 重新抛出异常，由调用方处理

    try:                                               # 捕获文件读取过程中的异常
        return open(system_prompt_path, "r", encoding="utf-8").read()  # 以UTF-8编码打开系统提示词文件并读取全部内容
    except FileNotFoundError as e:                     # 捕获文件不存在异常
        logger.error(f"[load_system_prompt]系统提示词文件{system_prompt_path}不存在. {str(e)}")  # 记录错误日志
        raise e                                        # 重新抛出异常
    except Exception as e:                             # 捕获其他所有异常
        logger.error(f"[load_system_prompt]解析系统提示词{system_prompt_path}失败. {str(e)}")  # 记录错误日志
        raise e                                        # 重新抛出异常


def load_report_prompt():                              # 加载报告提示词的函数，从文件读取报告生成场景的专用提示词
    try:                                               # 捕获配置键不存在的异常
        report_prompt_path = get_abs_path(prompts_conf["report_prompt_path"])  # 从配置中获取报告提示词文件路径并转为绝对路径
    except KeyError as e:                              # 捕获KeyError，说明配置中缺少report_prompt_path字段
        logger.error(f"[report_prompt_path]解析系统提示词文件路径失败。")  # 记录错误日志
        raise e                                        # 重新抛出异常

    try:                                               # 捕获文件读取过程中的异常
        return open(report_prompt_path, "r", encoding="utf-8").read()  # 以UTF-8编码打开报告提示词文件并读取全部内容
    except FileNotFoundError as e:                     # 捕获文件不存在异常
        logger.error(f"[report_prompt_path]报告提示词文件{report_prompt_path}不存在. {str(e)}")  # 记录错误日志
        raise e                                        # 重新抛出异常
    except Exception as e:                             # 捕获其他所有异常
        logger.error(f"[report_prompt_path]解析报告提示词{report_prompt_path}失败. {str(e)}")  # 记录错误日志
        raise e                                        # 重新抛出异常
