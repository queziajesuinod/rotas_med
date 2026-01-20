"""Integracao entre VRP Solver e LLM para analise de rotas otimizadas."""

import json
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, asdict
from enum import Enum

from openai import OpenAI

from rotas_med.models import Location, Route
from rotas_med.utils import logger


class ReportType(Enum):
    """Tipos de relatorios disponiveis."""
    EXECUTIVE_SUMMARY = "executive_summary"
    DETAILED_ANALYSIS = "detailed_analysis"
    DRIVER_INSTRUCTIONS = "driver_instructions"
    OPTIMIZATION_INSIGHTS = "optimization_insights"
    PERFORMANCE_METRICS = "performance_metrics"
    RECOMMENDATIONS = "recommendations"
    FULL_REPORT = "full_report"


class ReportFormat(Enum):
    """Formatos de saida disponiveis."""
    MARKDOWN = "markdown"
    HTML = "html"
    PDF = "pdf"
    JSON = "json"
    TEXT = "text"


@dataclass
class RouteAnalysisData:
    """Dados para analise de rotas."""
    total_routes: int
    total_deliveries: int
    total_distance: float
    total_time: float
    average_distance_per_route: float
    average_deliveries_per_route: float
    efficiency: float
    vehicle_utilization: Dict[int, float]
    route_details: List[Dict]
    improvement_percentage: Optional[float] = None
    comparison_data: Optional[Dict] = None


class VRPLLMIntegration:
    """Integracao VRP Solver com LLM para analise de rotas."""
    
    def __init__(self, model: str = "gpt-4.1-mini"):
        """Inicializar integracao com LLM.
        
        Args:
            model: Modelo LLM a usar (padrao: gpt-4.1-mini)
        """
        self.client = OpenAI()
        self.model = model
        logger.info(f"VRP LLM Integration inicializado com modelo: {model}")
    
    def generate_report(
        self,
        locations: List[Location],
        routes: List[Route],
        report_type: ReportType = ReportType.FULL_REPORT,
        report_format: ReportFormat = ReportFormat.MARKDOWN,
        stats: Optional[Dict] = None,
        routes_before: Optional[List[Route]] = None,
    ) -> str:
        """Gerar relatorio de analise de rotas com LLM.
        
        Args:
            locations: Lista de localizacoes
            routes: Lista de rotas otimizadas
            report_type: Tipo de relatorio
            report_format: Formato de saida
            stats: Estatisticas da otimizacao
            routes_before: Rotas antes da otimizacao (para comparacao)
        
        Returns:
            Relatorio gerado pelo LLM
        """
        logger.info(f"Gerando relatorio {report_type.value} em formato {report_format.value}")
        
        # Preparar dados para analise
        analysis_data = self._prepare_analysis_data(
            locations, routes, stats, routes_before
        )
        
        # Gerar prompt baseado no tipo de relatorio
        prompt = self._generate_prompt(
            analysis_data, report_type, report_format
        )
        
        # Chamar LLM
        report = self._call_llm(prompt)
        
        logger.info("Relatorio gerado com sucesso")
        return report
    
    def generate_executive_summary(
        self,
        locations: List[Location],
        routes: List[Route],
        stats: Optional[Dict] = None,
    ) -> str:
        """Gerar resumo executivo das rotas.
        
        Args:
            locations: Lista de localizacoes
            routes: Lista de rotas
            stats: Estatisticas
        
        Returns:
            Resumo executivo
        """
        return self.generate_report(
            locations, routes,
            report_type=ReportType.EXECUTIVE_SUMMARY,
            report_format=ReportFormat.MARKDOWN,
            stats=stats,
        )
    
    def generate_driver_instructions(
        self,
        locations: List[Location],
        routes: List[Route],
    ) -> Dict[int, str]:
        """Gerar instrucoes para motoristas.
        
        Args:
            locations: Lista de localizacoes
            routes: Lista de rotas
        
        Returns:
            Dicionario com instrucoes por rota
        """
        logger.info("Gerando instrucoes para motoristas")
        
        instructions = {}
        
        for route in routes:
            # Preparar dados da rota
            route_locations = [loc for loc in locations if loc.id in route.location_ids]
            
            prompt = f"""
            Voce e um assistente de logistica. Gere instrucoes claras e concisas para o motorista 
            seguir a rota abaixo. Inclua:
            1. Ordem de paradas
            2. Informacoes de cada localizacao (nome, prioridade)
            3. Dicas de eficiencia
            4. Informacoes de seguranca
            
            Rota {route.id}:
            - Distancia total: {route.total_distance:.2f} km
            - Tempo estimado: {route.total_time:.0f} minutos
            - Numero de entregas: {route.get_number_of_deliveries()}
            
            Paradas (em ordem):
            """
            
            for idx, location_id in enumerate(route.location_ids, 1):
                location = next((loc for loc in locations if loc.id == location_id), None)
                if location:
                    prompt += f"\n{idx}. {location.name} (Prioridade: {location.priority})"
            
            prompt += "\n\nGere instrucoes em portugues, de forma clara e profissional."
            
            instructions_text = self._call_llm(prompt)
            instructions[route.id] = instructions_text
        
        return instructions
    
    def generate_optimization_insights(
        self,
        locations: List[Location],
        routes: List[Route],
        stats: Dict,
        routes_before: Optional[List[Route]] = None,
    ) -> str:
        """Gerar insights sobre a otimizacao.
        
        Args:
            locations: Lista de localizacoes
            routes: Rotas otimizadas
            stats: Estatisticas
            routes_before: Rotas antes (para comparacao)
        
        Returns:
            Insights de otimizacao
        """
        return self.generate_report(
            locations, routes,
            report_type=ReportType.OPTIMIZATION_INSIGHTS,
            report_format=ReportFormat.MARKDOWN,
            stats=stats,
            routes_before=routes_before,
        )
    
    def generate_recommendations(
        self,
        locations: List[Location],
        routes: List[Route],
        stats: Dict,
    ) -> str:
        """Gerar recomendacoes de melhoria.
        
        Args:
            locations: Lista de localizacoes
            routes: Rotas otimizadas
            stats: Estatisticas
        
        Returns:
            Recomendacoes
        """
        return self.generate_report(
            locations, routes,
            report_type=ReportType.RECOMMENDATIONS,
            report_format=ReportFormat.MARKDOWN,
            stats=stats,
        )
    
    def _prepare_analysis_data(
        self,
        locations: List[Location],
        routes: List[Route],
        stats: Optional[Dict],
        routes_before: Optional[List[Route]],
    ) -> RouteAnalysisData:
        """Preparar dados para analise."""
        total_distance = sum(route.total_distance for route in routes)
        total_time = sum(route.total_time for route in routes)
        total_deliveries = sum(route.get_number_of_deliveries() for route in routes)
        
        avg_distance = total_distance / len(routes) if routes else 0
        avg_deliveries = total_deliveries / len(routes) if routes else 0
        efficiency = total_deliveries / total_distance if total_distance > 0 else 0
        
        # Utilizacao de veiculos
        vehicle_utilization = {}
        for route in routes:
            if route.vehicle_id not in vehicle_utilization:
                vehicle_utilization[route.vehicle_id] = 0
            vehicle_utilization[route.vehicle_id] += route.get_number_of_deliveries()
        
        # Detalhes das rotas
        route_details = []
        for route in routes:
            route_locs = [loc for loc in locations if loc.id in route.location_ids]
            route_details.append({
                'id': route.id,
                'vehicle_id': route.vehicle_id,
                'deliveries': route.get_number_of_deliveries(),
                'distance': route.total_distance,
                'time': route.total_time,
                'weight': route.total_weight,
                'volume': route.total_volume,
                'locations': [loc.name for loc in route_locs],
            })
        
        # Calcular melhoria
        improvement_percentage = None
        comparison_data = None
        if routes_before:
            distance_before = sum(r.total_distance for r in routes_before)
            distance_after = total_distance
            improvement_percentage = ((distance_before - distance_after) / distance_before * 100) if distance_before > 0 else 0
            
            comparison_data = {
                'distance_before': distance_before,
                'distance_after': distance_after,
                'distance_improvement': distance_before - distance_after,
                'improvement_percentage': improvement_percentage,
            }
        
        return RouteAnalysisData(
            total_routes=len(routes),
            total_deliveries=total_deliveries,
            total_distance=total_distance,
            total_time=total_time,
            average_distance_per_route=avg_distance,
            average_deliveries_per_route=avg_deliveries,
            efficiency=efficiency,
            vehicle_utilization=vehicle_utilization,
            route_details=route_details,
            improvement_percentage=improvement_percentage,
            comparison_data=comparison_data,
        )
    
    def _generate_prompt(
        self,
        analysis_data: RouteAnalysisData,
        report_type: ReportType,
        report_format: ReportFormat,
    ) -> str:
        """Gerar prompt para LLM baseado no tipo de relatorio."""
        
        data_json = json.dumps(asdict(analysis_data), indent=2, default=str)
        
        prompts = {
            ReportType.EXECUTIVE_SUMMARY: self._prompt_executive_summary,
            ReportType.DETAILED_ANALYSIS: self._prompt_detailed_analysis,
            ReportType.DRIVER_INSTRUCTIONS: self._prompt_driver_instructions,
            ReportType.OPTIMIZATION_INSIGHTS: self._prompt_optimization_insights,
            ReportType.PERFORMANCE_METRICS: self._prompt_performance_metrics,
            ReportType.RECOMMENDATIONS: self._prompt_recommendations,
            ReportType.FULL_REPORT: self._prompt_full_report,
        }
        
        prompt_func = prompts.get(report_type, self._prompt_full_report)
        base_prompt = prompt_func(analysis_data, data_json)
        
        # Adicionar instrucoes de formato
        format_instruction = self._get_format_instruction(report_format)
        
        return f"{base_prompt}\n\n{format_instruction}"
    
    def _prompt_executive_summary(self, data: RouteAnalysisData, json_data: str) -> str:
        """Prompt para resumo executivo."""
        return f"""
        Voce e um analista de logistica especializado em otimizacao de rotas. 
        Analise os dados de rotas otimizadas abaixo e gere um RESUMO EXECUTIVO conciso.
        
        O resumo deve incluir:
        1. Visao geral da otimizacao (numero de rotas, entregas, distancia)
        2. Principais metricas de desempenho
        3. Destaques positivos
        4. Areas de atencao
        5. Proximos passos recomendados
        
        Dados das rotas:
        {json_data}
        
        Gere o resumo em portugues, de forma clara e profissional, adequado para apresentacao a executivos.
        """
    
    def _prompt_detailed_analysis(self, data: RouteAnalysisData, json_data: str) -> str:
        """Prompt para analise detalhada."""
        return f"""
        Voce e um analista de logistica especializado em otimizacao de rotas.
        Analise os dados de rotas otimizadas abaixo e gere uma ANALISE DETALHADA.
        
        A analise deve incluir:
        1. Analise de cada rota individualmente
        2. Comparacao entre rotas
        3. Identificacao de padroes e anomalias
        4. Analise de eficiencia
        5. Recomendacoes especificas por rota
        
        Dados das rotas:
        {json_data}
        
        Gere a analise em portugues, com detalhes tecnicos e recomendacoes praticas.
        """
    
    def _prompt_driver_instructions(self, data: RouteAnalysisData, json_data: str) -> str:
        """Prompt para instrucoes de motoristas."""
        return f"""
        Voce e um coordenador de logistica. Gere INSTRUCOES CLARAS para motoristas seguirem as rotas.
        
        As instrucoes devem incluir:
        1. Ordem de paradas
        2. Informacoes de cada localizacao
        3. Dicas de seguranca
        4. Dicas de eficiencia
        5. Contatos de emergencia
        
        Dados das rotas:
        {json_data}
        
        Gere instrucoes em portugues, de forma clara e facil de seguir.
        """
    
    def _prompt_optimization_insights(self, data: RouteAnalysisData, json_data: str) -> str:
        """Prompt para insights de otimizacao."""
        return f"""
        Voce e um especialista em otimizacao de rotas e logistica.
        Analise os dados abaixo e gere INSIGHTS sobre a otimizacao realizada.
        
        Os insights devem incluir:
        1. Impacto da otimizacao (se houver dados de comparacao)
        2. Oportunidades de melhoria adicional
        3. Padroes identificados
        4. Recomendacoes para otimizacoes futuras
        5. Analise de custo-beneficio
        
        Dados das rotas:
        {json_data}
        
        Gere insights em portugues, com foco em valor pratico e implementacao.
        """
    
    def _prompt_performance_metrics(self, data: RouteAnalysisData, json_data: str) -> str:
        """Prompt para metricas de desempenho."""
        return f"""
        Voce e um analista de desempenho em logistica.
        Analise os dados abaixo e gere um RELATORIO DE METRICAS DE DESEMPENHO.
        
        O relatorio deve incluir:
        1. Metricas principais (distancia, tempo, eficiencia)
        2. Comparacao com benchmarks da industria
        3. Indicadores de desempenho chave (KPIs)
        4. Analise de tendencias
        5. Recomendacoes de melhoria
        
        Dados das rotas:
        {json_data}
        
        Gere o relatorio em portugues, com tabelas e graficos em texto quando apropriado.
        """
    
    def _prompt_recommendations(self, data: RouteAnalysisData, json_data: str) -> str:
        """Prompt para recomendacoes."""
        return f"""
        Voce e um consultor de logistica especializado em otimizacao de rotas.
        Analise os dados abaixo e gere RECOMENDACOES DE MELHORIA.
        
        As recomendacoes devem incluir:
        1. Melhorias imediatas (faceis de implementar)
        2. Melhorias de medio prazo
        3. Melhorias de longo prazo
        4. Investimentos recomendados
        5. Cronograma de implementacao
        
        Dados das rotas:
        {json_data}
        
        Gere recomendacoes em portugues, priorizadas por impacto e facilidade de implementacao.
        """
    
    def _prompt_full_report(self, data: RouteAnalysisData, json_data: str) -> str:
        """Prompt para relatorio completo."""
        return f"""
        Voce e um especialista em logistica e otimizacao de rotas.
        Analise os dados abaixo e gere um RELATORIO COMPLETO E PROFISSIONAL.
        
        O relatorio deve incluir:
        1. RESUMO EXECUTIVO
           - Visao geral da otimizacao
           - Principais metricas
           - Destaques
        
        2. ANALISE DETALHADA
           - Analise de cada rota
           - Comparacao entre rotas
           - Identificacao de padroes
        
        3. METRICAS DE DESEMPENHO
           - KPIs principais
           - Comparacao com benchmarks
           - Analise de tendencias
        
        4. INSIGHTS DE OTIMIZACAO
           - Impacto da otimizacao
           - Oportunidades de melhoria
           - Analise de custo-beneficio
        
        5. RECOMENDACOES
           - Melhorias imediatas
           - Melhorias futuras
           - Cronograma de implementacao
        
        Dados das rotas:
        {json_data}
        
        Gere um relatorio profissional em portugues, bem estruturado e facil de ler.
        """
    
    def _get_format_instruction(self, report_format: ReportFormat) -> str:
        """Obter instrucoes de formato."""
        instructions = {
            ReportFormat.MARKDOWN: "Formate o relatorio em Markdown com titulos, listas e enfase apropriados.",
            ReportFormat.HTML: "Formate o relatorio em HTML com estrutura semantica apropriada.",
            ReportFormat.PDF: "Formate o relatorio para ser convertido em PDF, com quebras de pagina apropriadas.",
            ReportFormat.JSON: "Formate o relatorio como JSON estruturado com campos bem definidos.",
            ReportFormat.TEXT: "Formate o relatorio como texto simples, com linhas de separacao para clareza.",
        }
        return instructions.get(report_format, "Formate o relatorio em Markdown.")
    
    def _call_llm(self, prompt: str) -> str:
        """Chamar LLM com prompt."""
        logger.info(f"Chamando LLM com modelo {self.model}")
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "Voce e um especialista em logistica e otimizacao de rotas. Forneca analises detalhadas e recomendacoes praticas.",
                    },
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ],
                temperature=0.7,
                max_tokens=4000,
            )
            
            result = response.choices[0].message.content
            logger.info("Resposta do LLM recebida com sucesso")
            return result
        
        except Exception as e:
            logger.error(f"Erro ao chamar LLM: {e}")
            raise
    
    def save_report(self, report: str, filename: str) -> None:
        """Salvar relatorio em arquivo.
        
        Args:
            report: Conteudo do relatorio
            filename: Nome do arquivo
        """
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(report)
        logger.info(f"Relatorio salvo em {filename}")
    
    def generate_and_save_report(
        self,
        locations: List[Location],
        routes: List[Route],
        output_file: str,
        report_type: ReportType = ReportType.FULL_REPORT,
        report_format: ReportFormat = ReportFormat.MARKDOWN,
        stats: Optional[Dict] = None,
        routes_before: Optional[List[Route]] = None,
    ) -> str:
        """Gerar e salvar relatorio.
        
        Args:
            locations: Lista de localizacoes
            routes: Lista de rotas
            output_file: Arquivo de saida
            report_type: Tipo de relatorio
            report_format: Formato de saida
            stats: Estatisticas
            routes_before: Rotas antes (para comparacao)
        
        Returns:
            Conteudo do relatorio
        """
        report = self.generate_report(
            locations, routes,
            report_type=report_type,
            report_format=report_format,
            stats=stats,
            routes_before=routes_before,
        )
        
        self.save_report(report, output_file)
        return report
