import time                                             # 导入时间模块，用于流式输出时逐字延迟

import streamlit as st                                 # 导入Streamlit前端框架，用于构建Web聊天界面
from agent.react_agent import ReactAgent               # 导入ReactAgent智能体类，封装了工具调用和LLM交互逻辑

st.title("智扫通机器人智能客服")                        # 设置页面大标题
st.divider()                                           # 添加水平分隔线，分隔标题和聊天区域

if "message" not in st.session_state:                  # 检查session_state中是否已有消息列表（首次加载时不存在）
    st.session_state["message"] = [{"role": "assistant", "content": "你好，我是智扫通机器人智能客服，请问有什么可以帮助你？"}]  # 初始化消息列表，包含一条助手欢迎语

if "agent" not in st.session_state:                    # 检查session_state中是否已创建智能体实例（首次加载时不存在）
    st.session_state["agent"] = ReactAgent()           # 创建ReactAgent实例并缓存到session_state，避免每次交互重建

for message in st.session_state["message"]:            # 遍历历史消息列表，逐条渲染到聊天界面
    st.chat_message(message["role"]).write(message["content"])  # 根据角色(user/assistant)创建聊天气泡并写入内容

prompt = st.chat_input()                               # 在页面底部创建聊天输入框，用户输入后prompt为输入内容，未输入时为None

if prompt:                                             # 判断用户是否输入了内容
    st.chat_message("user").write(prompt)              # 以用户身份创建聊天气泡并显示用户输入的内容
    st.session_state["message"].append({"role": "user", "content": prompt})  # 将用户提问追加到消息历史列表中

    response_messages = []                             # 初始化列表，用于缓存AI回答的所有流式片段
    with st.spinner("智能客服思考中..."):                # 显示"思考中"的转圈动画，直到with块执行完毕
        res_stream = st.session_state["agent"].execute_stream(prompt)  # 调用智能体的流式执行方法，获取生成器

        def capture(generator, cache_list):            # 定义捕获生成器：同时做两件事：yield给页面渲染 + 缓存到列表
            for chunk in generator:                    # 遍历流式输出的每个文本片段
                cache_list.append(chunk)               # 将当前片段追加到缓存列表

                for char in chunk:                     # 遍历片段中的每个字符
                    time.sleep(0.01)                   # 每个字符间隔10毫秒，实现打字机效果
                    yield char                         # 逐字符yield给Streamlit实时渲染

        st.chat_message("assistant").write_stream(capture(res_stream, response_messages))  # 以助手身份创建气泡，使用write_stream逐字渲染流式输出
        st.session_state["message"].append({"role": "assistant", "content": response_messages[-1]})  # 将AI回答的最后一段追加到消息历史中
        st.rerun()                                     # 重新运行脚本，刷新页面使消息列表正确显示
