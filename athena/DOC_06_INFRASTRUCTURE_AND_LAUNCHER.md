# Athena Doc 6: Infraestrutura, Launcher e Acesso Remoto

## 1. Visão Geral da Infraestrutura v1

Para tornar o Aido uma ferramenta de fácil acesso e que dispensa conhecimentos técnicos de quem a opera, toda a infraestrutura foi empacotada em uma arquitetura de inicialização simplificada (1-click).

O sistema Aido v1 roda localmente em um Mac, garantindo privacidade e processamento offline (via Faster-Whisper), mas precisa estar acessível para o usuário final através do celular (Mobile) de qualquer lugar. 

Para resolver isso de forma segura, criamos as seguintes soluções:

## 2. O Aido Portal Launcher (Aplicativo macOS)

Criamos um aplicativo nativo Swift chamado **Aido Portal.app**. A principal função dele é agir como o "maestro" da orquestração. 

Com apenas 1 clique no botão "Ligar Aido", ele realiza as seguintes tarefas em segundo plano (background):
1. **Inicia o Backend Python:** Roda o `uv` e liga a API (FastAPI) na porta 8100.
2. **Inicia o Frontend Web:** Roda o `npm` e liga o servidor Vite (React) na porta 3100.
3. **Inicia o Túnel Seguro:** Dispara o daemon do Cloudflare Tunnel.

A interface do Launcher é amigável e foca em dar um feedback visual imediato para o administrador, exibindo o status de inicialização, contador progressivo e o botão para copiar o link. Todos os caminhos de diretório são dinâmicos e adaptáveis ao computador do usuário final.

## 3. Acesso Remoto e Segurança (Cloudflare Tunnel)

Inicialmente projetado para rodar com Ngrok, o Aido v1 migrou para **Cloudflare Tunnel (trycloudflare.com)** pelas seguintes razões arquiteturais:
- Estabilidade de conexão e links gratuitos temporários.
- Geração de URLs seguras HTTPS (SSL) nativamente.
- O túnel Cloudflare funciona como um proxy reverso que expõe a porta `3100` (Frontend) de forma encriptada para a internet pública, sem precisar abrir portas (port-forwarding) no roteador da empresa ou lidar com configurações de firewall complexas.

## 4. O Fluxo de Conexão Mobile

Quando o engenheiro ou técnico precisa gravar o manual na fábrica/rua:
1. O administrador (no Mac) clica em **Ligar Aido** no Launcher.
2. O sistema aguarda o carregamento do túnel e gera uma URL única do Cloudflare (ex: `https://palavra-palavra.trycloudflare.com`).
3. O administrador copia essa URL com 1 clique e envia para o técnico via WhatsApp/Teams.
4. O técnico acessa o link pelo celular (iOS/Android), usando seu navegador padrão (Safari/Chrome). O site do Aido funcionará perfeitamente como uma PWA responsiva.
5. Quando o técnico gravar o áudio e enviar, a requisição passa pelo Cloudflare e cai direto no Backend local (Mac) para transcrição via Faster-Whisper.
6. Ao finalizar a operação, o administrador clica em **Desligar**, e o túnel é destruído imediatamente, revogando o acesso externo com segurança.
