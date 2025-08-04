# divisao_e_rodizio.py
import os
import json
import datetime
import random

class DivisaoERodizio:
    """
    Gerencia a divisão da meta de lucro e o rodízio de estratégias com base
    em um agendamento de dias e horários.
    """
    
    def __init__(self, meta_por_xml, pasta_bots, log_callback):
        self.meta_total = 0.0
        self.meta_perda_maxima_total = 0.0
        self.meta_por_xml = meta_por_xml
        self.pasta_bots = pasta_bots
        self.log = log_callback
        self.agendamento_path = os.path.join(self.pasta_bots, "agendamento_rodizio.json")
        self.agendamento = {} # Dicionário para armazenar o agendamento
        self.lucro_por_estrategia = {} # Dicionário para rastrear o lucro de cada estratégia
        
        self._inicializar_estrategias()
        self.carregar_agendamento()

    def _inicializar_estrategias(self):
        """Inicializa as estratégias da pasta de bots."""
        xml_files = [f for f in os.listdir(self.pasta_bots) if f.endswith('.xml')]
        for xml_name in xml_files:
            if xml_name not in self.agendamento:
                self.agendamento[xml_name] = {"dias": "", "horarios": ""}
            self.lucro_por_estrategia[xml_name] = 0.0
        self.log(f"Módulo de rodízio iniciado com {len(xml_files)} estratégias.")

    def carregar_agendamento(self):
        """Carrega o agendamento de um arquivo JSON."""
        if os.path.exists(self.agendamento_path):
            with open(self.agendamento_path, 'r') as f:
                self.agendamento = json.load(f)
            self.log("Agendamento de rodízio carregado com sucesso.")

    def salvar_agendamento(self):
        """Salva o agendamento em um arquivo JSON."""
        with open(self.agendamento_path, 'w') as f:
            json.dump(self.agendamento, f, indent=4)
        self.log("Agendamento de rodízio salvo.")
        
    def get_estrategias_agendadas(self):
        """Retorna uma lista de estratégias com agendamento configurado."""
        return [
            estrategia for estrategia, config in self.agendamento.items()
            if config.get("dias") and config.get("horarios")
        ]

    def get_proxima_estrategia_agendada(self):
        """
        Retorna a próxima estratégia a ser executada com base no dia e horário.
        Se houver mais de uma, retorna uma aleatoriamente.
        """
        dia_semana = datetime.datetime.now().strftime('%a').lower()[:3]
        hora_atual = datetime.datetime.now().time()
        
        candidatas = []
        for estrategia, config in self.agendamento.items():
            dias_agendados = [d.strip() for d in config.get("dias", "").split(',') if d.strip()]
            horarios_agendados = [h.strip() for h in config.get("horarios", "").split(',') if h.strip()]
            
            if not dias_agendados or not horarios_agendados:
                continue

            if dia_semana in dias_agendados:
                for horario_str in horarios_agendados:
                    try:
                        start_str, end_str = horario_str.split('-')
                        start_time = datetime.datetime.strptime(start_str.strip(), '%H:%M').time()
                        end_time = datetime.datetime.strptime(end_str.strip(), '%H:%M').time()

                        if start_time <= hora_atual < end_time:
                            # Verifica se a meta de lucro da cota já foi atingida
                            if not self.verificar_meta_por_xml(estrategia, self.lucro_por_estrategia[estrategia]):
                                candidatas.append(estrategia)
                    except ValueError:
                        self.log(f"Formato de horário inválido para {estrategia}: {horario_str}")
        
        if candidatas:
            # Retorna uma candidata aleatória se houver mais de uma
            return random.choice(candidatas)
        
        return None

    def atualizar_lucro(self, estrategia_nome, valor):
        """Atualiza o lucro da estratégia atual."""
        self.lucro_por_estrategia[estrategia_nome] += valor
        self.log(f"Lucro da estratégia '{estrategia_nome}' atualizado para: ${self.lucro_por_estrategia[estrategia_nome]:.2f}")

    def verificar_meta_por_xml(self, estrategia_nome, lucro_total):
        """Verifica se a meta de lucro individual foi atingida."""
        if self.lucro_por_estrategia.get(estrategia_nome, 0.0) >= self.meta_por_xml:
            return True
        return False