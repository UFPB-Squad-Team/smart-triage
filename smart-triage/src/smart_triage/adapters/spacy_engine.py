import spacy
from src.smart_triage.domain.triage_result import TriageOutput, Intent, UrgencyLevel
from src.smart_triage.ports.text_processor import TextProcessor


class SpacyEngine(TextProcessor):
    def __init__(self):
        self.nlp = self._load_spacy_model()
        self.positive_roots = self._get_positive_words()
        self.negative_roots = self._get_negative_words()
        self.finance_context = self._get_finance_words()
        self.logistics_context = self._get_logistics_words()

    def process(self, triage: TriageOutput) -> TriageOutput:
        text_lower = triage.original_ticket.text.lower()
        doc = self.nlp(text_lower)
        
        # Extrai informações do texto
        self._extract_subject(triage, doc)
        
        # Analisa sentimento e tópicos
        sentiment_result = self._analyze_sentiment_and_topics(doc)
        
        # Aplica regras de negócio
        triage = self._apply_business_rules(triage, sentiment_result, text_lower)
        
        return triage

    def _load_spacy_model(self):
        try:
            return spacy.load("pt_core_news_sm")
        except OSError:
            raise Exception("Modelo Spacy 'pt_core_news_sm' não encontrado.")

    def _get_positive_words(self):
        return {
            "bom", "boa", "otimo", "ótimo", "otima", "ótima", "excelente", 
            "maravilhoso", "perfeito", "lindo", "bonito", "amei", "amar", "adorar", "gostar",
            "rapido", "rápido", "eficiente", "confiável", "seguro", "feliz", "satisfeito",
            "pontual", "top", "joia", "recomendo", "indico", "parabens", "parabéns",
            "chegou", "antes", "prazo", "agilidade", "correto", "certo"
        }

    def _get_negative_words(self):
        return {
            "ruim", "péssimo", "pessimo", "horrível", "horrivel", "lixo", "droga",
            "quebrado", "defeito", "falha", "estragado", "errado", "falso", "inferior",
            "demora", "atraso", "atrasado", "nunca", "jamais", "nao", "não",
            "triste", "decepcionado", "insatisfeito", "chateado", "problema",
            "faltou", "faltar", "sumiu", "extraviado", "roubado", "travando",
            "mentiroso", "mentira", "raiva", "fria", "bobo", "enrolar", "lixão"
        }

    def _get_finance_words(self):
        return {"dinheiro", "valor", "preço", "reembolso", "estorno", "pix", 
                "cartao", "cartão", "paguei", "cobrança", "fatura"}

    def _get_logistics_words(self):
        return {"entrega", "correio", "transportadora", "chegar", "receber", 
                "envio", "rastreio", "carteiro", "motoboy"}

    def _extract_subject(self, triage: TriageOutput, doc):
        detected_subject = self._find_main_subject(doc)
        if detected_subject and detected_subject not in triage.detected_products:
            triage.detected_products.append(f"Assunto: {detected_subject.upper()}")

    def _find_main_subject(self, doc) -> str:
        candidates = []
        for token in doc:
            if self._is_valid_subject_token(token):
                if token.dep_ == "nsubj":
                    return token.text
                elif token.dep_ == "obj":
                    return token.text
                candidates.append(token.text)
        
        return candidates[0] if candidates else None

    def _is_valid_subject_token(self, token) -> bool:
        generic_words = {"dia", "hoje", "vez", "compra", "produto"}
        return (
            token.pos_ in ["NOUN", "PROPN"] and 
            token.text not in generic_words
        )

    def _analyze_sentiment_and_topics(self, doc):
        sentiment_score = 0
        topic_finance = 0
        topic_logistics = 0
        found_reasons = []

        for token in doc:
            sentiment_value = self._get_token_sentiment(token)
            
            if sentiment_value != 0:
                sentiment_value, reason = self._apply_negation(token, sentiment_value)
                found_reasons.append(reason)
                sentiment_score += sentiment_value

            # Conta ocorrências de tópicos
            topic_finance += self._count_topic_occurrence(token, self.finance_context)
            topic_logistics += self._count_topic_occurrence(token, self.logistics_context)

        return {
            "sentiment_score": sentiment_score,
            "topic_finance": topic_finance,
            "topic_logistics": topic_logistics,
            "keywords": found_reasons[:5]
        }

    def _get_token_sentiment(self, token) -> int:
        word = token.text
        lemma = token.lemma_
        
        if word in self.positive_roots or lemma in self.positive_roots:
            return 1
        elif word in self.negative_roots or lemma in self.negative_roots:
            return -1
        return 0

    def _apply_negation(self, token, sentiment_value):
        if self._is_negated(token):
            return -sentiment_value, f"[INV] {token.text}"
        return sentiment_value, token.text

    def _count_topic_occurrence(self, token, topic_words) -> int:
        return 1 if token.text in topic_words or token.lemma_ in topic_words else 0

    def _is_negated(self, token) -> bool:
        negation_words = {"não", "nao", "nem", "nunca"}
        
        for child in token.children:
            if child.dep_ == "neg" or child.text in negation_words:
                return True
        
        return token.head.dep_ == "neg"

    def _apply_business_rules(self, triage: TriageOutput, 
                               sentiment_result: dict, text_lower: str) -> TriageOutput:
        
        triage.keywords_found = sentiment_result["keywords"]
        
        if sentiment_result["sentiment_score"] <= -1:
            self._apply_negative_sentiment_rules(triage, sentiment_result, text_lower)
            return triage

        trust_words = {"recomendo", "confiável", "confiança", "ótimo", "excelente", "parabéns", "perfeito"}
        if any(word in text_lower for word in trust_words):
            self._apply_positive_sentiment_rules(triage)
            return triage

        if sentiment_result["sentiment_score"] > 0:
            self._apply_positive_sentiment_rules(triage)
        elif sentiment_result["sentiment_score"] < 0:
            self._apply_negative_sentiment_rules(triage, sentiment_result, text_lower)
        else:
            self._apply_neutral_sentiment_rules(triage, text_lower)
        
        return triage
    
    def _apply_positive_sentiment_rules(self, triage: TriageOutput):
        triage.normalized_intent = Intent.ELOGIO
        triage.urgency_level = UrgencyLevel.BAIXA

    def _apply_negative_sentiment_rules(self, triage: TriageOutput, 
                                       sentiment_result: dict, text_lower: str):
        self._determine_intent_for_negative(triage, sentiment_result)
        
        triage.urgency_level = UrgencyLevel.MEDIA
        if self._is_high_urgency(sentiment_result, text_lower):
            triage.urgency_level = UrgencyLevel.ALTA
            if self._is_cancellation_intent(text_lower):
                triage.normalized_intent = Intent.CANCELAMENTO

    def _determine_intent_for_negative(self, triage: TriageOutput, sentiment_result: dict):
        if sentiment_result["topic_finance"] > 0:
            triage.normalized_intent = Intent.FINANCEIRO
        elif sentiment_result["topic_logistics"] > 0:
            triage.normalized_intent = Intent.SUPORTE
        else:
            triage.normalized_intent = Intent.SUPORTE

    def _is_high_urgency(self, sentiment_result: dict, text_lower: str) -> bool:
        high_urgency_keywords = {"dinheiro", "reembolso"}
        return (
            sentiment_result["sentiment_score"] <= -2 or
            any(keyword in text_lower for keyword in high_urgency_keywords)
        )

    def _is_cancellation_intent(self, text_lower: str) -> bool:
        cancellation_keywords = {"cancelar", "reembolso"}
        return any(keyword in text_lower for keyword in cancellation_keywords)

    def _apply_neutral_sentiment_rules(self, triage: TriageOutput, text_lower: str):
        if "não" in text_lower or "nao" in text_lower:
            triage.normalized_intent = Intent.SUPORTE
            triage.urgency_level = UrgencyLevel.MEDIA
            triage.keywords_found.append("(Inferido por Negação)")
        
        elif "ok" in text_lower or "bom" in text_lower:
            triage.normalized_intent = Intent.ELOGIO
            triage.urgency_level = UrgencyLevel.BAIXA
        
        else:
            triage.normalized_intent = Intent.DESCONHECIDO
            triage.urgency_level = UrgencyLevel.BAIXA