<div align="center">

<picture><source media="(max-width: 600px)" srcset="assets/m/header.svg"><img src="assets/header.svg" width="100%" alt="Germano Staruck — Product Engineer · Forward Deployed Engineer · IA & Automação · Desenvolvedor e operador do Columba · Porto Alegre, RS · Disponível para projetos"/></picture>

<picture><source media="(max-width: 600px)" srcset="assets/m/label-impacto.svg"><img src="assets/label-impacto.svg" width="100%" alt="Impacto"/></picture>
<picture><source media="(max-width: 600px)" srcset="assets/m/stats.svg"><img src="assets/stats.svg" width="100%" alt="4 produtos no ar, sendo 2 em produção e 2 em beta · 1.400+ testes automatizados · Lighthouse 97 · no mercado de IA desde 2024"/></picture>

<picture><source media="(max-width: 600px)" srcset="assets/m/label-projetos.svg"><img src="assets/label-projetos.svg" width="100%" alt="Projetos"/></picture>

<a href="https://columba.com.br"><img src="assets/card-columba.svg" alt="Columba — em produção: automação de atendimento no WhatsApp com fluxos visuais e IA. Desenvolvo e opero a plataforma. Abrir o site."/></a>
<a href="https://archibuilder.vercel.app"><img src="assets/card-archibuilder.svg" alt="Archibuilder — no ar: micro-SaaS 3D white-label. Abrir o site."/></a>
<a href="https://github.com/yStaruck/kitsura-guard"><img src="assets/card-kitsura-guard.svg" alt="Kitsura Guard — beta: segurança, limpeza e otimização do Windows. Abrir o repositório."/></a>
<a href="https://github.com/yStaruck/vozen"><img src="assets/card-vozen.svg" alt="Vozen — em desenvolvimento: áudio de estúdio para o microfone, em Rust. Abrir o repositório."/></a>
<a href="https://github.com/yStaruck/orquestra-vitrine"><img src="assets/card-orquestra.svg" alt="Orquestra — em desenvolvimento: orquestrador de agentes de código que roda tarefas em paralelo, cada uma em seu worktree Git. Rust, Tauri e React. Abrir a página do projeto."/></a>
<a href="https://github.com/yStaruck/crypto-vitrine"><img src="assets/card-crypto.svg" alt="Crypto — em desenvolvimento: mesa de agentes que acompanha centenas de criptomoedas com preços ao vivo e dinheiro fictício. Abrir a página do projeto."/></a>
<a href="https://github.com/yStaruck/kitsura-veil"><img src="assets/card-kitsura-veil.svg" alt="Kitsura Veil — beta: conexões, exposição e VPN WireGuard no Windows. Abrir o repositório."/></a>
<a href="https://www.linkedin.com/in/germano-staruck-0274a4333/"><img src="assets/card-sob-medida.svg" alt="Projetos sob medida: apps desktop, SaaS, automações e agentes de IA. Conversar no LinkedIn."/></a>

<picture><source media="(max-width: 600px)" srcset="assets/m/label-trajetoria.svg"><img src="assets/label-trajetoria.svg" width="100%" alt="Trajetória e stack"/></picture>

<img src="assets/journey.svg" alt="Trajetória: hoje, desenvolvedor e operador do Columba; desde 2024, IA aplicada e engenharia de prompt; antes, CollaborAI (BU da SevenTi); início no NOC da SevenTi, redes e infraestrutura."/>
<img src="assets/stack.svg" alt="Stack: Rust, C#/.NET, PowerShell, Tauri; TypeScript, Next.js, React, three.js; Supabase, PostgreSQL, Vercel; LLMs, agentes, n8n, Docker, AWS; redes, monitoramento, Linux, CI."/>

<picture><source media="(max-width: 600px)" srcset="assets/m/label-engenharia.svg"><img src="assets/label-engenharia.svg" width="100%" alt="Engenharia na prática"/></picture>

</div>

| Área | O que eu faço e onde está aplicado |
|---|---|
| **Sistemas e Windows** | Rust, C#/.NET e PowerShell; API do Windows, serviços elevados com o mínimo de privilégio, instaladores que desfazem tudo se algo falha<br><sub>Kitsura Guard · Kitsura Veil</sub> |
| **Redes e segurança** | WireGuard, DNS criptografado, filtros de firewall (WFP), portas expostas, segredos cifrados com a proteção do Windows<br><sub>Kitsura Veil</sub> |
| **SaaS multi-cliente** | Next.js, React, Supabase e PostgreSQL com isolamento por linha (RLS), testado para que um cliente nunca veja o outro<br><sub>Archibuilder</sub> |
| **3D na web** | three.js, WebGL e Blender por script; geometria em metros, orçamento de desempenho e alternativa acessível<br><sub>Archibuilder · Kitsura</sub> |
| **IA aplicada** | Agentes em paralelo, modelos locais, avaliação com tarefas medidas, custo por tarefa e revisão humana antes de mesclar<br><sub>Orquestra · Columba</sub> |
| **Dados e experimentos** | Hipótese registrada antes do teste, período final lacrado, comparação com o acaso, taxas e ativos que saíram do mercado<br><sub>Crypto</sub> |
| **Áudio em tempo real** | Processamento de sinal, captura de baixa latência, redução de ruído e equalização<br><sub>Vozen</sub> |
| **Automação e operação** | Node.js, n8n, WhatsApp, Docker, monitoramento e suporte a quem usa<br><sub>Columba</sub> |

**Cursos concluídos** (Udemy)

| Tema | Curso |
|---|---|
| **Redes** | Arquitetura de Redes, com Gabriel Torres |
| **Nuvem** | Computação em Nuvem Amazon AWS para Iniciantes<br>Preparatório AWS Cloud Practitioner (CLF-C02)<br>Preparatório AWS Solutions Architect Associate, com Stephane Maarek |
| **IA** | Preparatório AWS AI Practitioner (AIF-C01)<br>Machine Learning A-Z: ML, DL e IA com AWS, Python e R<br>Dify<br>Aplicações de IA com Langflow e LangChain |
| **Suporte e segurança** | Preparatório CompTIA A+ Core 1 (220-1201)<br>Preparatório CompTIA Security+ (SY0-801) |

<details>
<summary><b>Cada projeto por dentro</b></summary>

<br>

| Projeto | Problema | Decisão técnica de que me orgulho |
|---|---|---|
| **[Archibuilder](https://archibuilder.vercel.app)** | Quem vende projeto precisa mostrar o resultado antes de fechar | O domínio 3D é TypeScript puro, sem React nem three.js: quantitativos e plano de corte saem da mesma geometria que aparece na tela |
| **[Kitsura Guard](https://github.com/yStaruck/kitsura-guard)** | Limpadores apagam primeiro e explicam depois | Toda ação tem duas fases: analisar e revisar, depois aplicar. Arquivos vão para a Lixeira e ameaças para a quarentena |
| **[Kitsura Veil](https://github.com/yStaruck/kitsura-veil)** | Pouca gente sabe quem fala com o próprio PC | Se a VPN cai, a internet fecha em vez de expor a conexão. O aplicativo roda sem administrador; só uma ponte pequena é elevada |
| **[Orquestra](https://github.com/yStaruck/orquestra-vitrine)** | Vários agentes no mesmo código se atropelam | Cada tarefa ganha a própria worktree Git e nada entra na branch principal sem decisão humana |
| **[Crypto](https://github.com/yStaruck/crypto-vitrine)** | Quase todo robô mostra só o resultado bom | O estudo é publicado mesmo quando reprova. As estratégias testadas não provaram vantagem, então o dinheiro real segue bloqueado |
| **[Vozen](https://github.com/yStaruck/vozen)** | Voz ruim em jogos e reuniões | Motor de áudio em Rust, leve, feito para rodar ao vivo ao lado do jogo |
| **[Columba](https://columba.com.br)** | Atendimento no WhatsApp que não escala | Fluxos visuais com IA, em produção, com quem desenvolve também operando |

</details>

<details>
<summary><b>Como eu trabalho</b></summary>

<br>

- **Entender antes de codar.** Critério de pronto escrito antes, uma frente por vez, decisões registradas com motivo e caminho de volta.
- **Provar, não prometer.** Testes, análise estática, medição de desempenho e uso real antes de dizer que está pronto.
- **Segurança desde o início.** Menor privilégio, segredos fora do código e nada destrutivo sem confirmação.
- **Comunicação clara.** Traduzo o técnico para quem decide e levo o que ouço do cliente de volta para o produto.
- **Estudo constante.** Reconstruo tecnologias para entendê-las por dentro, com guias como o [build-your-own-x](https://github.com/codecrafters-io/build-your-own-x).

</details>

<div align="center">

<picture><source media="(max-width: 600px)" srcset="assets/m/label-contato.svg"><img src="assets/label-contato.svg" width="100%" alt="Contato: aberto a vagas, parcerias e investimento"/></picture>

<a href="mailto:staruckgermano@gmail.com"><picture><source media="(max-width: 600px)" srcset="assets/m/btn-email.svg"><img src="assets/btn-email.svg" width="49%" alt="E-mail: staruckgermano@gmail.com"/></picture></a>
<a href="https://www.linkedin.com/in/germano-staruck-0274a4333/"><picture><source media="(max-width: 600px)" srcset="assets/m/btn-linkedin.svg"><img src="assets/btn-linkedin.svg" width="49%" alt="LinkedIn: Germano Staruck"/></picture></a>
<a href="https://www.instagram.com/_staruck/"><picture><source media="(max-width: 600px)" srcset="assets/m/btn-instagram.svg"><img src="assets/btn-instagram.svg" width="49%" alt="Instagram: @_staruck"/></picture></a>
<picture><source media="(max-width: 600px)" srcset="assets/m/btn-discord.svg"><img src="assets/btn-discord.svg" width="49%" alt="Discord: strxciess"/></picture>

</div>

<details>
<summary><b>English</b></summary>

<div align="center">

<picture><source media="(max-width: 600px)" srcset="assets/en/m/header.svg"><img src="assets/en/header.svg" width="100%" alt="Germano Staruck — Product Engineer · Forward Deployed Engineer · AI & Automation · Developer and operator of Columba · Porto Alegre, Brazil · Open to projects"/></picture>

<picture><source media="(max-width: 600px)" srcset="assets/en/m/label-impacto.svg"><img src="assets/en/label-impacto.svg" width="100%" alt="Impact"/></picture>
<picture><source media="(max-width: 600px)" srcset="assets/en/m/stats.svg"><img src="assets/en/stats.svg" width="100%" alt="4 live products, 2 in production and 2 in beta · 1,400+ automated tests · Lighthouse 97 · in the AI market since 2024"/></picture>

<picture><source media="(max-width: 600px)" srcset="assets/en/m/label-projetos.svg"><img src="assets/en/label-projetos.svg" width="100%" alt="Projects"/></picture>

<a href="https://columba.com.br"><img src="assets/en/card-columba.svg" alt="Columba — in production: WhatsApp customer-service automation with visual flows and AI. I build and run the platform. Open the site."/></a>
<a href="https://archibuilder.vercel.app"><img src="assets/en/card-archibuilder.svg" alt="Archibuilder — live: white-label 3D micro-SaaS. Open the site."/></a>
<a href="https://github.com/yStaruck/kitsura-guard"><img src="assets/en/card-kitsura-guard.svg" alt="Kitsura Guard — beta: Windows security, cleanup and optimization. Open the repository."/></a>
<a href="https://github.com/yStaruck/vozen"><img src="assets/en/card-vozen.svg" alt="Vozen — in development: studio-grade microphone audio, in Rust. Open the repository."/></a>
<a href="https://github.com/yStaruck/orquestra-vitrine"><img src="assets/en/card-orquestra.svg" alt="Orquestra — in development: an orchestrator for coding agents that runs tasks in parallel, each in its own Git worktree. Rust, Tauri and React. Open the project page."/></a>
<a href="https://github.com/yStaruck/crypto-vitrine"><img src="assets/en/card-crypto.svg" alt="Crypto — in development: a desk of agents tracking hundreds of cryptocurrencies with live prices and play money. Open the project page."/></a>
<a href="https://github.com/yStaruck/kitsura-veil"><img src="assets/en/card-kitsura-veil.svg" alt="Kitsura Veil — beta: connections, exposure and WireGuard VPN on Windows. Open the repository."/></a>
<a href="https://www.linkedin.com/in/germano-staruck-0274a4333/"><img src="assets/en/card-sob-medida.svg" alt="Custom projects: desktop apps, SaaS, automations and AI agents. Talk on LinkedIn."/></a>

<picture><source media="(max-width: 600px)" srcset="assets/en/m/label-trajetoria.svg"><img src="assets/en/label-trajetoria.svg" width="100%" alt="Journey and stack"/></picture>

<img src="assets/en/journey.svg" alt="Journey: now, developer and operator of Columba; since 2024, applied AI and prompt engineering; before, CollaborAI (a SevenTi business unit); started at the SevenTi NOC, networks and infrastructure."/>
<img src="assets/en/stack.svg" alt="Stack: Rust, C#/.NET, PowerShell, Tauri; TypeScript, Next.js, React, three.js; Supabase, PostgreSQL, Vercel; LLMs, agents, n8n, Docker, AWS; networking, monitoring, Linux, CI."/>

<picture><source media="(max-width: 600px)" srcset="assets/en/m/label-engenharia.svg"><img src="assets/en/label-engenharia.svg" width="100%" alt="Engineering in practice"/></picture>

</div>

| Area | What I do and where it is applied |
|---|---|
| **Systems and Windows** | Rust, C#/.NET and PowerShell; Windows API, least-privilege elevated helpers, installers that roll back on failure<br><sub>Kitsura Guard · Kitsura Veil</sub> |
| **Networks and security** | WireGuard, encrypted DNS, firewall filters (WFP), exposed ports, secrets encrypted with Windows data protection<br><sub>Kitsura Veil</sub> |
| **Multi-tenant SaaS** | Next.js, React, Supabase and PostgreSQL with row-level security, tested so one tenant never sees another<br><sub>Archibuilder</sub> |
| **3D on the web** | three.js, WebGL and scripted Blender; geometry in meters, performance budgets and an accessible fallback<br><sub>Archibuilder · Kitsura</sub> |
| **Applied AI** | Parallel agents, local models, measured evaluations, cost per task and human review before merging<br><sub>Orquestra · Columba</sub> |
| **Data and experiments** | Hypotheses registered before testing, a sealed final period, comparison with chance, fees and delisted assets<br><sub>Crypto</sub> |
| **Real-time audio** | Signal processing, low-latency capture, noise suppression and equalization<br><sub>Vozen</sub> |
| **Automation and operations** | Node.js, n8n, WhatsApp, Docker, monitoring and user support<br><sub>Columba</sub> |

**Completed courses** (Udemy): Network Architecture (Gabriel Torres) · AWS Cloud for Beginners · Machine Learning A-Z · Dify · AI apps with Langflow and LangChain · exam-prep courses for AWS Cloud Practitioner, AWS Solutions Architect Associate, AWS AI Practitioner, CompTIA A+ Core 1 and CompTIA Security+.

**How I work:** I define "done" before coding, prove results with tests and measurements, start from least privilege, and explain technical trade-offs in plain language.

<div align="center">

<picture><source media="(max-width: 600px)" srcset="assets/en/m/label-contato.svg"><img src="assets/en/label-contato.svg" width="100%" alt="Contact: open to roles, partnerships and investment"/></picture>

<a href="mailto:staruckgermano@gmail.com"><picture><source media="(max-width: 600px)" srcset="assets/en/m/btn-email.svg"><img src="assets/en/btn-email.svg" width="49%" alt="E-mail: staruckgermano@gmail.com"/></picture></a>
<a href="https://www.linkedin.com/in/germano-staruck-0274a4333/"><picture><source media="(max-width: 600px)" srcset="assets/en/m/btn-linkedin.svg"><img src="assets/en/btn-linkedin.svg" width="49%" alt="LinkedIn: Germano Staruck"/></picture></a>
<a href="https://www.instagram.com/_staruck/"><picture><source media="(max-width: 600px)" srcset="assets/en/m/btn-instagram.svg"><img src="assets/en/btn-instagram.svg" width="49%" alt="Instagram: @_staruck"/></picture></a>
<picture><source media="(max-width: 600px)" srcset="assets/en/m/btn-discord.svg"><img src="assets/en/btn-discord.svg" width="49%" alt="Discord: strxciess"/></picture>

</div>

**Germano Staruck**: product engineer and forward deployed engineer focused on AI and automation, based in Porto Alegre, Brazil. I build products end to end, from native desktop apps in **Rust** and **C#** to cloud SaaS with **Next.js** and **Supabase**. My background is infrastructure: I started at the SevenTi NOC and later joined CollaborAI, one of the company's business units. I've worked in applied AI since 2024 and I've won AI hackathons. Reach me by [e-mail](mailto:staruckgermano@gmail.com) or on [LinkedIn](https://www.linkedin.com/in/germano-staruck-0274a4333/).

</details>
