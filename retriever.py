from langchain_community.vectorstores import Milvus
from langchain_openai import OpenAIEmbeddings
import os
from langchain_community.document_loaders.pdf import PDFMinerLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

class Retriever(Milvus):
    # 父类中所有方法 子类都可以获得
    # 子类添加方法（扩充Milvus类功能）
    def add_file(self, filename):
        document = PDFMinerLoader(filename).load()
        splits = RecursiveCharacterTextSplitter(chunk_size=200, chunk_overlap=40).split_documents(document)
        self.add_documents(splits)  # 批量添加文档

    @classmethod
    def create_embedding(cls):
        embedding=OpenAIEmbeddings(
            model='embedding-3',
            api_key=os.environ['ZHIPUAI_API_KEY'],
            base_url="https://open.bigmodel.cn/api/paas/v4/",
            chunk_size=64)
        return embedding

    @classmethod
    def from_folder(cls, collection_name, folder_path=None):
        # 第1个参数, 当前类, cls()和调用类 __init__() 作用一样
        obj = cls(
            collection_name=collection_name,
            embedding_function=cls.create_embedding(),
            auto_id=True)

        if folder_path:
            files = [os.path.join(folder_path, f) 
                     for f in os.listdir(folder_path) if f.endswith('.pdf')]
            for f in files:
                obj.add_file(f)
        return obj  # 返回新创建当前类对象

    def __call__(self, query, k=2):
        return self.max_marginal_relevance_search(query, k=k)

if __name__ == '__main__':
    from dotenv import load_dotenv
    load_dotenv()

    # # 类方法(创建Milvus对象并添加外部Documents)
    # retriever = Retriever.from_folder('health_care','files/docs')

    # 查询检索
    retriever = Retriever(
        Retriever.create_embedding(),
        collection_name='health_care')

    # 查询
    tool = lambda query: retriever(query)

    docs = tool('如何治疗脑卒中疾病？')

    print(f'\n{"*" * 50}\n'.join([f'{doc.page_content}\n\nmeta:{doc.metadata}' for doc in docs]))