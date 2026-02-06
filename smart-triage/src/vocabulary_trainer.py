import json
from collections import Counter
from typing import Dict, List, Set, Tuple

import pandas as pd
import spacy
from rich.console import Console

console = Console()


class LexiconTrainer:
    """Treina léxico de sentimentos baseado em estatística de reviews."""
    
    def __init__(self, data_path: str = "data/reviews.csv", min_occurrences: int = 5):
        self.data_path = data_path
        self.min_occurrences = min_occurrences
        self.nlp = None
        self.final_lexicon = {"positive": [], "negative": []}
    
    def train(self) -> Dict[str, List[str]]:
        console.print("[bold blue] Iniciando Treinamento do Léxico...[/bold blue]")
        
        try:
            df = self._load_and_prepare_data()
        except Exception as e:
            console.print(f"[red]Erro:[/red] {e}")
            return self.final_lexicon
        
        pos_corpus, neg_corpus = self._split_corpus_by_sentiment(df)
        console.print(f"📊 Corpus: {len(pos_corpus)} positivos vs {len(neg_corpus)} negativos.")
        
        self._load_spacy_model()
        
        with console.status("[yellow]Processando NLP (pode demorar 1 min)...[/yellow]"):
            pos_lemmas = self._extract_lemmas(pos_corpus)
            neg_lemmas = self._extract_lemmas(neg_corpus)
        
        self._analyze_and_classify_lemmas(pos_lemmas, neg_lemmas)
        self._save_lexicon()
        
        return self.final_lexicon
    
    def _load_and_prepare_data(self) -> pd.DataFrame:
        df = pd.read_csv(self.data_path)
        df = df.dropna(subset=['review_comment_message'])
        return df.head(5000)
    
    def _split_corpus_by_sentiment(self, df: pd.DataFrame) -> Tuple[List[str], List[str]]:
        pos_corpus = df[df['review_score'] >= 4]['review_comment_message'].tolist()
        neg_corpus = df[df['review_score'] <= 2]['review_comment_message'].tolist()
        return pos_corpus, neg_corpus
    
    def _load_spacy_model(self):
        try:
            self.nlp = spacy.load("pt_core_news_sm")
        except OSError:
            raise Exception("Modelo Spacy 'pt_core_news_sm' não encontrado.")
    
    def _extract_lemmas(self, texts: List[str]) -> List[str]:
        lemmas = []
        for doc in self.nlp.pipe(texts, batch_size=100):
            for token in doc:
                if self._is_relevant_token(token):
                    lemmas.append(token.lemma_.lower())
        return lemmas
    
    def _is_relevant_token(self, token) -> bool:
        return (
            token.pos_ in ['ADJ', 'VERB', 'ADV'] and 
            token.is_alpha and 
            not token.is_stop
        )
    
    def _analyze_and_classify_lemmas(self, pos_lemmas: List[str], neg_lemmas: List[str]):
        pos_counts = Counter(pos_lemmas)
        neg_counts = Counter(neg_lemmas)
        all_words = set(pos_counts.keys()) | set(neg_counts.keys())
        
        for word in all_words:
            count_p = pos_counts[word]
            count_n = neg_counts[word]
            total = count_p + count_n
            
            if total < self.min_occurrences:
                continue
            
            positivity_rate = count_p / total
            
            if positivity_rate > 0.70:
                self.final_lexicon["positive"].append(word)
            elif positivity_rate < 0.30:
                self.final_lexicon["negative"].append(word)
    
    def _save_lexicon(self):
        with open("data/trained_lexicon.json", "w", encoding="utf-8") as f:
            json.dump(self.final_lexicon, f, ensure_ascii=False, indent=4)
        
        console.print(f"[green]✔ Sucesso![/green] Léxico treinado.")
        console.print(f" Palavras Positivas: {len(self.final_lexicon['positive'])}")
        console.print(f" Palavras Negativas: {len(self.final_lexicon['negative'])}")
        console.print("arquivo salvo em: data/trained_lexicon.json")


def train_lexicon():
    trainer = LexiconTrainer()
    trainer.train()


if __name__ == "__main__":
    train_lexicon()