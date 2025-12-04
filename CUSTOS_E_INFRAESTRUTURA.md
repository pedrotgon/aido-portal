# 💰 Guia de Custos e Infraestrutura do Aido

Olá! 👋 Se você chegou até aqui, provavelmente está com aquela pergunta de um milhão de dólares (ou melhor, de alguns euros): **"Quanto custa manter o Aido rodando para o meu time?"**

Este documento foi criado para desmistificar os custos de nuvem, explicar nossa arquitetura econômica e oferecer cenários claros para a tomada de decisão na Bosch.

---

## 🧩 A Filosofia: "Eficiência Alemã"

O Aido foi desenhado com um princípio claro: **Custo-Benefício**.
Não precisamos de um canhão para matar uma mosca. Para um time interno (GS/OBR12), a arquitetura é **"Serverless-first"** e **"Stateless"**, o que significa que só pagamos pelo que usamos e não mantemos servidores gigantes ligados à toa.

---

## 📊 Cenários de Deploy (Comparativo)

Preparamos três cenários para atender diferentes estratégias de TI da Bosch. Todos os valores são estimativas mensais para um uso moderado (ex: 50 manuais/mês).

### Opção 1: 100% Microsoft Azure (Padrão Corporativo) 🏢
*Ideal se a Bosch já tem contrato Enterprise com a Microsoft e quer manter tudo em uma única fatura.*

| Recurso | Serviço Azure | Detalhe Técnico | Custo Estimado (Mensal) |
| :--- | :--- | :--- | :--- |
| **Computação** | Azure App Service (Linux) | Plano B1 (Basic) - 1 Core, 1.7GB RAM | ~€ 12,00 |
| **Armazenamento** | Azure Blob Storage | LRS (Locally Redundant Storage) - Hot Tier | ~€ 4,50 |
| **IA (Cérebro)** | Azure OpenAI Service | Modelo GPT-4o (Via API) | ~€ 15,00 (variável) |
| **Identidade** | Entra ID (Azure AD) | SSO Corporativo | € 0,00 (Incluso) |
| **Logs** | Application Insights | Retenção de 30 dias | ~€ 2,00 |
| **TOTAL** | | | **~€ 33,50 / mês** |

*   **Prós:** Compliance facilitado (tudo na Azure), SSO nativo perfeito.
*   **Contras:** O modelo GPT-4o na Azure pode ser ligeiramente mais caro que o Gemini direto na fonte.

---

### Opção 2: 100% Google Cloud (GCP) ☁️
*Ideal se o time tiver liberdade para usar GCP ou se a performance do Gemini for a prioridade absoluta.*

| Recurso | Serviço GCP | Detalhe Técnico | Custo Estimado (Mensal) |
| :--- | :--- | :--- | :--- |
| **Computação** | Cloud Run | Serverless (Paga por segundo de uso) | ~€ 8,00 |
| **Armazenamento** | Cloud Storage | Standard Storage | ~€ 3,00 |
| **IA (Cérebro)** | Vertex AI (Gemini) | Gemini 1.5 Pro | ~€ 10,00 (variável) |
| **Identidade** | Identity Platform | OIDC com Microsoft | € 0,00 (até 50k usuários) |
| **Logs** | Cloud Logging | Logs básicos | € 0,00 (Free Tier) |
| **TOTAL** | | | **~€ 21,00 / mês** |

*   **Prós:** **Mais barato** (Cloud Run escala a zero quando não usado), latência menor para o Gemini.
*   **Contras:** Pode exigir aprovação especial da TI para sair do ecossistema Azure.

---

### Opção 3: Híbrido Otimizado (O "Pulo do Gato") 🚀
*A escolha recomendada pelo Arquiteto. Usa a infraestrutura padrão da Bosch (Azure) para segurança, mas consome a IA do Google (Gemini) pelo melhor custo-benefício.*

| Recurso | Provedor | Justificativa Técnica | Custo Estimado |
| :--- | :--- | :--- | :--- |
| **App & Dados** | **Azure** | Onde os dados sensíveis (vídeos/docs) moram. Compliance total. | ~€ 18,50 |
| **Inteligência** | **Google** | Chamada de API externa para o Gemini (apenas texto anonimizado). | ~€ 10,00 |
| **TOTAL** | | | **~€ 28,50 / mês** |

*   **Por que essa é a vencedora?**
    *   Mantém os arquivos dentro da casa da Microsoft (Azure), deixando o Compliance feliz. 🔒
    *   Usa o Gemini 1.5 Flash/Pro, que tem uma janela de contexto gigante (ótima para manuais longos) a um preço fração do GPT-4. 🧠
    *   Une a segurança da Azure com a potência de IA do Google.

---

## 💡 Detalhes Técnicos para a TI (Deep Dive)

### 1. Por que não usamos Banco de Dados SQL? 🐘🚫
Para economizar **~€150/mês** e reduzir a manutenção.
O Aido é **Stateless**.
*   **Identidade:** O Azure AD nos diz quem é o usuário.
*   **Dados:** O Blob Storage guarda os arquivos com metadados (tags).
*   **Resultado:** Se o servidor reiniciar, não perdemos nada crítico.

### 2. O Desafio do Whisper (Transcrição) 🎧
A transcrição de vídeo é pesada.
*   **Solução Atual:** Rodamos na CPU do servidor (mais lento, mas barato).
*   **Plano de Contingência:** Se o servidor engasgar com muitos vídeos, podemos mover *apenas* a transcrição para uma **Azure Function** ou **Cloud Run Job** que liga, transcreve e desliga. Isso mantém o custo baixo (pay-per-use) sem travar o site principal.

### 3. Retenção de Dados (Compliance) 🗑️
Configuramos uma **Lifecycle Policy** no Storage:
*   `videos_entrada/`: Deletar automaticamente após **24 horas**. (Risco zero de vazamento de vídeo bruto).
*   `manuais_saida/`: Deletar automaticamente após **30 dias**. (Tempo suficiente para o time baixar).

---

## 🚀 Conclusão

Para iniciar o piloto na **GS/OBR12**, recomendamos a **Opção 3 (Híbrida)** ou a **Opção 1 (Azure Puro)** se a burocracia para contratar Google for alta.

O orçamento seguro para aprovação é de **€ 40,00 mensais**. Isso cobre o servidor, o armazenamento e uma margem confortável para o uso da IA, garantindo uma ferramenta robusta sem sustos no fim do mês.

---

## 💰 Economia Unitária: Quanto Custa "1 Coisa" no Aido?

Para que a liderança possa entender o impacto real do Aido, detalhamos os custos por unidade de trabalho, baseados nos preços oficiais da Gemini 1.5 Pro/Flash (Google Vertex AI/Gemini).

### 1. Quanto Custa 30 Minutos de Vídeo/Áudio Processados? ⏱️
*   **No Aido:** **€ 0,00 (ZERO Euros).**
    *   **Justificativa:** Utilizamos o `faster-whisper` rodando localmente na CPU do nosso servidor App Service (que já está pago mensalmente). Não há custo adicional por minuto de transcrição.
*   **Comparativo (Alternativa Paga):** Se usássemos uma API externa (como Google Speech-to-Text), 30 minutos custariam aproximadamente **€ 0,66** ($0.72 USD). A decisão de processar localmente gera uma economia significativa.

### 2. Quanto Custa Produzir 1 Manual Completo? 📄
*   **Premissa:** Manual gerado a partir de um vídeo de 30 minutos, resultando em cerca de 5 páginas de conteúdo estruturado.

| Modelo Gemini | Entrada (Tokens) | Saída (Tokens) | Custo Unitário (USD) | Custo Unitário (EUR ~0.92x) |
| :------------ | :--------------- | :------------- | :------------------ | :------------------------- |
| **1.5 Flash** | ~0,0005          | ~0,0015        | **~0,002**          | **~0,0018**                |
| **1.5 Pro**   | ~0,01            | ~0,03          | **~0,04**           | **~0,037**                 |

*   **Em Média (Modelo Pro):** Para gerar 1 manual de 5 páginas, o custo é de **aproximadamente € 0,04**.
*   **Para a Liderança:** "Produzir **100 manuais** de alta qualidade custaria cerca de **€ 3,70**." (usando o modelo mais caro e de melhor raciocínio).

### 3. Qual o Limite Máximo Suportado para Vídeo/Áudio? ⏳
O limite aqui é mais técnico e está atrelado à infraestrutura de baixo custo que escolhemos.

*   **Limite Prático Atual (com Azure App Service B1):** Vídeos de até **45-60 minutos** (aproximadamente 500MB).
    *   **Justificativa:** Nosso servidor (1 Core, 1.7GB RAM) pode demorar bastante para transcrever vídeos muito longos, e pode haver "timeout" na requisição ou falta de memória durante o processo.
*   **Para Vídeos Muito Longos (>1h):**
    *   **Recomendação:** A estratégia seria usar uma **Azure Function** para a transcrição (paga por uso, escala automaticamente) ou aumentar o plano do App Service (o que aumentaria o custo fixo mensal).

### 4. 1 Milhão de Tokens: O que representa? 💡
Tokens são a "moeda" da IA.

*   **1 Milhão de Tokens de Entrada:**
    *   **Vídeo (transcrição):** Representa aproximadamente **1 hora** de vídeo/áudio (se o áudio fosse enviado diretamente para a IA para ser "ouvido", o que não fazemos).
    *   **Texto:** Equivale a cerca de **700.000 palavras** (aproximadamente 1.400 páginas de texto).
*   **1 Milhão de Tokens de Saída:**
    *   Equivale a gerar aproximadamente **2.000 manuais** completos, cada um com ~5 páginas de conteúdo.

---

## 🚀 Conclusão Final

O Aido é uma solução de **alto valor com custo marginal baixíssimo**. O principal investimento é na **disponibilidade contínua do servidor (€ 12/mês)** e o custo da inteligência (Gemini) é de **centavos por manual**. Esta análise detalhada mostra que a ferramenta é **economicamente sustentável** e **altamente escalável** para o uso do time, com opções claras de expansão para maior volume ou vídeos mais longos no futuro, mantendo a responsabilidade com o compliance de dados.
