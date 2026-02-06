import re
from typing import List, Optional
from src.smart_triage.domain.triage_result import TriageOutput
from src.smart_triage.ports.text_processor import TextProcessor


class RegexEngine(TextProcessor):
    """Motor de extração de dados técnicos (voltagens, valores, medidas)."""
    
    # Padrões regex para diferentes tipos de dados
    PATTERNS = {
        "voltage": r'\b(?:110|127|220)\s?[vV](?:olts)?\b',
        "money": r'R\$\s?\d+(?:[.,]\d{2})?',
        "specs": r'\b\d+\s?(?:kg|g|cm|mm|m|ml|L|litros)\b',
        "dates": r'\d{1,2}/\d{1,2}(?:/\d{2,4})?'
    }
    
    # Emojis para cada tipo de dado
    EMOJIS = {
        "voltage": "⚡",
        "money": "💰", 
        "specs": "📏",
        "dates": "📅"
    }

    def process(self, triage: TriageOutput) -> TriageOutput:
        text = triage.original_ticket.text
        
        extracted_data = self._extract_all_data(text)
        
        if extracted_data:
            formatted_data = self._format_extracted_data(extracted_data)
            triage.detected_order_id = formatted_data
        
        return triage

    def _extract_all_data(self, text: str) -> dict:
        """Extrai todos os tipos de dados do texto."""
        return {
            data_type: self._extract_single_type(text, pattern)
            for data_type, pattern in self.PATTERNS.items()
        }

    def _extract_single_type(self, text: str, pattern: str) -> Optional[str]:
        """Extrai um único tipo de dado usando regex."""
        matches = re.findall(pattern, text, re.IGNORECASE)
        return matches[0] if matches else None

    def _format_extracted_data(self, extracted_data: dict) -> str:
        """Formata os dados extraídos para exibição."""
        formatted_parts = []
        
        for data_type, value in extracted_data.items():
            if value:
                emoji = self.EMOJIS.get(data_type, "")
                formatted_parts.append(f"{emoji} {value}")
        
        return " | ".join(formatted_parts) if formatted_parts else ""