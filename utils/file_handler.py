import hashlib                                         # 导入哈希库，用于计算文件的MD5值
import os                                              # 导入操作系统模块，用于文件路径检查
from typing import Optional                            # 导入可选类型，用于标注返回值可能为None

from langchain_core.documents import Document          # 导入LangChain文档对象类型，用于封装文本内容和元数据
from langchain_community.document_loaders import CSVLoader, PyPDFLoader, TextLoader  # 导入三种文件加载器：CSV、PDF、纯文本


def get_file_md5_hex(filepath: str) -> Optional[str]:  # 计算文件MD5哈希值的函数，成功返回32位十六进制字符串，失败返回None
    """
    计算文件的MD5哈希值，返回十六进制字符串
    :param filepath: 文件的绝对/相对路径
    :return: 成功返回32位MD5十六进制字符串，失败返回None
    """
    if not os.path.exists(filepath):                   # 检查文件路径是否存在
        print(f"错误：文件 {filepath} 不存在")          # 打印错误信息
        return None                                    # 返回None表示计算失败

    if not os.path.isfile(filepath):                   # 检查路径是否为文件（排除目录）
        print(f"错误：{filepath} 不是有效文件")         # 打印错误信息
        return None                                    # 返回None表示计算失败

    md5_obj = hashlib.md5()                            # 初始化MD5哈希对象

    chunk_size = 4096                                  # 分片大小4KB，避免一次性加载大文件占满内存
    try:                                               # 捕获文件读取过程中的异常
        with open(filepath, "rb") as f:                # 以二进制模式打开文件（MD5计算要求二进制读取）
            while chunk := f.read(chunk_size):          # 每次读取4KB，使用海象运算符赋值并判断是否为空
                md5_obj.update(chunk)                   # 将当前分片数据更新到MD5摘要中

        md5_hex = md5_obj.hexdigest()                  # 获取MD5摘要的32位十六进制字符串
        return md5_hex                                 # 返回MD5十六进制字符串

    except PermissionError:                            # 捕获文件权限错误
        print(f"错误：无权限读取文件 {filepath}")       # 打印错误信息
        return None                                    # 返回None表示计算失败
    except Exception as e:                             # 捕获其他所有异常
        print(f"计算MD5失败：{str(e)}")                 # 打印错误信息
        return None                                    # 返回None表示计算失败


def listdir_with_allowed_type(path: str, allowed_types: tuple[str]):  # 列出目录中指定扩展名文件的函数
    files = []                                         # 初始化文件路径列表
    print("x2:", allowed_types, type(allowed_types))   # 调试打印：输出允许的文件类型和类型对象
    if not os.path.isdir(path):                        # 检查路径是否为有效目录
        print(f"错误：{path} 不是有效目录或不存在")     # 打印错误信息
        return tuple(files)                            # 返回空元组

    for f in os.listdir(path):                         # 遍历目录中的所有文件和子目录
        print("x1: ", f)                               # 调试打印：输出当前遍历到的文件名
        if f.endswith(allowed_types):                  # 检查文件扩展名是否在允许的类型元组中
            print("x2: ", f)                           # 调试打印：输出匹配到的文件名
            files.append(os.path.join(path, f))        # 将完整文件路径添加到列表中

    return tuple(files)                                # 返回文件路径元组（不可变，更安全）


def csv_loader(filepath: str, source_column=None, encoding='utf-8', csv_args=None) -> list[Document]:  # CSV文件加载函数，返回文档对象列表
    loader = CSVLoader(                                # 创建CSV加载器实例
        filepath,                                      # CSV文件路径
        source_column=source_column,                   # 指定来源列名（可选，用于标记文档来源）
        encoding=encoding,                             # 文件编码，默认UTF-8
        csv_args=csv_args,                             # CSV解析参数（如分隔符、引用符等，可选）
    )
    return loader.load()                               # 调用load方法加载CSV文件，返回文档对象列表


def pdf_loader(filepath: str, passwd=None) -> list[Document]:  # PDF文件加载函数，返回文档对象列表
    return PyPDFLoader(filepath, passwd).load()        # 创建PDF加载器实例并加载，passwd为PDF密码（可选）


def txt_loader(filepath: str) -> list[Document]:       # 纯文本文件加载函数，返回文档对象列表
    return TextLoader(filepath).load()                 # 创建文本加载器实例并加载
