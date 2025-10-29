import streamlit as st
from robot import Robot
import funcs as fun

if __name__ == '__main__':
    # # 标题
    # st.title('Molly 医疗精灵')

    # with st.chat_message('AI'):
    #     st.write('你好! 我是医疗助手, 能回答各类医疗')

    # with st.chat_message('Human'):
    #     st.write('好呀!')

    # st.chat_input('输入要提问的问题')

        # streamlit中对话长期保存数据session_state处理


    # streamlit中对话长期保存数据session_state处理
    if st.session_state.get('started') is None:
        # 设置当前session_id
        st.session_state.current_session_id = "1"
        # 聊天机器人对象
        st.session_state.robot = Robot()
        # 加载聊天历史
        st.session_state.robot.memory.load()
        # 设置started状态值
        st.session_state.started = True

    # 查询所有聊天对话历史session列表（根据当前session_id提取消息列表）

    # 聊天窗体
    st.title('Molly 医聊精灵')

    chat_messages = fun.get_session_messages(st.session_state.current_session_id)

    for role, msg in chat_messages:
        with st.chat_message(role):
            st.write(msg)

    question = st.chat_input('输入要提问的问题')
    # 用户问题处理方法
    if question is not None:
        response = fun.create_response(question, st.session_state.current_session_id)
        st.chat_message('Human').write(question)
        st.chat_message('AI').write(response)



    # 侧边栏
    with st.sidebar:
        # 侧边栏标题
        st.header(f'当前对话ID:{st.session_state.current_session_id}')
        st.button('开始新对话',on_click=fun.start_session)

        # 模拟多个对话 session_id
        session_ids = fun.get_all_session_ids()
        
        for session_id in session_ids:

            with st.expander(f'对话ID:{session_id}'):
                col1,col2 = st.columns(2)

                col1.button('继续对话', key=f'Continue_{session_id}',
                            on_click=fun.continue_session,
                            args=(session_id,))
                col2.button('删除对话', key=f'Restart_{session_id}',
                            on_click=fun.delete_session,
                            args=(session_id,))

                # # 模拟对话历史
                # messages1 = [('AI','你好!我是AI'),('Human','你好我是人类')]

                # 通过id获取对话历史
                messages1 = fun.get_session_messages(session_id)

                for message in messages1:
                    role, content = message

                    with st.chat_message(role):
                        st.write(content)
