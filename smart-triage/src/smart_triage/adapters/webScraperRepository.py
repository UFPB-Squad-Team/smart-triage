import requests
from bs4 import BeautifulSoup
from typing import List
import time
from src.smart_triage.ports.repository import TicketRepository

class WebScraperRepository(TicketRepository):
    """Adaptador que busca reviews do Trustpilot usando BeautifulSoup com suporte a paginação."""
    
    def __init__(self, url: str):
        # A URL base deve ser sem o parâmetro de página
        self.url = url

    def load_raw_data(self, limit: int = 50) -> List[str]:
        print(f"🌍 Iniciando Web Scraping em: {self.url}")
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36',
            'Accept-Language': 'pt-BR,pt;q=0.9,en-US;q=0.8,en;q=0.7'
        }
        
        all_reviews = []
        current_page = 1
        
        # Loop para percorrer as páginas até atingir o limite solicitado
        while len(all_reviews) < limit:
            # No Trustpilot a paginação é ?page=2, ?page=3, etc.
            paginated_url = f"{self.url}?page={current_page}"
            print(f"📄 Coletando página {current_page}...")
            
            try:
                response = requests.get(paginated_url, headers=headers, timeout=10)
                response.raise_for_status()
            except Exception as e:
                print(f"❌ Erro ao acessar a página {current_page}: {e}")
                break

            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Busca os textos dos reviews
            elementos_texto = soup.find_all('p', {'data-service-review-text-typography': 'true'})
            
            if not elementos_texto:
                print("🏁 Fim das páginas encontradas ou estrutura alterada.")
                break

            for el in elementos_texto:
                text = el.get_text().strip()
                if text and text not in all_reviews: # Evita duplicados
                    all_reviews.append(text)
                
                if len(all_reviews) >= limit:
                    break
            
            current_page += 1
            time.sleep(1) # Boas práticas: não sobrecarregar o servidor
            
        print(f"✅ {len(all_reviews)} reviews extraídos com sucesso!")
        return all_reviews[:limit]