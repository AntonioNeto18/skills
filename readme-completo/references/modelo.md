# Modelo de seções

A ordem vai de "conhecer" para "operar". Os trechos abaixo são de um projeto fictício (app de hortas "Regador"): copie o formato, nunca o conteúdo.

**Sumário:** Cabeçalho · Sobre · Telas · Tecnologias · Pré-requisitos · Como rodar · Configuração · Contas de teste · API ou Comandos · Integrações · Testes · Licença · Adaptações

| Seção | Entra quando |
|---|---|
| Cabeçalho, Sobre, Tecnologias, Como rodar | Sempre |
| Telas | Há interface e há imagens no repositório |
| Pré-requisitos | Há algo a instalar além do gerenciador de pacotes |
| Configuração | Há variáveis de ambiente ou arquivo de configuração |
| Contas de teste | Uma seed ou migration cria usuários |
| API / Comandos / Uso | O projeto expõe rotas, CLI ou biblioteca |
| Integração (uma seção por integração complexa) | Exige passos fora do repositório ou tem regras próprias |
| Testes | Existem testes ou verificações |
| Licença | Há `LICENSE` ou o usuário informou |

## Cabeçalho

Logo (se existir), nome, slogan de uma frase e autoria, centralizados. O slogan junta as duas ou três coisas que o usuário final ganha.

```markdown
<p align="center">
  <img src="docs/logo.png" alt="Regador" width="96" />
</p>

<h1 align="center">Regador</h1>

<p align="center">
  Agenda de rega por planta, alerta quando a previsão é de chuva e histórico do que já foi colhido.
</p>

<p align="center">
  Nome do autor
</p>

---
```

## Sobre o projeto

Uma frase com o problema resolvido e, em seguida, a lista de funcionalidades. Funcionalidade simples ocupa uma linha; a que tem várias partes vira sublista. Agrupe pelo que o usuário faz, não pelos módulos do código. Inclua as regras que diferenciam o produto.

```markdown
O Regador junta em um só app o que a horta precisa no dia:

- **Previsão do tempo:** o backend consulta a API [Exemplo](https://example.com) a cada hora e adia a rega se for chover.
- **Plantas:**
  - cadastro com foto, espécie e canteiro;
  - busca e filtro por "precisa de água hoje".
```

Depois da lista: **uma** linha com as 3 ou 4 melhores telas, um link para a galeria e os links da documentação em `docs/`, cada um com o que o leitor encontra lá.

```markdown
Todas as telas estão em [Telas](#telas).

**Documentação:**
- [Diagrama de classes](docs/diagrama-de-classes.md): domínio do backend.
```

## Telas

Agrupe por fluxo (`###`), em tabelas de até 4 colunas, com largura igual e legenda que diga o **estado** mostrado ("Lista vazia", "Login com erro"). Inclua estados vazios, de erro e de administrador, porque mostram o cuidado do projeto. E-mails e notificações também são telas.

```markdown
### Plantas

| Lista | Sem plantas | Detalhe |
|:---:|:---:|:---:|
| <img src="docs/telas/lista.png" alt="Lista de plantas" width="180" /> | <img src="docs/telas/lista-vazia.png" alt="Lista sem plantas" width="180" /> | <img src="docs/telas/detalhe.png" alt="Detalhe da planta" width="180" /> |
```

Use cerca de 180 px para celular e 400 px, com 2 colunas, para telas de computador.

## Tecnologias

Tabela por parte do sistema, com link para a pasta e versão major do que importa. Cite a finalidade entre parênteses quando o nome não a revela: `Spring Security (JWT)`. Liste o que define o projeto, não todas as dependências.

```markdown
| Parte | Stack |
|---|---|
| **Backend** ([`backend/`](backend)) | Python 3.13, FastAPI, SQLAlchemy, Alembic (migrations) |
| **Banco** | PostgreSQL 17 |
```

Em seguida, o nome da arquitetura (só se o código a segue de fato) e uma árvore comentada de um ou dois níveis:

```
backend/app
├── domain/   # entidades e regras de rega (sem dependência de framework)
├── services/ # casos de uso
└── api/      # rotas HTTP e tratamento de erros
```

## Pré-requisitos

Duas tabelas. A primeira, de ferramentas, com a coluna **Para quê**, que deixa claro quem precisa de cada uma:

```markdown
| Ferramenta | Versão | Para quê |
|---|---|---|
| [Docker](https://www.docker.com) | 24+ | Banco e, na opção 1, o projeto inteiro |
| [Python](https://www.python.org) | **3.13+** | Rodar o backend fora do Docker |
```

A segunda, de contas e chaves externas, com a coluna **Sem ela**. Confirme no código o que de fato acontece quando a chave falta.

```markdown
| Serviço | Variável | Sem ela |
|---|---|---|
| [Exemplo](https://example.com) | `CLIMA_API_KEY` | A rega nunca é adiada pela chuva |
```

## Como rodar

1. Clonar.
2. **Opção 1**, o caminho mais curto (geralmente Docker), marcada como recomendada. Depois do comando, uma tabela com serviço, porta e o que é; como abrir em cada plataforma; comandos úteis (logs, reiniciar, parar), dizendo se parar apaga dados.
3. **Opção 2**, cada parte na máquina, em um bloco com etapas comentadas e a variante de Windows quando muda.
4. Build de produção ou distribuição, se houver, em passos numerados.

```bash
# 1. Banco (só ele no Docker)
docker compose up -d db

# 2. Backend (http://localhost:8000)
cd backend
cp .env.example .env
uvicorn app.main:app --reload
```

Uma única forma de rodar não precisa de "Opção 1". Termine com o sinal de que deu certo: a URL que abre ou a mensagem que aparece. Dicas de plataforma vão em citação (`> **Dica:** ...`).

## Configuração

Explique onde ficam os `.env` e como criá-los. Uma subseção por arquivo, dizendo quem o usa. Com muitas variáveis, agrupe na própria tabela com uma linha em negrito:

```markdown
| Variável | Padrão | Descrição |
|---|---|---|
| **Banco** | | |
| `DB_HOST` / `DB_PORT` | `localhost` / `5432` | Endereço do PostgreSQL |
| **Clima** | | |
| `CLIMA_API_KEY` | *(vazio)* | **Preencha** para adiar a rega em dias de chuva |
| `CLIMA_INTERVALO` | `PT1H` | Intervalo entre consultas (ISO-8601) |
```

- **Padrão** é o valor que o código usa sem a variável. Se o `.env.example` traz outro, informe o do código e avise o usuário da divergência.
- A descrição diz o efeito, a unidade ou formato e os valores aceitos.
- Marque o que trocar em produção, o que expõe dado ao cliente (`NEXT_PUBLIC_`, `VITE_`, `EXPO_PUBLIC_`) e a combinação que impede o sistema de subir.
- Diga o que fazer depois de alterar, se for preciso reiniciar ou reconstruir.

## Contas de teste

Tabela com e-mail e senha, a migration ou seed que as cria, o que a conta libera e como promover outra. Deixe claro que é só para teste.

## API, Comandos ou Uso

**API:** link da documentação interativa, prefixo comum e tabela por recurso com a coluna **Acesso** (Público, Logado, Administrador). Agrupe os métodos do mesmo recurso; o Swagger cobre os detalhes. Feche com a forma de autenticar.

```markdown
| Recurso | Endpoints | Acesso |
|---|---|---|
| Plantas | `GET`, `POST /plantas` · `PUT`, `DELETE /plantas/{id}` | Logado (só as próprias) |
```

Abaixo, em lista, as regras que o contrato não mostra: validade, limite de tentativas, respostas propositalmente genéricas por segurança.

**CLI:** tabela de comandos e opções, com um exemplo real de entrada e saída.
**Biblioteca:** instalação e o menor exemplo que funciona, antes de qualquer referência.

## Integrações

Uma seção para cada integração que exige trabalho fora do repositório (push, pagamento, login social), em três partes: **o que faz** e quando dispara; **como se comporta** em falha, repetição e expiração; **como configurar**, em passos numerados com o caminho exato dos menus. Diga quais arquivos gerados não podem ir para o git.

## Testes

Um bloco com os comandos por parte do projeto e o que cada um verifica.

## Licença

Nome com link para `LICENSE` e, em uma ou duas frases, o que ela permite e exige. Se restringe uso comercial, diga isso claramente e informe o contato. Leia o arquivo: não deduza pela descrição do GitHub nem chame de "open source" uma licença que limita o uso. Termine com o copyright que está no arquivo.

## Adaptações

- **Projeto pequeno:** Cabeçalho, Sobre, Como rodar e Licença bastam. Não infle.
- **Monorepo:** o README da raiz cobre visão geral e como subir tudo; detalhes e problemas comuns ficam no README de cada parte, com link.
- **README da subpasta:** sem repetir a apresentação; foque em requisitos, execução, configuração, problemas comuns e scripts.
- **Mais de umas 400 linhas:** mova a seção mais longa para `docs/` e deixe um resumo com link.
