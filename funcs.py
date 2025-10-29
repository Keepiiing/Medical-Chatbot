"""
中间层：隔离UI和底层模型调用实现；中间状态（session）管理
"""

import streamlit as st

def get_session_messages(session_id: int=None) -> list[tuple[str, str]]:
    """
    得到一个对话的所有消息，但是变成元组列表的形式便于解析。第一个元素是角色，第二个元素是消息的内容。
    如果session_id没有指定，则默认使用当前会话。
    """
    msg_lst = st.session_state.robot.memory.memories.get(session_id)
    if msg_lst is not None:
        return msg_lst['chain']
    else:
        return []

def create_response(question: str, session_id: int = None) -> str:
    """
    调用`Robot`类的`stream`方法，得到AI的回复。`stream`方法返回的是流式输出的`Iterator`对象，需要使用streamlit.st
    """
    resp = st.session_state.robot.stream(question, session_id)['output']
    st.session_state.robot.memory.save()
    return resp
    
def get_all_session_ids() -> list[tuple[int, str]]:
    """
    访问`Robot`类的`session_data`属性，得到所有会话的ID和名称的列表。
    """
    return st.session_state.robot.memory.memory_variables
    
    
def start_session() -> None:
    """
    创建一个新的会话ID，并使用`Robot.get_session()`方法创建或者获取会话对象。
    为了避免会话ID重复，我们取所有回答ID的最大值加1作为新的会话ID。
    """
    session_ids = get_all_session_ids()
    if session_ids:
        new_id = max(session_ids) + 1
    else:
        new_id = st.session_state.current_session_id + 1
    st.session_state.current_session_id = new_id
    
def continue_session(session_id: int) -> None:
    """
    将全局变量的session_id设置为指定的会话ID。
    此时，聊天记录显示、和产生模型回复等都会使用新设置的会话ID。
    """
    st.session_state.current_session_id = session_id
    
def delete_session(session_id: int) -> None:
    """
    删除指定的会话ID对应的会话对象。
    同时需要重置session_id，否则在`get_session_messages`中会调用`Robot.get_session()`方法，再创建这个ID的对话。
    为了简单，将会话ID重置为所有会话ID的最大值。
    """
    # del st.session_state.robot.memory[session_id]
    st.session_state.robot.memory.memories.pop(session_id)