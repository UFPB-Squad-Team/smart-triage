from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List

class TicketRepository(ABC):
    
    @abstractmethod
    def load_raw_data(self, limit: int = 50) -> List[str]: # <--- Adicionei o limit aqui
        """
        Retorna uma lista de strings.
        Aceita um limite para evitar sobrecarga em testes.
        """
        pass