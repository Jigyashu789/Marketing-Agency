import re

import networkx as nx
from typing import List

class MarketingKnowledgeGraph:
    def __init__(self):
        self.graph = nx.Graph()
        self._build_graph()

    def _build_graph(self):
        # Add nodes
        concepts = [
            "Digital Marketing", "SEO", "PPC", "Content Marketing", 
            "Social Media Marketing", "Email Marketing", "Google Ads", 
            "Facebook Ads", "Copywriting", "Conversion Rate Optimization",
            "Brand Awareness", "Lead Generation", "Retargeting",
            "Influencer Marketing", "Affiliate Marketing", "Analytics",
            "Keyword Research", "On-Page SEO", "Off-Page SEO",
            "A/B Testing", "Landing Page", "Call to Action"
        ]
        self.graph.add_nodes_from(concepts)

        # Add edges (relationships)
        relationships = [
            ("Digital Marketing", "SEO"),
            ("Digital Marketing", "PPC"),
            ("Digital Marketing", "Content Marketing"),
            ("Digital Marketing", "Social Media Marketing"),
            ("SEO", "Keyword Research"),
            ("SEO", "On-Page SEO"),
            ("SEO", "Off-Page SEO"),
            ("SEO", "Content Marketing"),
            ("PPC", "Google Ads"),
            ("PPC", "Facebook Ads"),
            ("PPC", "Retargeting"),
            ("Content Marketing", "Copywriting"),
            ("Content Marketing", "Social Media Marketing"),
            ("Content Marketing", "Brand Awareness"),
            ("Social Media Marketing", "Influencer Marketing"),
            ("Social Media Marketing", "Facebook Ads"),
            ("Conversion Rate Optimization", "A/B Testing"),
            ("Conversion Rate Optimization", "Landing Page"),
            ("Conversion Rate Optimization", "Call to Action"),
            ("Google Ads", "Keyword Research"),
            ("Digital Marketing", "Email Marketing"),
            ("Email Marketing", "Lead Generation"),
            ("Digital Marketing", "Affiliate Marketing"),
            ("Analytics", "A/B Testing"),
            ("Analytics", "Conversion Rate Optimization"),
            ("Landing Page", "Lead Generation"),
        ]
        self.graph.add_edges_from(relationships)

    def expand_query(self, query: str, depth: int = 1) -> List[str]:
        """
        Expand the query by finding related concepts in the graph.
        Simple implementation: look for exact matches of graph nodes in the query
        and return their neighbors.
        """
        related_terms = set()

        # Find concepts mentioned in the query as whole words/phrases,
        # so "SEO" doesn't match inside unrelated words.
        found_nodes = [
            node for node in self.graph.nodes()
            if re.search(rf"(?<!\w){re.escape(node)}(?!\w)", query, flags=re.IGNORECASE)
        ]
        
        # Get neighbors
        for node in found_nodes:
            # Add the node itself
            related_terms.add(node)
            # Add neighbors
            neighbors = list(self.graph.neighbors(node))
            related_terms.update(neighbors)
            
        return sorted(related_terms)

if __name__ == "__main__":
    kg = MarketingKnowledgeGraph()
    print(kg.expand_query("How to improve SEO for my website?"))
