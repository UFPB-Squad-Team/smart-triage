import requests
from bs4 import BeautifulSoup
from typing import List
from src.smart_triage.ports.repository import TicketRepository

class WebScraperRepository(TicketRepository):
    """Adaptador que busca reviews do Trustpilot usando BeautifulSoup."""
    
    def __init__(self, url: str):
        self.url = url

    def load_raw_data(self, limit: int = 50) -> List[str]:
        print(f"🌍 Iniciando Web Scraping em: {self.url}")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7'
        }
        
        try:
            # Usamos requests.get e não re.get
            response = requests.get(self.url, headers=headers, timeout=10)
            response.raise_for_status() 
        except Exception as e:
            print(f"❌ Erro ao acessar o site: {e}")
            return []

        soup = BeautifulSoup(response.text, 'html.parser')
        reviews = []

        # No Trustpilot, o texto do review geralmente fica em um <p> 
        # com um atributo data-typography que define o estilo.
        elementos_texto = soup.find_all('p', {'data-service-review-text-typography': 'true'}) 
        
        if not elementos_texto:
            # Fallback caso a classe mude: tenta pegar pelo seletor de corpo de review
            elementos_texto = soup.select('p[class*="typography_body"]')

        for el in elementos_texto:
            texto = el.get_text(strip=True)
            if texto:
                reviews.append(texto)
                if len(reviews) >= limit:
                    break
                    
        print(f"✅ {len(reviews)} reviews extraídos com sucesso!")
        return reviews