from app.graph import MarketingKnowledgeGraph

kg = MarketingKnowledgeGraph()


def test_seo_expands_to_neighbors():
    terms = kg.expand_query("How to improve SEO?")
    assert "SEO" in terms
    for neighbor in ["Keyword Research", "On-Page SEO", "Off-Page SEO", "Content Marketing"]:
        assert neighbor in terms


def test_matching_is_case_insensitive():
    assert "PPC" in kg.expand_query("tips for ppc campaigns")


def test_no_substring_false_positives():
    # "seo" inside "Seoul" must not trigger the SEO concept
    assert kg.expand_query("Best restaurants in Seoul") == []


def test_multi_word_concepts_and_new_edges():
    terms = kg.expand_query("Is email marketing good for lead generation?")
    assert {"Email Marketing", "Lead Generation", "Digital Marketing"} <= set(terms)


def test_results_are_deterministic():
    assert kg.expand_query("PPC and SEO") == sorted(kg.expand_query("PPC and SEO"))
