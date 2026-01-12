# 🧠 Super Cérebro: Alexa turbinada com Google Gemini

Este projeto integra a **Amazon Alexa** com a API do **Google Gemini (Flash & Pro)**, permitindo respostas mais inteligentes, contexto expandido e acesso a modelos de linguagem avançados (LLMs) de forma **100% gratuita** e resiliente.

## 🚀 Engenharia & Funcionalidades

O diferencial deste projeto não é apenas conectar duas APIs, mas como a conexão é gerenciada para garantir estabilidade em ambiente de produção (Alexa Hosted):

* **Retry Pattern com Backoff:** Implementação de lógica de re-tentativa automática caso a API do Google retorne erro 503 (Service Unavailable) ou 429 (Rate Limit).
* **Failover de Modelos:** O sistema possui uma lista prioritária de modelos (`gemini-1.5-flash` -> `gemini-pro`). Se o modelo mais rápido falhar, o sistema automaticamente tenta o modelo mais robusto sem interromper a experiência do usuário.
* **Spoofing de User-Agent:** Cabeçalhos personalizados para evitar bloqueios de segurança (WAF) em requisições server-to-server.
* **Auto-Cleaning:** Tratamento de strings para remover formatação Markdown (asteriscos, negrito) que a Alexa não consegue processar em voz.

## 🛠️ Tecnologias Utilizadas

* **Python 3.x** (Backend da Skill)
* **AWS Lambda** (Hospedagem via Alexa Hosted)
* **Google Generative AI API** (Gemini 1.5 Flash e Pro)
* **Urllib** (Requisições nativas para reduzir o tamanho do pacote de deploy)

## 📋 Pré-requisitos

1.  Uma conta na [Amazon Developer (Alexa)](https://developer.amazon.com/).
2.  Uma API Key do [Google AI Studio](https://aistudio.google.com/).

## ⚙️ Instalação

### 1. Criar a Skill
No console de desenvolvedor da Alexa, crie uma nova skill:
* **Nome:** Super Cérebro
* **Modelo:** Custom
* **Hosting:** Alexa-Hosted (Python)

### 2. Configurar o Modelo de Interação
Copie o conteúdo do arquivo `models/interaction_model.json` deste repositório e cole no **JSON Editor** do console da Alexa. Isso define os gatilhos como *"Alexa, pergunte..."*.

### 3. Configurar o Backend
1.  Vá na aba **Code** do console da Alexa.
2.  Copie o conteúdo de `lambda/lambda_function.py`.
3.  **Importante:** Na variável `RAW_KEY`, insira sua chave API do Google.
4.  Faça o **Deploy**.

## 🧪 Como usar

Após o deploy, basta dizer para sua Alexa:

> "Alexa, abrir Super Cérebro"
> "Pergunte explique a teoria da relatividade de forma resumida"

## 📄 Licença

Este projeto é de código aberto e destinado a fins educacionais.