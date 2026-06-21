# Base de Conhecimento - Estratégia de Dados

O agente **Valór** apoia-se em uma base de dados local para contextualizar e fundamentar todas as suas análises e recomendações, garantindo que as respostas sejam 100% ancoradas em fatos e valores reais do cliente.

## Dados Utilizados

Utilizamos a base de dados padrão fornecida, estruturando as seguintes relações:

| Arquivo | Formato | Utilização no Agente |
|---------|---------|---------------------|
| `perfil_investidor.json` | JSON | Define o perfil de risco do cliente (moderado), patrimônio total, reserva de emergência atual e suas metas financeiras específicas com prazos. |
| `produtos_financeiros.json` | JSON | Grade oficial de produtos financeiros com nível de risco, rentabilidade contratual, aporte mínimo e público indicado. É o catálogo de onde saem todas as sugestões. |
| `transacoes.csv` | CSV | Utilizado para calcular o fluxo de caixa (receitas vs. despesas) e entender a capacidade de poupança mensal do cliente. |
| `historico_atendimento.csv` | CSV | Oferece visibilidade de conversas anteriores sobre CDB, Tesouro Selic e metas, permitindo que a IA reconheça interações passadas. |

---

## Adaptações nos Dados

Para enriquecer a análise do consultor, o código de integração processa dinamicamente a base de dados na inicialização da aplicação:
1. **Cálculo de Fluxo de Caixa**: Soma todas as entradas (tipo `entrada`) e saídas (tipo `saida`) do arquivo `transacoes.csv` para apresentar a receita total, despesa total e o saldo líquido do mês.
2. **Cálculo do Gap da Reserva**: Compara a `reserva_emergencia_atual` com o `valor_necessario` da meta de completar a reserva de emergência para apresentar ao agente a necessidade exata de aporte adicional (R$ 5.000,00 restantes).

---

## Estratégia de Integração

### Como os dados são carregados?
Os arquivos são lidos diretamente no backend da aplicação em Python usando `pandas` (para os arquivos CSV) e o módulo `json` do Python (para os arquivos JSON). O carregamento ocorre no início da sessão do Streamlit.

### Como os dados são usados no prompt?
Os dados consolidados são injetados de maneira estruturada no escopo do contexto inicial do agente (através de uma mensagem de sistema ou contexto de inicialização). O prompt instrui o modelo a referenciar esses dados para responder às perguntas do usuário.

Qualquer recomendação fora deste catálogo é bloqueada pelas regras do sistema.

---

## Exemplo de Contexto Montado

O módulo de dados compila o contexto de forma estruturada para o modelo da seguinte maneira:

```markdown
--- CONTEXTO DO CLIENTE ---
Nome: João Silva
Idade: 32 anos
Profissão: Analista de Sistemas
Perfil de Investidor: Moderado
Objetivo Principal: Construir reserva de emergência
Patrimônio Total: R$ 15.000,00
Reserva de Emergência Atual: R$ 10.000,00

Metas Cadastradas:
1. Completar reserva de emergência (Necessário: R$ 15.000,00 | Prazo: 2026-06 | Falta: R$ 5.000,00)
2. Entrada do apartamento (Necessário: R$ 50.000,00 | Prazo: 2027-12)

Resumo Financeiro Mensal (Outubro/2025):
- Receitas Totais: R$ 5.000,00
- Despesas Totais: R$ 2.488,90
- Saldo Líquido Disponível: R$ 2.511,10

Últimas Transações:
- 01/10/2025: Salário | Receita | R$ 5.000,00 (Entrada)
- 02/10/2025: Aluguel | Moradia | R$ 1.200,00 (Saída)
- 03/10/2025: Supermercado | Alimentação | R$ 450,00 (Saída)
- 05/10/2025: Netflix | Lazer | R$ 55,90 (Saída)
- ...

Histórico de Atendimentos Anteriores:
- 15/09/2025: chat | CDB | Cliente perguntou sobre rentabilidade e prazos (Resolvido: sim)
- 01/10/2025: chat | Tesouro Selic | Cliente pediu explicação sobre o funcionamento do Tesouro Direto (Resolvido: sim)
- 12/10/2025: chat | Metas financeiras | Cliente acompanhou o progresso da reserva de emergência (Resolvido: sim)

--- PRODUTOS FINANCEIROS DISPONÍVEIS ---
1. Tesouro Selic (Renda Fixa | Risco: Baixo | Rentabilidade: 100% da Selic | Mínimo: R$ 30,00 | Indicado para: Reserva de emergência e iniciantes)
2. CDB Liquidez Diária (Renda Fixa | Risco: Baixo | Rentabilidade: 102% do CDI | Mínimo: R$ 100,00 | Indicado para: Quem busca segurança com rendimento diário)
3. LCI/LCA (Renda Fixa | Risco: Baixo | Rentabilidade: 95% do CDI | Mínimo: R$ 1.000,00 | Indicado para: Quem pode esperar 90 dias - Isento de IR)
4. Fundo Multimercado (Fundo | Risco: Médio | Rentabilidade: CDI + 2% | Mínimo: R$ 50,00 | Indicado para: Perfil moderado que busca diversificação)
5. Fundo de Ações (Fundo | Risco: Alto | Rentabilidade: Variável | Mínimo: R$ 100,00 | Indicado para: Perfil arrojado com foco no longo prazo)
```
