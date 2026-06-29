from langchain.agents import create_agent               # 导入LangChain智能体创建函数，用于构建ReAct模式的Agent
from agent.tools.middleware import monitor_tool, log_before_model, report_prompt_switch  # 导入三个中间件：工具监控、模型调用前日志、动态提示词切换
from agent.tools.agent_tools import (rag_summarize, get_weather, get_user_location, get_user_id, get_current_month,  # 导入所有工具函数
                                     fetch_external_data, fill_context_for_report)
from model.factory import chat_model                    # 导入全局聊天模型实例（已配置为本地Ollama模型）
from utils.prompt_loader import load_system_prompt      # 导入系统提示词加载函数，从文件读取Agent的系统提示词


class ReactAgent(object):                              # ReAct智能体类，封装工具调用和LLM交互的完整流程
    def __init__(self):                                # 初始化方法，创建智能体实例
        self.agent = create_agent(                     # 调用create_agent创建ReAct模式智能体
            model=chat_model,                          # 传入聊天模型实例（本地Ollama的qwen3:4b）
            system_prompt=load_system_prompt(),         # 传入系统提示词，定义Agent的角色和行为规则
            tools=[rag_summarize, get_weather, get_user_location, get_user_id, get_current_month,  # 传入可用工具列表，Agent可自主决定调用哪些工具
                   fetch_external_data, fill_context_for_report],
            middleware=[monitor_tool, log_before_model, report_prompt_switch],  # 传入中间件列表，在工具调用和模型调用前后插入自定义逻辑
        )

    def execute_stream(self, query):                   # 流式执行方法，逐片段返回Agent的回答，适合前端逐字渲染
        input_dict = {                                 # 构造Agent的输入字典
            "messages": [                              # messages列表，符合LangChain消息格式
                {"role": "user", "content": query},    # 用户消息，role为user，content为用户提问
            ]
        }

        for chunk in self.agent.stream(input_dict, stream_mode="values", context={"report": False}):  # 以流式模式执行Agent，stream_mode="values"返回完整状态值，context初始设置report=False
            latest_message = chunk["messages"][-1]     # 取消息列表的最后一条（最新生成的消息）
            if latest_message.content:                 # 判断消息内容是否非空（避免输出空内容的消息）
                yield latest_message.content.strip() + "\n"  # 去除首尾空白后追加换行符，逐片段yield给调用方

if __name__ == '__main__':                            # 直接运行本文件时的测试入口
    agent = ReactAgent()                               # 创建ReAct智能体实例
    for chunk in agent.execute_stream("扫地机器人在我所在地区的气温下如何保养"):  # 流式执行测试问题
        print(chunk, end="", flush=True)               # 逐片段打印到控制台，end=""不额外换行，flush=True立即刷新输出
