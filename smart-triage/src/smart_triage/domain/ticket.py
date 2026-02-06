from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class TicketInput:
    """Representa os dados de entrada de um ticket."""
    
    id: int
    text: str
    source: str = "TXT_FILE"
    created_at: datetime = field(default_factory=datetime.now)
    
    def __post_init__(self):
        if not self.text.strip():
            raise ValueError("Texto não pode ser vazio.")