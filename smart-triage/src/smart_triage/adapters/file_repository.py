from pathlib import Path
from typing import List
import pandas as pd
from src.smart_triage.ports.repository import TicketRepository

class FileRepository(TicketRepository):
    def __init__(self, file_path: str = "data/reviews.csv"):
        self.file_path = Path(file_path)

    def load_raw_data(self, limit: int = 50) -> List[str]:
        if not self._file_exists():
            return []
        
        try:
            df = self._read_csv()
            df_filtered = self._filter_valid_reviews(df)
            texts = self._extract_review_texts(df_filtered)
            return texts[:limit]
        except Exception as e:
            print(f" Erro ao ler CSV: {e}")
            return []

    def _file_exists(self) -> bool:
        if not self.file_path.exists():
            print(f" Arquivo não encontrado: {self.file_path.absolute()}")
            print("Dica: Baixe o dataset e salve como 'data/reviews.csv'")
            return False
        return True

    def _read_csv(self) -> pd.DataFrame:
        print(f" Lendo dataset: {self.file_path.name}...")
        return pd.read_csv(self.file_path)

    def _filter_valid_reviews(self, df: pd.DataFrame) -> pd.DataFrame:
        # Remove linhas com NaN
        df = df.dropna(subset=['review_comment_message'])
        
        # Remove strings vazias ou só com espaços
        mask = df['review_comment_message'].str.strip().astype(bool)
        df_filtered = df[mask].copy()
        
        removed_count = len(df) - len(df_filtered)
        if removed_count > 0:
            print(f" Removidos {removed_count} reviews vazios/em branco")
        
        return df_filtered

    def _extract_review_texts(self, df: pd.DataFrame) -> List[str]:
        texts = df['review_comment_message'].astype(str).tolist()
        print(f" {len(texts)} reviews válidos encontrados.")
        return texts