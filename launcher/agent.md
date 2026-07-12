# Contexto e Especificações: Aido Portal Launcher

## 1. O Conceito e o Comportamento do App
- **Objetivo:** Criar um aplicativo nativo para Mac (`Aido Portal.app`) que funcione como uma "caixinha de ignição" para ligar todo o ecossistema do Aido (Frontend, Backend e o Cloudflare Tunnel) com a mesma estética visual do sistema original.
- **Execução em Background:** Minimizar o app (`Command + M` ou `Command + H`) mantém ele rodando silenciosamente em segundo plano, preservando o servidor e o link ativos.
- **Encerramento Completo:** Fechar o aplicativo (pelo botão de fechar, `Command + W` ou `Command + Q`) obrigatoriamente mata e **encerra todos os processos filhos** (backend em Python, frontend e o túnel), garantindo que não restem processos órfãos consumindo memória.

## 2. Interface, Link e Senha (O 80/20 da Segurança)
- **Tela Final:** Após iniciar os serviços, o app exibe de forma clara e formatada o link público gerado pelo Cloudflare Quick Tunnel.
- **Autenticação (A Regra do 80/20):** Como o Cloudflare Access exigiria criar conta e gerenciar políticas, a solução escolhida foi gerar uma **senha própria temporária de sessão**. Essa senha é criada na hora e morre quando o aplicativo é fechado.
- **Cards e Botões:** O design separou o Link e a Senha em dois "cards" independentes (resolvendo um bug de sobreposição de textos). 
- **Interatividade:** O link é clicável (abre direto no navegador) e tanto o link quanto a senha possuem **botões de copiar independentes**, facilitando o compartilhamento separado (ex: pelo WhatsApp).

## 3. Detalhes Técnicos Implementados
- **Tecnologia:** Desenvolvimento nativo em **Swift** (`AidoPortalLauncher.swift`), mais leve que alternativas como Tauri/Electron. Acompanha script de build (`build-launcher.sh`).
- **Tema:** O app força o modo claro (Light Mode) para garantir que as fontes grafite fiquem sempre visíveis, independente do tema (claro/escuro) do macOS.
- **Portas Isoladas:** O launcher usa portas exclusivas (`3100` para o frontend e `8100` para o backend) para evitar conflitos caso o Aido já estivesse rodando pelo Terminal.

## 4. Estado Atual (Onde Paramos)
O aplicativo foi completamente implementado, compilado e assinado, ficando disponível no caminho:
`Developer/Aido/dist/Aido Portal.app`

O desenvolvimento parou no momento exato em que o `.app` seria aberto pela primeira vez para validação visual (renderização da tela) e testes da autenticação.

## 6. Validação Final (Sucesso)
- **Teste Local & Remoto:** O problema de travamento no motor local foi resolvido descartando a saída de texto padrão no launcher (`/dev/null`).
- O app passou por todas as etapas (verificação, motor local, segurança, túnel cloudflare).
- O pipeline do Aido (incluindo o Auditor Factual via Gemini) rodou perfeitamente até 100%, comprovado pela geração de um manual completo via interface remota acessada pelo túnel.
