from langgraph.graph import StateGraph
from langchain_groq import ChatGroq
from langchain_community.vectorstores import FAISS
from langchain_community.embeddings import HuggingFaceEmbeddings
from dotenv import load_dotenv

load_dotenv()

# Load embeddings + vectorstore
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

vectorstore = FAISS.load_local(
    "vectorstore",
    embeddings,
    allow_dangerous_deserialization=True
)

retriever = vectorstore.as_retriever()

llm = ChatGroq(model="llama-3.1-8b-instant")


# -------- STATE --------
from typing import TypedDict

class State(TypedDict):
    question: str
    intent: str
    context: str
    answer: str


# -------- NODES --------

def detect_intent(state):
    question = state.get("question", "")

    if not question:
        return {"intent": "general"}  # fallback

    if "policy" in question.lower() or "manual" in question.lower():
        return {"intent": "rag"}
    else:
        return {"intent": "general"}


def retrieve_docs(state):
    question = state["question"]

    docs = retriever.invoke(question)
    context = "\n\n".join([doc.page_content for doc in docs])

    return {
        "question": question,
        "context": context
    }


def generate_rag(state):
    prompt = f"""
    Answer using this context:
    {state.get('context', '')}

    Question: {state.get('question', '')}
    """

    response = llm.invoke(prompt)

    return {
        "answer": response.content
    }


def generate_general(state):
    response = llm.invoke(state.get("question", ""))

    return {
        "answer": response.content
    }


# -------- GRAPH --------

builder = StateGraph(State)

builder.add_node("intent", detect_intent)
builder.add_node("retrieve", retrieve_docs)
builder.add_node("rag", generate_rag)
builder.add_node("general", generate_general)

# Flow
builder.set_entry_point("intent")

builder.add_conditional_edges(
    "intent",
    lambda state: state["intent"],
    {
        "rag": "retrieve",
        "general": "general"
    }
)

builder.add_edge("retrieve", "rag")

builder.set_finish_point("rag")
builder.set_finish_point("general")

graph = builder.compile()


def run_agent(question):
    try:
        result = graph.invoke({"question": question})
        return result.get("answer", "No response generated")
    except Exception as e:
        print("ERROR:", e)
        return "Backend error occurred"