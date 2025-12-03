# Technical Write-up: Marketing Research Agent

## Architecture and Tools
The Marketing Research Agent is a lightweight, scalable prototype designed to answer complex marketing queries.
- **Backend**: **FastAPI** serves the agent via a RESTful API (`/run-agent`).
- **Orchestration**: **LangGraph** manages the agent's state and workflow, enabling a structured "Graph RAG" approach.
- **Vector Database**: **ChromaDB** stores marketing knowledge using `sentence-transformers` (`all-MiniLM-L6-v2`) for efficient local semantic retrieval.
- **Knowledge Graph**: **NetworkX** models relationships between marketing concepts (e.g., "SEO" -> "Content Marketing"), allowing for query expansion.
- **LLM**: **Hugging Face Inference API** (using `HuggingFaceH4/zephyr-7b-beta`) generates the final insights.
- **Frontend**: A custom **HTML/CSS/JS Web App** provides a premium user interface.

## 1. Use of Graph RAG / Agentic RAG
This solution leverages **Graph RAG** to enhance standard retrieval. Instead of relying solely on vector similarity, the agent first consults a Knowledge Graph to "expand" the user's query.
- **Process**: When a user asks about "SEO", the agent identifies "SEO" in the Knowledge Graph and retrieves related neighbors like "Keyword Research" and "Content Marketing".
- **Benefit**: This improves **recall** by ensuring the vector search includes semantically related terms that might not be in the original query but are crucial for a comprehensive answer. It helps with complex reasoning by providing the LLM with a broader context of the domain, reducing "tunnel vision" in retrieval.

## 2. Knowledge Graph Integration
The solution integrates a Knowledge Graph (NetworkX) to represent structured domain knowledge.
- **Representation**: Nodes represent marketing concepts, and edges represent relationships (e.g., `is_part_of`, `improves`).
- **Example**: A query for "Digital Marketing" expands to "SEO", "PPC", and "Social Media". This ensures that a broad query retrieves specific, actionable details from the vector store, improving **response relevance**.
- **Future**: This graph could be stored in a graph database like Neo4j for larger scale, representing entities like "Ad Platforms", "User Intent", and "Creative Types".

## 3. Evaluation Strategy
To evaluate the agent's performance, I would employ a mix of automated and manual testing:
- **Relevance (Automated)**: Use **RAGAS** (RAG Assessment) framework to measure "Context Relevance" and "Answer Relevance".
- **Hallucination Rate (Automated)**: Use an LLM-as-a-judge to verify if the generated answer is supported by the retrieved context (Faithfulness).
- **F1 Score (Automated)**: For extraction tasks, compare extracted entities against a gold standard dataset.
- **Human Evaluation (Manual)**: Marketing experts review a sample of responses for tone, accuracy, and actionable value.

## 4. Pattern Recognition and Improvement Loop
The agent can adapt and improve over time through:
- **Feedback Loop**: A `/feedback` endpoint could collect user ratings. Negative feedback would trigger a "reflection" step to analyze retrieval failures.
- **Dynamic Graph Updates**: If users frequently ask about new terms (e.g., "TikTok Shop") not in the graph, the agent could use an LLM to identify this gap and propose adding a new node.
- **Memory**: Using LangGraph's checkpointing, the agent could remember user preferences (e.g., "always prefer professional tone") across sessions.

## Challenges Faced and Solutions
- **Cold Start Problem**: An empty graph is useless.
    - *Solution*: Pre-populated the NetworkX graph with a curated list of high-value marketing concepts to ensure immediate utility.
- **Query Ambiguity**: Short queries like "ads" are too vague.
    - *Solution*: Graph RAG expansion disambiguates this by pulling in connected nodes (Google Ads, Facebook Ads), providing richer context.
- **Latency**: Chaining multiple steps can be slow.
    - *Solution*: Used an in-memory graph (NetworkX) and a lightweight, local embedding model (`all-MiniLM-L6-v2`) to keep the prototype responsive.

