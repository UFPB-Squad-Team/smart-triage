import webbrowser
import os
from typing import List
from src.smart_triage.domain.triage_result import TriageOutput


class HtmlReporter:
    """Gera dashboard HTML com DataTables para análise."""
    
    def generate(self, results: List[TriageOutput], filename: str = "relatorio_triage.html"):
        rows_html = self._generate_table_rows(results)
        html_content = self._build_html_template(rows_html, len(results))
        
        self._save_html_file(filename, html_content)
        self._open_in_browser(filename)
    
    def _generate_table_rows(self, results: List[TriageOutput]) -> str:
        rows = []
        for res in results:
            color = self._get_urgency_color(res.urgency_level.value)
            regex_str = self._format_regex_data(res)
            
            row = f"""
            <tr>
                <td>{res.original_ticket.id}</td>
                <td>{res.original_ticket.text}</td>
                <td>{regex_str}</td>
                <td>{res.normalized_intent.value}</td>
                <td><span style="color:{color}; font-weight:bold">{res.urgency_level.value}</span></td>
            </tr>
            """
            rows.append(row)
        
        return "".join(rows)
    
    def _get_urgency_color(self, urgency: str) -> str:
        colors = {
            "ALTA": "red",
            "MEDIA": "orange",
            "BAIXA": "green"
        }
        return colors.get(urgency, "green")
    
    def _format_regex_data(self, result: TriageOutput) -> str:
        regex_parts = []
        
        if result.detected_cpf:
            regex_parts.append(f"CPF: {result.detected_cpf}")
        if result.detected_order_id:
            regex_parts.append(result.detected_order_id)
        if result.detected_email:
            regex_parts.append(result.detected_email)
        
        return "<br>".join(regex_parts) if regex_parts else "-"
    
    def _build_html_template(self, rows_html: str, total_results: int) -> str:
        return f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>Smart Triage Dashboard</title>
            <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/twitter-bootstrap/5.3.0/css/bootstrap.min.css">
            <link rel="stylesheet" href="https://cdn.datatables.net/1.13.6/css/dataTables.bootstrap5.min.css">
        </head>
        <body class="bg-light">
            <div class="container mt-5">
                <div class="card shadow">
                    <div class="card-header bg-primary text-white">
                        <h3>🚀 Smart Triage - Relatório de Inteligência</h3>
                        <small>Processados {total_results} tickets com NLP e Regex</small>
                    </div>
                    <div class="card-body">
                        <table id="triageTable" class="table table-striped" style="width:100%">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Review Original</th>
                                    <th>Dados Extraídos (Regex)</th>
                                    <th>Intenção (NLP)</th>
                                    <th>Urgência</th>
                                </tr>
                            </thead>
                            <tbody>
                                {rows_html}
                            </tbody>
                        </table>
                    </div>
                </div>
            </div>
            
            <script src="https://code.jquery.com/jquery-3.7.0.js"></script>
            <script src="https://cdn.datatables.net/1.13.6/js/jquery.dataTables.min.js"></script>
            <script src="https://cdn.datatables.net/1.13.6/js/dataTables.bootstrap5.min.js"></script>
            <script>
                $(document).ready(function() {{
                    $('#triageTable').DataTable({{
                        "pageLength": 10,
                        "language": {{ "url": "//cdn.datatables.net/plug-ins/1.13.6/i18n/pt-BR.json" }}
                    }});
                }});
            </script>
        </body>
        </html>
        """
    
    def _save_html_file(self, filename: str, content: str):
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
        print(f" relatório HTML gerado em: {os.path.abspath(filename)}")
    
    def _open_in_browser(self, filename: str):
        webbrowser.open('file://' + os.path.realpath(filename))