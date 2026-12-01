from typing import TypedDict, List, Annotated
import operator
from langgraph.graph import StateGraph, END
from huggingface_hub import InferenceClient
from dotenv import load_dotenv
import os

from app.graph import MarketingKnowledgeGraph
from app.rag import MarketingRAG

load_dotenv()

# Define State
class AgentState(TypedDict):
    query: str
    expanded_terms: List[str]
    documents: List[str]
    answer: str

# Initialize components. The vector store (which loads an embedding model)
# is created on first use, so importing this module stays fast and testable.
kg = MarketingKnowledgeGraph()
_rag = None


def get_rag() -> MarketingRAG:
    global _rag
    if _rag is None:
        _rag = MarketingRAG()
        _rag.ingest_mock_data()
    return _rag

# Initialize LLM
hf_token = os.getenv("HF_API_KEY")
model_id = os.getenv("HF_MODEL", "HuggingFaceH4/zephyr-7b-beta")
if hf_token:
    # Use Hugging Face Inference API
    client = InferenceClient(token=hf_token)
else:
    print("WARNING: HF_API_KEY not found. Using a dummy LLM for demonstration.")
    client = None

def update_api_key(new_key: str):
    global client, hf_token
    hf_token = new_key
    client = InferenceClient(token=hf_token)
    print("Updated HF API Key. Client re-initialized.")

def expand_query_node(state: AgentState):
    query = state["query"]
    print(f"--- Expanding Query: {query} ---")
    expanded = kg.expand_query(query)
    print(f"Expanded terms: {expanded}")
    return {"expanded_terms": expanded}

def retrieve_node(state: AgentState):
    query = state["query"]
    expanded = state["expanded_terms"]
    print("--- Retrieving Documents ---")
    docs = get_rag().search(query, expanded)
    doc_contents = [doc.page_content for doc in docs]
    return {"documents": doc_contents}

def generate_node(state: AgentState):
    query = state["query"]
    docs = state["documents"]
    print("--- Generating Answer ---")
    
    context = "\n\n".join(docs)
    
    if client:
        try:
            # Ensure query ends with a question mark to prevent completion behavior
            safe_query = query.strip()
            if not safe_query.endswith("?"):
                safe_query += "?"

            messages = [
                {"role": "system", "content": "You are a Marketing Research Assistant. Answer the user's question clearly and concisely based ONLY on the provided context. Do not hallucinate. If the answer is not in the context, say so."},
                {"role": "user", "content": f"Context:\n{context}\n\nTask: Please answer the following question based on the context above.\nUser Query: {safe_query}\n\nAnswer:"}
            ]
            response = client.chat_completion(
                messages, 
                model=model_id, 
                max_tokens=500,
                temperature=0.3
            )
            answer = response.choices[0].message.content
        except Exception as e:
            answer = f"Error calling Hugging Face API: {str(e)}"
    else:
        # Dummy response
        answer = (
            "This is a simulated response (no HF_API_KEY set). Add your Hugging Face key "
            "in Settings or .env to get real answers. Retrieved context:\n\n" + context
        )
        
    return {"answer": answer}

# Build Graph
workflow = StateGraph(AgentState)

workflow.add_node("expand_query", expand_query_node)
workflow.add_node("retrieve", retrieve_node)
workflow.add_node("generate", generate_node)

workflow.set_entry_point("expand_query")
workflow.add_edge("expand_query", "retrieve")
workflow.add_edge("retrieve", "generate")
workflow.add_edge("generate", END)

app_agent = workflow.compile()

def run_agent(query: str):
    inputs = {"query": query, "expanded_terms": [], "documents": [], "answer": ""}
    result = app_agent.invoke(inputs)
    return result
