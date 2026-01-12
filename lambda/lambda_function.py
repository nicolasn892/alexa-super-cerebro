# -*- coding: utf-8 -*-
import logging
import json
import time
import urllib.request
import urllib.error

from ask_sdk_core.skill_builder import SkillBuilder
from ask_sdk_core.dispatch_components import AbstractRequestHandler, AbstractExceptionHandler
from ask_sdk_core.utils import is_request_type, is_intent_name
from ask_sdk_model import Response

# Configuração de Logs para Debug na AWS CloudWatch
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# ==========================================
#      CONFIGURAÇÕES DO PROJETO
# ==========================================

# ATENÇÃO: Para rodar, substitua pela sua API Key do Google AI Studio.
# NÃO suba sua chave real para repositórios públicos no GitHub.
RAW_KEY = "INSIRA_SUA_CHAVE_GOOGLE_AQUI" 

# Personalidade da Assistente (System Prompt)
SYSTEM_PROMPT = "Responda em Português de forma resumida, inteligente e ideal para voz."

# Lista de Modelos para Redundância (Failover)
# Se o Flash (rápido) falhar, o sistema tenta o Pro (robusto).
MODELS = ["gemini-1.5-flash", "gemini-pro"]

# ==========================================

GOOGLE_API_KEY = RAW_KEY.strip()

class LaunchRequestHandler(AbstractRequestHandler):
    """Handler para quando o usuário diz 'Abrir Super Cérebro'"""
    def can_handle(self, handler_input):
        return is_request_type("LaunchRequest")(handler_input)

    def handle(self, handler_input):
        speak_output = "Super Cérebro online. Pode perguntar."
        return handler_input.response_builder.speak(speak_output).ask(speak_output).response

class AskIntentHandler(AbstractRequestHandler):
    """Handler principal: Recebe a pergunta e chama o Google Gemini"""
    def can_handle(self, handler_input):
        return (is_request_type("IntentRequest")(handler_input)
                and is_intent_name("AskIntent")(handler_input))

    def handle(self, handler_input):
        slots = handler_input.request_envelope.request.intent.slots
        user_query = ""
        
        if slots and "query" in slots and slots["query"].value:
            user_query = slots["query"].value

        if not user_query:
            return handler_input.response_builder.speak("Não entendi a pergunta.").ask("Pode repetir?").response

        # Chama a função de Retry/Backoff
        ai_response = call_google_with_retry(user_query)
        
        return handler_input.response_builder.speak(ai_response).ask("Mais alguma coisa?").response

def call_google_with_retry(prompt):
    """
    Função robusta que gerencia a conexão com a API do Google.
    Implementa:
    1. Spoofing de User-Agent (para evitar bloqueios WAF)
    2. Retry Logic com Backoff (espera inteligente)
    3. Failover de Modelos (tenta outro modelo se o primeiro falhar)
    """
    
    headers = {
        "Content-Type": "application/json",
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    
    full_prompt = f"{SYSTEM_PROMPT}\n\nPergunta: {prompt}"
    data = {"contents": [{"parts": [{"text": full_prompt}]}]}
    encoded_data = json.dumps(data).encode('utf-8')

    # Itera sobre a lista de modelos disponíveis
    for model_name in MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model_name}:generateContent?key={GOOGLE_API_KEY}"
        
        # Tenta 2 vezes por modelo (Retry Strategy)
        for tentativa in range(1, 3): 
            try:
                logger.info(f"Tentando modelo {model_name} (Tentativa {tentativa})...")
                req = urllib.request.Request(url, data=encoded_data, headers=headers, method='POST')
                
                with urllib.request.urlopen(req, timeout=5) as response:
                    result = json.loads(response.read().decode())
                    try:
                        texto = result['candidates'][0]['content']['parts'][0]['text']
                        # Limpa formatação Markdown (*) que a Alexa não lê bem
                        return texto.replace("*", "").strip()
                    except KeyError:
                        continue # Resposta vazia, tenta de novo
                        
            except urllib.error.HTTPError as e:
                # Tratamento de Erros HTTP Específicos
                if e.code == 503: # Service Unavailable
                    logger.warning(f"Erro 503 no {model_name}. Aplicando backoff de 1s...")
                    time.sleep(1.0) # Wait and Retry
                    continue
                
                if e.code == 429: # Too Many Requests
                    time.sleep(2.0)
                    continue
                
                logger.error(f"Erro {e.code} irrecuperável no modelo {model_name}")
                break 

            except Exception as e:
                logger.error(f"Erro genérico: {e}")
                break
    
    return "Desculpe, os servidores do Google estão instáveis no momento. Tente novamente em alguns instantes."

# --- Handlers Padrão da Alexa (Obrigatórios) ---

class IntentReflectorHandler(AbstractRequestHandler):
    def can_handle(self, handler_input):
        return is_request_type("IntentRequest")(handler_input)
    def handle(self, handler_input):
        return handler_input.response_builder.speak("Comando acionado sem lógica definida.").response

class CatchAllExceptionHandler(AbstractExceptionHandler):
    def can_handle(self, handler_input, exception):
        return True
    def handle(self, handler_input, exception):
        logger.error(exception, exc_info=True)
        return handler_input.response_builder.speak("Desculpe, tive um erro técnico.").response

sb = SkillBuilder()
sb.add_request_handler(LaunchRequestHandler())
sb.add_request_handler(AskIntentHandler())
sb.add_request_handler(IntentReflectorHandler())
sb.add_exception_handler(CatchAllExceptionHandler())
lambda_handler = sb.lambda_handler()