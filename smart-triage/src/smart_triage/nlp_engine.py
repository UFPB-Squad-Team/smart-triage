import spacy

class SpacyAnalyzer:
    def __init__(self, model_name="pt_core_news_lg"):
        self.nlp = spacy.load(model_name)

    def analyze_text(self, text: str) -> dict:
        """
        Realiza a análise morfológica, sintática e extração de features do texto.
        """
        doc = self.nlp(text)
        return {
            "tokens": [t.text for t in doc],
            "lemmas": [t.lemma_ for t in doc],
            "pos": [t.pos_ for t in doc],
            "entities": [(e.text, e.label_) for e in doc.ents],
            "noun_chunks": [c.text for c in doc.noun_chunks],
            "sentences": [sent.text for sent in doc.sents], 
            "vector": doc.vector 
        }

analyzer = SpacyAnalyzer()