from langchain_openai import ChatOpenAI
from langchain_huggingface.embeddings import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.messages import HumanMessage, SystemMessage
from langchain_classic.retrievers import EnsembleRetriever
from langchain_pinecone import PineconeRerank
from bm25_retriever.retriever import PersistentBM25Retriever
from models import State
from prompts import *
from dotenv import load_dotenv

load_dotenv()

llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

BM25_STORAGE_DIR = "bm25_storage"


def retriever_agent(state: State):
    user_input = state.get("rewritten_query")

    embedding = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vdb = Chroma(
        persist_directory="egyption_private_schools",
        embedding_function=embedding
    )

    # Dense retriever
    dense_retriever = vdb.as_retriever(search_kwargs={"k": 10})

    # Sparse BM25 retriever — loaded from the pre-built index on disk
    bm25_retriever = PersistentBM25Retriever.from_persist_dir(save_dir=BM25_STORAGE_DIR, k=10)

    # Hybrid: 60% dense, 40% BM25
    hybrid_retriever = EnsembleRetriever(
        retrievers=[dense_retriever, bm25_retriever],
        weights=[0.6, 0.4],
    )

    docs = hybrid_retriever.invoke(user_input)

    # Rerank with Pinecone Inference API
    reranker = PineconeRerank(model="bge-reranker-v2-m3", top_n=5)
    reranked_docs = reranker.compress_documents(docs, user_input)

    return {"context": reranked_docs}

def rewrite_qury(state: State):
    user_input = state.get("query")
    chat_history = state.get("chat_history")

    messages = [
        SystemMessage(content=REWRITE_PROMPT),
        HumanMessage(content=query_rewrite_extend(user_input, chat_history))
    ]

    response = llm.invoke(messages)
    rewritten_query = response.content.strip()
    return{
        "rewritten_query": rewritten_query
    }

def response_agent(state: State):
    user_input = state.get("rewritten_query")
    chat_history = state.get("chat_history")
    context = state.get("context")

    messages = [
        SystemMessage(content=SYSTEM_PROMPT),
        HumanMessage(content=system_prompt_extend(user_input, chat_history, context))
    ]

    response = llm.invoke(messages)
    final_response = response.content.strip()

    return {
        "response": final_response
    }