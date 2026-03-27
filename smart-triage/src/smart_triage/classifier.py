import joblib
import numpy as np
from transformers import pipeline

from smart_triage.nlp_engine import analyzer

class SmartClassifierProduction:
    def __init__(self, model_path: str, encoder_path: str):
        # 1. Inicia o Transformer para Sentimento
        self.sentiment_pipe = pipeline(
            "sentiment-analysis", 
            model="nlptown/bert-base-multilingual-uncased-sentiment",
            top_k=None 
        )
        
        # 2. Carrega o modelo treinado e o encoder baseados nos caminhos dinâmicos
        self.router = joblib.load(model_path)
        self.label_encoder = joblib.load(encoder_path)

    def predict(self, text: str):
        """
        Recebe um texto e retorna a tupla (Sentimento, Departamento, Scores).
        """
        # --- Lógica de Sentimento (Transformer) ---
        resultados = self.sentiment_pipe(text[:512])[0]
        scores = {"CRÍTICO": 0.0, "NEUTRO": 0.0, "POSITIVO": 0.0}
        
        for item in resultados:
            stars = int(item['label'].split()[0])
            prob = item['score']
            if stars <= 2: 
                scores["CRÍTICO"] += prob
            elif stars == 3: 
                scores["NEUTRO"] += prob
            else: 
                scores["POSITIVO"] += prob
        
        sentimento_final = max(scores, key=scores.get)

        # --- Lógica de Roteamento de Departamento (Embeddings + Regressão Logística) ---
        vec = analyzer.nlp(text).vector.reshape(1, -1)
        depto_enc = self.router.predict(vec)
        depto_final = self.label_encoder.inverse_transform(depto_enc)[0]

        return sentimento_final, depto_final, scores