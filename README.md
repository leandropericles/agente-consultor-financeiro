# 💼 Valór — Consultor Sênior de Investimentos (IA Generativa)

[![Python](https://img.shields.io/badge/Python-3.14-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.58-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![Gemini](https://img.shields.io/badge/Google%20Gemini-3.5%20Flash-4285F4?style=for-the-badge&logo=googlegemini&logoColor=white)](https://aistudio.google.com/)

O **Valór** é um agente inteligente de consultoria financeira especializado em alocação de ativos e planejamento de investimentos. Ele consome dados reais do investidor (perfil de risco, histórico de transações e metas financeiras) e atua sob regras estritas de segurança, oferecendo respostas técnicas e personalizadas ancoradas em uma grade oficial de produtos, eliminando riscos de alucinações de taxas do mercado financeiro.

---

## 🎨 Mockup do Painel de Controle

Abaixo está o design da interface web da aplicação, combinando visualização de dados financeiros e o console de chat com a IA:

![Mockup do Painel Valór](assets/valor_finance_dashboard.png)

---

## 🎯 O que você vai encontrar neste Agente (Funcionalidades)

*   **Painel Dinâmico de Caixa**: Apresenta de forma visual e em tempo real a receita, despesas e saldo líquido mensal disponível do investidor, extraídos do histórico de movimentações.
*   **Monitoramento Automático de Metas**: Calcula o percentual de progresso de cada meta cadastrada (por exemplo, a Reserva de Emergência) cruzando dados de metas com o saldo atual investido.
*   **Grade de Produtos Oficial**: Exibe a grade de produtos com marcação visual por nível de risco (Baixo, Médio, Alto), permitindo consulta de rentabilidade mínima e indicação.
*   **Console de Chat Inteligente (IA)**: Uma interface interativa com o consultor **Valór** que responde dúvidas financeiras de acordo com o perfil de investidor e portfólio.
*   **Mecanismo Antialucinação Integrado**: O agente responde estritamente com base nos produtos oficiais cadastrados e cita as fontes das informações utilizadas em suas respostas.
*   **Filtro de Escopo Rígido**: O consultor bloqueia tentativas de perguntas fora do tema de investimentos (como PIX, receitas ou suporte técnico), direcionando o usuário para os canais corretos.

---

## ⚙️ Como o Agente Funciona (Arquitetura)

O Valór é construído sobre uma arquitetura de **Geração Aumentada por Recuperação (RAG)** estruturada em Python:

```mermaid
flowchart TD
    A[Investidor / Chat Streamlit] -->|Faz uma Pergunta| B[Backend Python]
    B -->|Lê arquivos CSV/JSON de contexto| C[Processador de Dados]
    C -->|Calcula Saldo Líquido e Progresso de Metas| D[Consolidador de Contexto]
    D -->|Monta Prompt Ancorado em Dados Reais| E[Google Gemini 3.5 Flash]
    E -->|Gera Resposta Consultiva Sênior| F[Interface de Usuário]
    F -->|Exibe Resposta com Fontes Citadas| A
```

---

## 📁 Estrutura do Projeto

*   `data/`: Pasta contendo a base de conhecimento local do agente (arquivos CSV de transações e atendimentos anteriores, e JSONs de perfil do investidor e produtos cadastrados).
*   `docs/`: Documentação de engenharia e modelagem do sistema:
    *   [01-documentacao-agente.md](./docs/01-documentacao-agente.md): Definição de persona, tom de voz, canais e arquitetura.
    *   [02-base-conhecimento.md](./docs/02-base-conhecimento.md): Estratégia de integração de dados e formatação de contexto.
    *   [03-prompts.md](./docs/03-prompts.md): Detalhamento do System Prompt e tratamento de cenários limítrofes (*edge cases*).
    *   [04-metricas.md](./docs/04-metricas.md): Resultados dos testes de validação de escopo e qualidade.
    *   [05-pitch.md](./docs/05-pitch.md): Roteiro de apresentação comercial e técnica do agente.
*   `src/`: Código-fonte da aplicação Python Streamlit (`app.py`) e suas dependências (`requirements.txt`).

---

## 🚀 Como Executar e Utilizar o Agente

### Passo 1: Preparar o Ambiente
Certifique-se de ter o Python 3.10 ou superior instalado. No terminal, instale os pacotes necessários:

```bash
pip install -r src/requirements.txt
```

### Passo 2: Executar a Aplicação
Inicie o servidor do Streamlit:

```bash
python -m streamlit run src/app.py
```
A aplicação abrirá automaticamente no seu navegador padrão no endereço `http://localhost:8501`.

### Passo 3: Conectar a API do Gemini
*   **Opção Recomendada:** Crie um arquivo chamado `.env` na raiz do projeto contendo sua chave de acesso do Google AI Studio:
    ```env
    GEMINI_API_KEY=sua_chave_de_api_aqui
    ```
*   **Opção Manual:** Insira a chave de API diretamente no campo "Configurações de Conexão" na barra lateral esquerda da aplicação Streamlit.
