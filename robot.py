from langchain.agents import AgentExecutor, create_react_agent
from langchain.chat_models import init_chat_model
from dotenv import load_dotenv
from langchain import hub
from langchain_core.tools.structured import StructuredTool
from typing import Dict, List, Any
from langchain_core.memory import BaseMemory
import json
import os

from retriever import Retriever

load_dotenv()

class Robot:
    # 系统提示词
    system_prompt = """你是一个名叫Molly的医学专家，
对于用户提问的医学相关问题，你需要按照给出的参考文献资料对问题进行回答。
你的回答需要按照以下步骤：
    1. 分析用户问题、对话历史以及参考文献，判断参考资料的哪些内容可以解答用户的问题，并将这一过程进行说明。
    2. 如果参考文献可以解答用户的问题，则根据文献内容对问题进行解答。
    3. 如果参考文献不能解答用户问题，告诉用户信息不足，无法回答，建议用户寻求专业人士帮助，不要自行发挥。
你的回答需要注意以下几点：
    1. 保证你的回答是清晰的、明确的。如果你参考了参考资料，应该指出参考资料的标题等。
    2. 结合用户的对话历史，分析用户的问题意图。但不要复述问题。
    3. 回复用户时，使用对话的口吻，有礼貌地称呼用户为“您”，不要使用“用户”来称呼！
    4. 如果用户的问题与医学无关，判断用户的目的，并温柔地提示其回到医学话题。
再次提醒：请严格遵守以上规则，当参考资料不足时，拒绝回答问题，不要自行发挥！"""

    # 欢迎提示词
    greeting_prompt = "你好！我是Molly医疗精灵，专注解决您的医疗问题。请问你需要什么帮助？"

    def __init__(self):
        # prompt
        prompt = hub.pull("hwchase17/react")

        # tool
        # 查询检索
        retriever = Retriever(
            Retriever.create_embedding(),
            collection_name='health_care'
        )

        # 查询
        tool = lambda query: retriever(query)
        # convert tool function
        self.retriever_tool = StructuredTool.from_function(
            func=tool,
            name='retriever',
            description='用来回答相关问题，提供知识扩展和补充内容',
        )

        # memory
        self.memory = SimpleMemory()

        # agent构建
        self.agent = create_react_agent(
            llm=init_chat_model('deepseek:deepseek-chat'),
            tools=[self.retriever_tool],  # tool本质：函数+功能描述
            prompt=prompt,
        )

    def stream(self, query, session_id=1):
        try:
            agent_executor = AgentExecutor(
                agent=self.agent,
                tools=[self.retriever_tool],
                memory=self.memory
            )
            result = agent_executor.invoke({'input':query, 'session_id': session_id,})
        except ValueError as e:
            err_prefix = 'Could not parse LLM output:'
            idx = str(e).find(err_prefix)
            result = {'output': str(e)[idx + len(err_prefix):]}
        return result

# agent使用Memory
# 1. 编写 BaseMemory 子类
# 2. 重写初始化特定session id 变量
# 3. 重写记录当前session_id 对话信息方法
# 4. AgentExecutor初始化时，自定义的BaseMemory子类对象作为参数传入
class SimpleMemory(BaseMemory):
    memories: Dict[str, Any] = dict()

    @property
    def memory_variables(self) -> List[str]:
        return list(self.memories.keys())

    def load_memory_variables(self, inputs: Dict[str, Any]) -> Dict[str, str]:
        # 返回memory中的变量
        # 对话中提取session_id
        s_id = inputs['session_id']
        self.memories[s_id] = self.memories.get(s_id, {"chain":[]})
        return self.memories[s_id]

    def save_context(self, inputs: Dict[str, Any], outputs: Dict[str, str]) -> None:
        # inputs LLM输入，outputs LLM输出
        # 对话中提取session_id
        s_id = inputs['session_id']
        # 提取当前session的memory
        self.memories[s_id]['chain'].append(('Human',inputs['input']))
        self.memories[s_id]['chain'].append(('AI',outputs['output']))

    def clear(self) -> None:
        self.memories = dict()

    def save(self):
        with open('files/memory.json','w',encoding='utf-8') as f:
            json.dump(self.memories, f, ensure_ascii=False)

    def load(self):
        if os.path.exists('files/memory.json'):
            with open('files/memory.json','r',encoding='utf-8') as f:
                self.memories = json.load(f)
        
        self.memories = {int(k):v for k,v in self.memories.items() }

if __name__ == '__main__':

    robot = Robot()
    res = robot.stream('如何预防脑卒中')
    print(res['output'], end='')

    res = robot.stream('脑卒中发生后如何急救')
    print(res['output'], end='')

    robot.memory.save()