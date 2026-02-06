from dataclasses import dataclass, field
from typing import List, Optional
from enum import Enum

from src.smart_triage.domain.ticket import TicketInput


class UrgencyLevel(str, Enum):
    BAIXA = "BAIXA"
    MEDIA = "MEDIA"
    ALTA = "ALTA"


class Intent(str, Enum):
    DESCONHECIDO = "DESCONHECIDO"
    CANCELAMENTO = "CANCELAMENTO"
    SUPORTE = "SUPORTE"
    FINANCEIRO = "FINANCEIRO"
    ELOGIO = "ELOGIO"


@dataclass
class TriageOutput:
    """Resultado da análise de um ticket."""
    
    original_ticket: TicketInput
    
    # regex extraction results
    detected_cpf: Optional[str] = None
    detected_email: Optional[str] = None
    detected_order_id: Optional[str] = None
    
    # nlp analysis results
    detected_products: List[str] = field(default_factory=list)
    normalized_intent: Intent = Intent.DESCONHECIDO
    keywords_found: List[str] = field(default_factory=list)
    
    # business rules
    urgency_level: UrgencyLevel = UrgencyLevel.BAIXA
    
    def get_summary(self) -> str:
        return (
            f"Ticket #{self.original_ticket.id} | "
            f"Intenção: {self.normalized_intent.value} | "
            f"Urgência: {self.urgency_level.value}"
        )