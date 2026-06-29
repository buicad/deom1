from typing import Callable, Any                       # 导入类型标注：Callable可调用类型，Any任意类型
from langchain.agents import AgentState                # 导入Agent状态类型，包含messages等字段
from langchain.agents.middleware import wrap_tool_call, before_model, dynamic_prompt, ModelRequest  # 导入三个中间件装饰器和模型请求类型
from langchain.tools.tool_node import ToolCallRequest  # 导入工具调用请求类型，包含tool_call信息和runtime
from langchain_core.messages import ToolMessage        # 导入工具消息类型，工具执行结果的消息格式
from langgraph.runtime import Runtime                  # 导入LangGraph运行时类型，用于访问context上下文
from langgraph.types import Command                    # 导入Command类型，用于工具返回特殊指令
from utils.logger_handler import logger                # 导入日志器实例，记录中间件执行日志
from utils.prompt_loader import load_system_prompt, load_report_prompt  # 导入系统提示词和报告提示词加载函数


@wrap_tool_call                                        # 装饰器：将函数注册为工具调用中间件，在每个工具执行前后触发
def monitor_tool(                                      # 工具监控中间件，记录工具调用信息并处理特殊工具的上下文注入
        request: ToolCallRequest,                      # 工具调用请求对象，包含tool_call字典和runtime
        handler: Callable[[ToolCallRequest], ToolMessage | Command]  # 下一个处理器（实际执行工具的函数）
) -> ToolMessage | Command:                            # 返回工具执行结果消息或特殊指令
    logger.info(f"[tool monitor]执行工具: {request.tool_call['name']}")  # 记录正在执行的工具名称
    logger.info(f"[tool monitor]参数: {request.tool_call['args']}")  # 记录工具调用参数
    try:                                               # 捕获工具执行过程中的异常
        result = handler(request)                      # 调用下一个处理器，实际执行工具逻辑
        logger.info(f"[tool monitor]工具{request.tool_call['name']}调用成功")  # 记录工具调用成功

        if request.tool_call['name'] == 'fill_context_for_report':  # 检测是否为报告上下文填充工具
            logger.info(f"[tool monitor]fill_context_for_report工具被调用，注入上下文 report=True")  # 记录上下文注入操作
            request.runtime.context["report"] = True   # 在运行时上下文中设置report=True，触发后续提示词切换
        return result                                  # 返回工具执行结果
    except Exception as e:                             # 捕获工具执行异常
        logger.info(f"工具{request.tool_call['name']}调用失败: {e}")  # 记录工具调用失败信息
        raise                                          # 重新抛出异常，不吞没错误


@before_model                                         # 装饰器：将函数注册为模型调用前中间件，在LLM调用前触发
def log_before_model(state:AgentState, runtime: Runtime) -> dict[str, Any] | None:  # 模型调用前日志中间件，记录即将发送给模型的消息
    logger.info(f"[log_before_model]: 即将调用模型，带有{len(state['messages'])}条消息，消息如下：")  # 记录消息数量
    # for message in state['messages']:                # （已注释）遍历所有消息逐条记录
    #     logger.info(f"[log_before_model][{type(message).__name__}]: {message.content.strip()}")  # （已注释）记录每条消息的类型和内容
    logger.info(f"[log_before_model]: ----------省略已输出内容----------")  # 记录省略提示，避免日志过长
    logger.info(f"[log_before_model][{type(state['messages'][-1]).__name__}]: {state['messages'][-1].content.strip()}")  # 仅记录最后一条消息的类型和内容


    return None                                        # 返回None表示不修改状态，仅做日志记录


@dynamic_prompt                                       # 装饰器：将函数注册为动态提示词中间件，在LLM调用前动态选择提示词
def report_prompt_switch(request: ModelRequest) -> str:  # 动态提示词切换中间件，根据上下文决定使用系统提示词还是报告提示词
    is_report = request.runtime.context.get("report", False)  # 从运行时上下文中获取report标志，默认为False
    if is_report:                                     # 如果report标志为True，说明需要生成报告
        return load_report_prompt()                   # 返回报告提示词，引导LLM按报告格式输出

    return load_system_prompt()                       # 否则返回系统提示词，使用默认的客服提示词


