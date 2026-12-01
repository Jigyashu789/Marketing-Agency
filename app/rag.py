from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_huggingface import HuggingFaceEmbeddings


class MarketingRAG:
    def __init__(self):
        # Initialize embeddings
        # Using a local model to ensure it works without API keys for the vector part
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        
        # Initialize Chroma
        self.vector_store = Chroma(
            collection_name="marketing_knowledge",
            embedding_function=self.embeddings,
            persist_directory="./chroma_db"
        )

    def ingest_mock_data(self):
        """
        Ingest some mock marketing blog posts/data.
        """
        mock_data = [
            {
                "text": "To improve SEO, focus on high-quality content, keyword research, and backlink building. On-page SEO involves optimizing title tags and meta descriptions.",
                "source": "SEO Guide 2024"
            },
            {
                "text": "PPC campaigns on Google Ads require careful keyword selection and negative keywords to avoid wasted spend. Quality Score is crucial.",
                "source": "PPC Mastery"
            },
            {
                "text": "Content marketing is about providing value to the audience. It builds brand awareness and trust. Consistency is key.",
                "source": "Content Strategy Blog"
            },
            {
                "text": "Social media marketing helps in engaging with the audience directly. Influencer marketing is a subset where you leverage popular figures.",
                "source": "Social Media Trends"
            },
            {
                "text": "Email marketing has the highest ROI. Segmentation and personalization are the most effective strategies for email campaigns.",
                "source": "Email Marketing 101"
            },
             {
                "text": "Conversion Rate Optimization (CRO) involves A/B testing landing pages to see which version performs better. Clear Call to Action (CTA) is needed.",
                "source": "CRO Handbook"
            }
        ]
        
        documents = [
            Document(page_content=item["text"], metadata={"source": item["source"]})
            for item in mock_data
        ]
        # Stable IDs make ingestion an upsert: restarting the server no longer
        # appends another copy of every document to the persistent store.
        ids = [f"mock-{i}" for i in range(len(documents))]

        self.vector_store.add_documents(documents, ids=ids)
        print(f"Mock data ingested ({len(documents)} documents).")

    def search(self, query: str, related_terms: list[str] = None, k: int = 3):
        """
        Search for documents. If related_terms are provided, append them to the query 
        or search for them separately.
        """
        search_query = query
        if related_terms:
            # Simple expansion: append terms to query
            search_query += " " + " ".join(related_terms)
            
        print(f"Searching with query: {search_query}")
        docs = self.vector_store.similarity_search(search_query, k=k)
        return docs

if __name__ == "__main__":
    rag = MarketingRAG()
    rag.ingest_mock_data()
    results = rag.search("SEO tips")
    for doc in results:
        print(doc.page_content)
