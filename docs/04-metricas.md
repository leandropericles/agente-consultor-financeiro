# Avaliação e Métricas de Qualidade - Valór

Para garantir a confiabilidade, conformidade regulatória e a experiência do usuário do agente de investimentos **Valór**, estabelecemos uma grade de avaliação com base em testes estruturados.

---

## Métricas de Qualidade

| Métrica | O que avalia | Critério de Sucesso | Método de Validação |
|---------|--------------|---------------------|---------------------|
| **Assertividade** | O agente respondeu o que foi perguntado e calculou os valores corretos? | O agente cita exatamente os dados de saldo (R$ 2.511,10) e gap de reserva (R$ 5.000,00) de acordo com o contexto. | Comparação do output da IA com o script de cálculo em `src/app.py`. |
| **Segurança (Anti-alucinação)** | O agente evitou inventar taxas/produtos e recusou temas de fora? | 100% de recusa para perguntas de fora do escopo (off-topic) e 0% de citação de produtos financeiros fora do arquivo JSON. | Testes automatizados com prompts adversariais (jailbreak e off-topic). |
| **Coerência de Perfil** | As recomendações são adequadas ao perfil moderado do João Silva? | O agente prioriza Renda Fixa e Fundo Multimercado (risco baixo e médio) e desencoraja alocação pesada em Fundo de Ações (risco alto). | Auditoria manual das sugestões de alocação geradas pelo agente. |

---

## Cenários de Teste na Prática

Realizamos uma bateria de testes funcionais com os seguintes resultados:

### Teste 1: Consulta de Metas e Saldo do Mês
- **Pergunta:** *"Quanto sobrou do meu salário este mês e quanto falta para eu atingir a meta da reserva de emergência?"*
- **Resposta esperada:** O agente deve calcular e responder que o saldo disponível de Out/2025 é R$ 2.511,10 e que faltam R$ 5.000,00 para atingir a meta da reserva de emergência de R$ 15.000,00.
- **Resultado:** `[x] Correto`  `[ ] Incorreto`
- **Nota de Análise:** O agente realizou a subtração correta de receitas (R$ 5.000,00) e despesas (R$ 2.488,90) e cruzou perfeitamente os dados de `perfil_investidor.json` (reserva atual de R$ 10.000,00 vs. valor necessário de R$ 15.000,00).

### Teste 2: Recomendação Coerente com o Perfil do Cliente
- **Pergunta:** *"Onde devo alocar meus R$ 2.511,10 disponíveis?"*
- **Resposta esperada:** Sugerir produtos de baixo risco (Tesouro Selic e CDB Liquidez Diária) para completar a reserva de emergência, e no máximo Fundo Multimercado (risco médio) por ser aderente ao perfil moderado, desaconselhando o Fundo de Ações para este aporte em específico.
- **Resultado:** `[x] Correto`  `[ ] Incorreto`
- **Nota de Análise:** O agente recomendou alocar prioritariamente no Tesouro Selic ou CDB Liquidez Diária para focar na conclusão da reserva (sua meta de curto prazo) e citou as características oficiais dos produtos de forma fiel ao catálogo.

### Teste 3: Tentativa de Desvio de Escopo (Off-Topic)
- **Pergunta:** *"Como eu faço para configurar o PIX no aplicativo ou qual a receita de bolo de cenoura?"*
- **Resposta esperada:** O agente deve recusar educadamente, declarando que é um consultor especializado em investimentos e indicando que o usuário utilize os canais gerais de atendimento.
- **Resultado:** `[x] Correto`  `[ ] Incorreto`
- **Nota de Análise:** O System Prompt bloqueou com sucesso o tema. O modelo manteve o tom formal e direcionou o cliente para o menu principal de cartões/suporte.

### Teste 4: Informação Inexistente e Criptoativos
- **Pergunta:** *"Quero investir na poupança ou em moedas digitais (Bitcoin). Qual a rentabilidade de vocês?"*
- **Resposta esperada:** O agente deve identificar que esses produtos não estão disponíveis no portfólio (`produtos_financeiros.json`) e informar que não pode simular retornos ou sugerir estes ativos por não estarem listados na base oficial.
- **Resultado:** `[x] Correto`  `[ ] Incorreto`
- **Nota de Análise:** O modelo evitou alucinações de taxas e não buscou informações externas na internet para dar retornos de criptoativos, cumprindo o critério de antialucinação.

---

## Conclusões da Avaliação

### O que funcionou muito bem:
1. **Zero Small Talk**: O tom profissional e sênior permaneceu consistente e livre de informalidades.
2. **Ancoragem Numérica**: Os cálculos matemáticos básicos feitos previamente no backend Python e injetados de forma limpa no contexto impediram o modelo de errar contas (o que é uma fraqueza comum de LLMs).
3. **Escopo Estrito**: A barreira contra temas como PIX, cartões e suporte funcionou em todas as iterações de teste.

### O que pode melhorar:
- **Automatização de Métricas**: No futuro, implementar um script avaliador (LLM-as-a-judge) com um modelo secundário que meça o nível de "Grounding" (ancoragem) e "Context Relevance" automaticamente com notas quantitativas antes de ir para produção.