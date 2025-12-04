# Guia de Inicialização Técnica - Aido Antigravidade

Este guia é destinado a desenvolvedores e administradores de sistema que precisam rodar, manter ou depurar o Aido localmente.

## Visão Geral Técnica
O Aido é uma aplicação full-stack que utiliza uma arquitetura híbrida:
- **Backend:** Python (FastAPI) + Google ADK (Agentes) + FasterWhisper (Transcrição Local).
- **Frontend:** React (Vite) + TailwindCSS + Microsoft MSAL (Auth).
- **Dados:** Armazenamento local de arquivos (pode ser migrado para Azure Blob Storage) e persistência em memória (pode ser migrada para PostgreSQL).

## Pré-requisitos
- **Python 3.10+**
- **Node.js 18+**
- **FFmpeg** instalado e adicionado ao PATH do sistema.
- **Chave de API do Google Gemini** (AI Studio).

## Instalação Local (Windows)

1.  **Clone o repositório:**
    ```powershell
    git clone https://github.com/pedrotgon/Aido.git
    cd Aido
    ```

2.  **Configurar Backend:**
    ```powershell
    # Criar ambiente virtual
    python -m venv .venv
    .venv\Scripts\activate

    # Instalar dependências
    pip install -r antigravidade/requirements.txt
    ```

3.  **Configurar Variáveis de Ambiente:**
    Crie um arquivo `.env` na pasta `antigravidade/` com o seguinte conteúdo:
    ```env
    GOOGLE_API_KEY=sua_chave_aqui
    # Opcional: Configurações do Azure AD se for usar login real
    # AZURE_CLIENT_ID=...
    # AZURE_TENANT_ID=...
    ```

4.  **Configurar Frontend:**
    ```powershell
    cd antigravidade/ui
    npm install
    ```

## Execução

Utilize dois terminais separados (ou abas):

**Terminal 1 - Backend:**
```powershell
# Na raiz do projeto, com .venv ativado
cd antigravidade/backend
python -m app.server
# O servidor iniciará em http://localhost:8000
```

**Terminal 2 - Frontend:**
```powershell
# Na raiz do projeto
cd antigravidade/ui
npm run dev
# O frontend iniciará em http://localhost:3000
```

## Testes e Verificação

*   **Rodar Testes Automatizados:**
    ```powershell
    # Na raiz do projeto
    python -m pytest antigravidade/backend/tests/test_integration_real_live.py
    ```
*   **Verificar Logs:** O backend exibe logs detalhados no terminal, incluindo o progresso da transcrição e os "pensamentos" dos agentes ADK.

## Solução de Problemas Comuns

*   **Erro de FFmpeg:** Se a transcrição falhar imediatamente, verifique se `ffmpeg -version` funciona no seu terminal.
*   **Tela Branca no Frontend:** Verifique o console do navegador (F12). Erros de conexão com `localhost:8000` indicam que o backend não está rodando ou foi bloqueado por firewall.
*   **Erro de Permissão (Windows):** Execute o terminal como Administrador se tiver problemas para escrever nas pastas `data/`.