---
name: readme-completo
description: Cria, reescreve ou atualiza o README.md de um projeto de software a partir do código real, com visão geral por funcionalidade, galeria de telas, stack, pré-requisitos, passo a passo para rodar, variáveis de ambiente, API, integrações, testes e licença. Use sempre que o usuário pedir para criar, gerar, melhorar, completar, revisar ou atualizar um README, documentar um repositório ou projeto, ou explicar no GitHub como rodar e configurar o projeto, mesmo que não diga "README completo".
---

# README completo

O objetivo é um README que responda, nesta ordem, às perguntas de quem abre o repositório: **o que é, como é, do que é feito, o que preciso ter, como rodo, como configuro, como uso**. Quem só quer conhecer o projeto para nas telas; quem vai rodar encontra tudo sem abrir o código.

O que separa um README bom de um genérico é a precisão. Cada porta, versão, comando, valor padrão e rota vem de um arquivo do projeto. Uma instrução errada custa mais ao leitor do que uma ausente, porque ele confia nela.

## Fluxo

### 1. Levantar os fatos

Liste os arquivos com `git ls-files` (rápido e já ignora `node_modules`). Sem git, percorra as pastas pulando dependências e builds. Leia, conforme existirem:

| Para escrever | Leia |
|---|---|
| Nome, descrição, comandos, versões | `package.json`, `pom.xml`, `build.gradle`, `pyproject.toml`, `go.mod`, `Cargo.toml`, `*.csproj`, `composer.json`, `Makefile` |
| Serviços, portas, como sobe | `docker-compose.yml`, `Dockerfile`, configuração de deploy e CI |
| Variáveis e padrões | `.env.example` **e** o código que lê a variável (`application.properties`, `settings.py`, `config.ts`...) |
| Rotas e acesso | controllers/rotas **e** a configuração de segurança (middlewares, anotações, matchers) |
| Funcionalidades | telas, serviços, casos de uso, agendadores, templates de e-mail, `docs/` |
| Contas de teste e dados iniciais | migrations e seeds |
| Regras com número (prazos, limites, tentativas) | constantes no código |
| Telas | pastas de imagens (`docs/`, `screenshots/`, `assets/`) |
| Licença e autoria | `LICENSE`, manifesto |
| Histórico e tom | README atual, READMEs de subpastas, `AGENTS.md`/`CONTRIBUTING.md`, `git log --oneline` |

Não abra nem copie valores de `.env` reais: use os `.env.example`. O script do passo 4 compara os `.env` com o README sem mostrar os valores.

Quando duas fontes discordam (o `.env.example` diz uma coisa e o código outra), vale o que o código faz. Anote a divergência para contar ao usuário; não corrija o código sem ele pedir.

### 2. Escolher as seções

Leia `references/modelo.md`: traz a ordem das seções, quando cada uma entra e o formato de cada uma. Inclua só o que o projeto tem. Uma biblioteca não precisa de galeria de telas; um CLI troca "API" por "Comandos". Seção vazia ou com "em breve" faz o projeto parecer abandonado.

Se já existe um README, preserve o que continua verdadeiro e o que só o usuário sabe (motivação, créditos, contatos, avisos). Se a mudança pedida é pontual, altere só o trecho e mantenha o estilo que já está lá.

Pergunte ao usuário apenas o que o repositório não responde e que muda o texto, como a licença quando não há `LICENSE`. Se puder seguir sem a resposta, siga, omita o item e avise no final.

### 3. Escrever

Escreva no idioma do README atual ou, se não houver, no idioma do usuário.

- **Comece pelo benefício.** O slogan e a introdução dizem o que a pessoa consegue fazer, não a tecnologia usada.
- **Funcionalidade = nome em negrito + comportamento concreto.** "Consulta a API X a cada 2 minutos e guarda o histórico", não "monitoramento robusto em tempo real". Adjetivos como "moderno", "poderoso" e "intuitivo" não informam nada.
- **Diga a consequência.** Em todo item opcional, conte o que acontece sem ele ("sem a chave, os e-mails aparecem só no log"). É isso que permite ao leitor decidir o que pular.
- **Avise antes do tropeço.** Primeira subida demorada, diferença no Windows, celular na mesma rede, opção que derruba o servidor se mal configurada: ponha o aviso junto do passo em que o problema acontece.
- **Comandos copiáveis**, em bloco com linguagem, com comentário curto alinhado quando o motivo não é óbvio.
- **Tabela para consultar, lista para ler, passos numerados só quando a ordem importa.**
- **Um fato, um lugar.** Aponte para a outra seção ou para o README da subpasta em vez de repetir, porque cópias se desatualizam.
- **Negrito só no que causa erro se passar despercebido** ou no nome do item.
- Sem emojis nos títulos nem fileira de badges, a menos que o projeto já use ou o usuário peça.

Segredos nunca entram, nem como exemplo. Credenciais de teste só entram se já estiverem versionadas numa seed ou migration, identificadas como de teste.

Não invente. Se um dado não está no repositório nem foi dito pelo usuário, deixe de fora e liste no final. Se faltam prints, não crie links para imagens inexistentes: omita a galeria e sugira quais telas capturar.

### 4. Verificar

Rode, a partir da pasta desta skill:

```bash
python3 scripts/verificar_readme.py <raiz-do-projeto>
```

Ele confere links e imagens locais (inclusive maiúsculas, que quebram no GitHub mas passam no Windows), âncoras, scripts `npm run`, variáveis documentadas contra os `.env.example` e contra os padrões do código, textos de modelo esquecidos e segredos. Corrija os **erros**. Cada **aviso** precisa de julgamento: pode ser uma omissão proposital.

O script não enxerga significado. Releia o README como alguém que acabou de clonar o projeto e confira à mão:

- cada rota e seu nível de acesso contra os controllers e a segurança;
- cada número (prazo, porta, limite, versão) contra a fonte;
- a sequência de comandos: a pasta atual está certa em cada `cd`? algum passo depende de outro não mencionado?

Rode os comandos se o ambiente permitir e for seguro. Senão, diga que não foram executados.

### 5. Entregar

Grave como `README.md` na raiz do projeto, salvo se o usuário pedir outro lugar. Resuma em poucas linhas: o que mudou, divergências encontradas entre código e configuração, o que ficou de fora por falta de informação e o que não foi testado.
