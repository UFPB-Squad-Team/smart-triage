from rich.console import Console
from rich.panel import Panel

from src.smart_triage.domain.ticket import TicketInput
from src.smart_triage.domain.triage_result import TriageOutput
from src.smart_triage.adapters.file_repository import FileRepository
from src.smart_triage.adapters.regex_engine import RegexEngine
from src.smart_triage.adapters.spacy_engine import SpacyEngine
from src.smart_triage.adapters.html_reporter import HtmlReporter
from src.smart_triage.adapters.webScraperRepository import WebScraperRepository

console = Console()


class SmartTriagePipeline:
    """Pipeline principal do sistema Smart Triage."""
    
    def __init__(self, target_url: str, limit: int = 500):
        self.target_url = target_url
        self.limit = limit
        self.results = []
    
    def run(self):
        self._print_header()
        
        repo = WebScraperRepository(url=self.target_url)
        raw_data = repo.load_raw_data(limit=self.limit)
        
        if not raw_data:
            console.print("[red]Nenhum dado para processar.[/red]")
            return
        
        self._process_tickets(raw_data)
        self._generate_report()
    
    def _print_header(self):
        console.print(Panel("[bold blue]🚀 Sistema Smart Triage[/bold blue]"))
        console.print(f"📊 Limite de processamento: {self.limit} tickets\n")
    
    def _process_tickets(self, raw_data):
        regex_bot = RegexEngine()
        spacy_bot = SpacyEngine()
        
        with console.status(f"[bold green]Processando {len(raw_data)} tickets...[/bold green]"):
            for i, text in enumerate(raw_data):
                triage_result = self._process_single_ticket(i, text, regex_bot, spacy_bot)
                self.results.append(triage_result)
        
        console.print(f"[green]✔[/green] Processamento concluído!")
    
    def _process_single_ticket(self, index: int, text: str, regex_bot, spacy_bot) -> TriageOutput:
        ticket = TicketInput(id=index + 1, text=text)
        triage_result = TriageOutput(original_ticket=ticket)
        
        triage_result = regex_bot.process(triage_result)
        triage_result = spacy_bot.process(triage_result)
        
        return triage_result
    
    def _generate_report(self):
        console.print("[yellow]Gerando Dashboard Interativo...[/yellow]")
        
        reporter = HtmlReporter()
        reporter.generate(self.results)


def main():
    URL_ALVO = "https://br.trustpilot.com/review/www.samsung.com.br"
    PROCESSING_LIMIT = 30
    
    pipeline = SmartTriagePipeline(target_url=URL_ALVO, limit=PROCESSING_LIMIT)
    pipeline.run()


if __name__ == "__main__":
    main()