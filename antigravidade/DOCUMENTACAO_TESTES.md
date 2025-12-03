# 🧪 Guia Definitivo dos Testes do Aido

Olá! 👋 Bem-vindo ao mundo dos testes do **Aido**. Pense neste documento como o manual de instrução de um carro super moderno. Antes de colocar o carro na estrada (produção), precisamos checar os freios, o motor e até o ar-condicionado. É exatamente isso que nossos testes fazem com o nosso software!

Aqui, vamos desvendar o que são, por que existem e como funcionam os testes que garantem a qualidade do nosso projeto.

---

## 🧩 O Que São Esses Testes e Por Que Precisamos Deles?

Imagine que você está montando uma **fábrica de bolos** 🍰.

1.  **Testes Unitários (Unit Tests):** É como provar apenas o **glacê** antes de colocá-lo no bolo. Queremos saber se o glacê está doce o suficiente sozinho. No código, testamos pequenas pecinhas isoladas (uma função, um cálculo) para ver se funcionam sozinhas.
2.  **Testes de Integração (Integration Tests):** É como verificar se a **batedeira** consegue misturar os ovos e a farinha corretamente. As peças funcionam juntas? No código, testamos se o nosso sistema consegue conversar com o Google (IA) ou salvar um arquivo no computador.
3.  **Testes de Ponta a Ponta (E2E - End-to-End):** É como chamar um cliente para **comer o bolo inteiro**. Desde o pedido no balcão até a última garfada. No código, simulamos uma pessoa real usando o sistema: fazendo login, enviando um vídeo e recebendo o manual pronto.

---

## 📂 Onde Eles Vivem? (Mapa do Tesouro)

Todos os nossos guardiões da qualidade moram na pasta:
`antigravidade/backend/tests/`

Aqui estão os arquivos mais importantes e o que cada um faz:

### 1. 🚀 Testes de Histórias de Usuário (`test_full_user_stories.py`)
*   **O que é:** Este é o teste "Vida Real". Ele garante que as principais promessas que fizemos ao usuário estão sendo cumpridas.
*   **O que ele testa:**
    *   **História A:** O usuário envia um vídeo 🎥 -> O sistema devolve um manual DOCX.
    *   **História B:** O usuário envia um áudio 🎤 + instruções -> O sistema entende e cria o manual.
    *   **História C:** O usuário digita apenas texto ✍️ -> O sistema cria o manual.
*   **Por que é importante:** Se este teste falhar, significa que o usuário não consegue usar o sistema para o básico!

### 2. 🖱️ Testes de Interação (`test_user_interactions.py`)
*   **O que é:** O teste do "Vai e Vem".
*   **Analogia:** Imagine jogar tênis 🎾. Você saca (envia arquivo), o outro lado devolve (processa), você rebate (edita o texto), e o jogo continua.
*   **O que ele testa:**
    *   Upload do arquivo.
    *   Acompanhamento do progresso (aquela barrinha de % carregando).
    *   O momento que o usuário clica em "Salvar" e edita o texto.
    *   Se, ao recarregar a página, o texto editado continua lá (memória).

### 3. 🔌 Testes de Integração Real (`test_integration_real_live.py`)
*   **O que é:** O teste "Sem Mentirinhas".
*   **O Segredo:** Muitos testes usam "dublês" (mocks) para fingir que estão trabalhando. Este aqui NÃO! Ele usa a IA de verdade, cria arquivos de verdade no seu disco rígido.
*   **Para que serve:** Para ter certeza absoluta de que, quando formos para o mundo real, as conexões (fios) não estão cortadas.

### 4. 🛠️ Testes de Ferramentas (`test_01...`, `test_05...`)
*   **O que são:** Testes focados nas ferramentas específicas do nosso cinto de utilidades.
*   **Exemplos:**
    *   `test_01_transcription.py`: Testa APENAS se o ouvido do sistema (Whisper) está funcionando.
    *   `test_05_write_docx.py`: Testa APENAS se o sistema sabe escrever um arquivo Word sem erros.

---

## 📊 Tabela Resumo para a Equipe de TI

| Arquivo | Tipo de Teste | O que Valida? | Nível de Criticidade |
| :--- | :--- | :--- | :--- |
| `test_full_user_stories.py` | **E2E (Ponta a Ponta)** | Fluxos completos de uso (Vídeo/Texto -> Manual). | 🔥 Altíssima |
| `test_user_interactions.py` | **E2E / API** | Ciclo de vida da interface (Upload, Edição, Persistência). | 🔥 Altíssima |
| `test_integration_real_live.py` | **Integração** | Conexão real com IA (Gemini) e Sistema de Arquivos. | 🟠 Alta |
| `test_01_transcription.py` | **Unidade / Ferramenta** | Funcionamento do motor de transcrição (Whisper). | 🟡 Média |
| `test_05_write_docx.py` | **Unidade / Ferramenta** | Geração correta de arquivos `.docx`. | 🟡 Média |

---

## 💡 Conclusão do Tutor

Ter essa bateria de testes é como ter um **seguro de vida** para o software.

*   **Confiança:** Podemos mudar o código para deixá-lo mais bonito ou rápido sem medo de quebrar o que já funciona.
*   **Rapidez:** Se algo quebrar, o teste nos avisa em segundos exatamente onde foi, economizando horas de caça ao erro.
*   **Qualidade:** Garante que o usuário final (seu cliente) receba sempre um produto que funciona como prometido.

Espero que este guia tenha iluminado o caminho! Se tiver dúvidas, é só chamar! 🌟
