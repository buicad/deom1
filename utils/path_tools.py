import os                                              # 导入操作系统模块，用于路径操作


def get_project_root() -> str:                         # 获取工程根目录的函数，无论脚本在哪个目录运行都能返回正确路径
    """
    获取工程根目录（无论脚本在哪个目录运行，都能返回正确的根目录）
    原理：基于当前文件的绝对路径，向上推导到工程根目录
    """
    current_file = os.path.abspath(__file__)           # 获取当前文件（path_tools.py）的绝对路径
    current_dir = os.path.dirname(current_file)        # 获取当前文件所在目录（utils/）的绝对路径
    project_root = os.path.dirname(current_dir)        # 获取utils/的上一级目录，即工程根目录
    return project_root                                # 返回工程根目录的绝对路径字符串


def get_abs_path(relative_path: str) -> str:          # 将工程内相对路径转为绝对路径的函数
    """
    将工程内的相对路径转为绝对路径（统一路径基准）
    :param relative_path: 相对于工程根目录的路径，如 "config/rag.yml"
    :return: 绝对路径
    """
    project_root = get_project_root()                  # 获取工程根目录的绝对路径
    return os.path.join(project_root, relative_path)   # 拼接工程根目录和相对路径，返回完整的绝对路径
