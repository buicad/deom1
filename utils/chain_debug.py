                                                       # 空行


def print_prompt(prompt, logger=None):                 # 提示词调试打印函数，传入提示词对象和可选的日志器
    if logger:                                         # 如果传入了日志器实例
        logger.info(f"[print_prompt]" + "==========")  # 使用日志器记录分隔线
        logger.info(f"{prompt.to_string()}")           # 使用日志器记录提示词的完整文本内容
        logger.info(f"[print_prompt]" + "==========")  # 使用日志器记录分隔线
    else:                                              # 如果未传入日志器
        print(f"[print_prompt]" + "==========")        # 使用print打印分隔线到控制台
        print(f"{prompt.to_string()}")                 # 使用print打印提示词的完整文本内容到控制台
        print(f"[print_prompt]" + "==========")        # 使用print打印分隔线到控制台

    return prompt                                      # 原样返回提示词对象，不影响链的正常执行（调试透传）
