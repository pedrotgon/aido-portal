# Aido - Automação Inteligente de Documentos

**Bem-vindo ao Aido!**

O Aido é uma ferramenta inteligente que ajuda você a transformar vídeos, gravações de reuniões ou textos brutos em **documentos oficiais formatados** (manuais, relatórios) automaticamente.

Ele "assiste" ao vídeo, entende o que foi feito, escreve um manual técnico profissional e pode até traduzi-lo para Inglês, Alemão ou Espanhol — tudo em segundos.

---

## 🚀 Comece Aqui: Guia Rápido para Usuários

Se você quer apenas usar o Aido, o caminho mais fácil é através do **GitHub Codespaces** (um computador na nuvem).

### 1. Acessar o Sistema
1.  No topo desta página, clique no botão verde **"<> Code"**.
2.  Selecione a aba **"Codespaces"**.
3.  Clique no botão verde **"Create codespace on main"**.
4.  Aguarde o carregamento (pode levar alguns minutos na primeira vez).

### 2. Configurar (Apenas na primeira vez)
Quando a tela carregar, você verá um terminal na parte inferior. Copie e cole os comandos abaixo (um bloco por vez) e aperte **Enter**:

**Passo A: Instalar o motor de áudio**
```bash
sudo apt-get update && sudo apt-get install -y ffmpeg
```

**Passo B: Configurar o Cérebro (Python)**
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r antigravidade/backend/requirements.txt
```

**Passo C: Configurar a Senha (API Key)**
```bash
cp antigravidade/.env.example antigravidade/.env
```
Depois, edite `antigravidade/.env` e defina ao menos:
```env
GOOGLE_API_KEY=sua_chave_aqui
```

**Passo D: Configurar a Tela**
```bash
cd antigravidade/ui
npm install
```

### 3. Ligar o Aido
Abra dois terminais:

**Terminal 1 (Backend):**
```bash
# Volte para a raiz se precisar: cd ../..
source .venv/bin/activate
uvicorn antigravidade.backend.app.server:app --reload --host 0.0.0.0 --port 8000
```

**Terminal 2 (Frontend):**
```bash
cd antigravidade/ui
npm run dev -- --host
```

Clique no link **Local Address** na aba "PORTS" para abrir o site.

---

## 📖 Como Usar o Aido no Dia a Dia

1.  **Dashboard:** Clique em **"Novo Documento"**.
2.  **Preencha os Dados:**
    *   **Título:** Nome do seu manual.
    *   **Mídia:** Envie seu vídeo (`.mp4`) ou áudio (`.mp3`).
    *   **Template (Opcional):** Se tiver um modelo Word (`.docx`) da Bosch, use-o. Se não, o Aido usará o padrão.
    *   **Idioma:** Escolha a língua final do documento (Português, Inglês, Alemão, Espanhol).
    *   **Instruções:** Dê dicas extras (ex: "Seja breve", "Foque na segurança").
3.  **Gerar:** Clique em **"Iniciar Pipeline"** e veja a mágica acontecer.
4.  **Baixar:** Quando terminar, clique em **"Download DOCX"** para salvar o arquivo no seu computador e editar no Word se necessário.

---

## 💻 Para Desenvolvedores (Instalação Local)

Consulte o arquivo `STARTUP_GUIDE.md` na pasta `antigravidade` para instruções detalhadas de desenvolvimento local e arquitetura.

### Estrutura do Projeto
*   `antigravidade/backend`: Servidor Python, Agentes ADK, Whisper.
*   `antigravidade/ui`: Interface React, Tailwind, TypeScript.
*   `docs/`: Documentação técnica detalhada.
