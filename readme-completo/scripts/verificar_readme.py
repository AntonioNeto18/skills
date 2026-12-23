#!/usr/bin/env python3
"""Confere um README contra o projeto. Uso: verificar_readme.py <raiz> [--readme CAMINHO]

Só leitura. Sai com 1 se houver erros. Nunca imprime valores de arquivos .env.
"""
import argparse
import json
import os
import re
import subprocess
import sys
from urllib.parse import unquote

IGNORAR = {".git", "node_modules", "dist", "build", "target", "vendor", ".venv", "venv",
           ".next", ".expo", "__pycache__", ".gradle", ".idea", "coverage"}
EXT_CODIGO = (".properties", ".yml", ".yaml", ".java", ".kt", ".js", ".jsx", ".ts", ".tsx", ".mjs",
              ".cjs", ".py", ".go", ".rs", ".rb", ".php", ".cs", ".toml", ".json", ".sh", ".env.example")
IMAGENS = (".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg")
SEGREDOS = [
    ("chave privada", r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    ("chave AWS", r"\bAKIA[0-9A-Z]{16}\b"),
    ("chave Google", r"\bAIza[0-9A-Za-z_-]{35}"),
    ("token GitHub", r"\bgh[pousr]_[0-9A-Za-z]{36}"),
    ("token Slack", r"\bxox[abprs]-[0-9A-Za-z-]{10,}"),
    ("chave de API", r"\bsk-[0-9A-Za-z_-]{20,}"),
]


def git(raiz, *args):
    try:
        r = subprocess.run(["git", "-C", raiz, *args], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", timeout=60)
        return r.stdout if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def listar(raiz):
    # -co --exclude-standard: versionados e novos, sem os ignorados
    saida = git(raiz, "ls-files", "-co", "--exclude-standard", "-z", ".")
    if saida:
        return sorted({f for f in saida.split("\0") if f and os.path.exists(os.path.join(raiz, f))}), True
    achados = []
    for pasta, subs, nomes in os.walk(raiz):
        subs[:] = [s for s in subs if s not in IGNORAR]
        achados += [os.path.relpath(os.path.join(pasta, n), raiz).replace(os.sep, "/") for n in nomes]
    return sorted(achados), False


def ler(caminho):
    with open(caminho, encoding="utf-8", errors="replace") as f:
        return f.read()


def ler_env(texto):
    valores = {}
    for linha in texto.splitlines():
        m = re.match(r"\s*(?:export\s+)?([A-Za-z_]\w*)\s*=(.*)", linha)
        if m:
            valor = re.sub(r"\s+#.*$", "", m.group(2)).strip().strip("\"'")
            valores[m.group(1)] = "" if valor.startswith("#") else valor
    return valores


def ancora(titulo):
    t = re.sub(r"<[^>]+>|!?\[([^\]]*)\]\([^)]*\)", lambda m: m.group(1) or "", titulo)
    t = re.sub(r"[^\w\- ]", "", t.strip().lower())
    return t.replace(" ", "-")


def existe_exato(raiz, rel):
    """True, False ou 'caixa' (existe, mas com maiúsculas/minúsculas diferentes)."""
    atual, exato = raiz, True
    for parte in [p for p in rel.split("/") if p not in ("", ".")]:
        if parte == "..":
            atual = os.path.dirname(atual)
            continue
        try:
            nomes = os.listdir(atual)
        except OSError:
            return False
        if parte not in nomes:
            igual = [n for n in nomes if n.lower() == parte.lower()]
            if not igual:
                return False
            parte, exato = igual[0], False
        atual = os.path.join(atual, parte)
    return True if exato else "caixa"


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("raiz")
    ap.add_argument("--readme", help="caminho do README (padrão: <raiz>/README.md)")
    a = ap.parse_args()
    raiz = os.path.abspath(a.raiz)
    readme = os.path.abspath(a.readme or os.path.join(raiz, "README.md"))
    if not os.path.isfile(readme):
        sys.exit(f"README não encontrado: {readme}")
    texto = ler(readme)
    base = os.path.relpath(os.path.dirname(readme), raiz).replace(os.sep, "/")
    if base.startswith(".."):  # rascunho fora do projeto: links valem a partir da raiz
        base = "."
    arquivos, tem_git = listar(raiz)
    erros, avisos = [], []

    prosa = re.sub(r"^[ \t]*(```|~~~).*?^[ \t]*\1[ \t]*$", "", texto, flags=re.S | re.M)
    sem_codigo = re.sub(r"`[^`\n]*`", "", prosa)

    # Títulos e âncoras
    titulos = re.findall(r"^#{1,6}\s+(.+?)\s*#*$", prosa, re.M)
    html = [(n, re.sub(r"<[^>]+>", "", t)) for n, t in re.findall(r"<h([1-6])[^>]*>(.*?)</h\1>", prosa, re.S)]
    n_h1 = len(re.findall(r"^#\s", prosa, re.M)) + sum(n == "1" for n, _ in html)
    if n_h1 != 1:
        avisos.append(f"o README tem {n_h1} títulos de nível 1 (o esperado é 1)")
    ancoras, vistos = set(re.findall(r"\b(?:id|name)=\"([^\"]+)\"", prosa)), {}
    for t in titulos + [t for _, t in html]:
        s = ancora(t)
        n = vistos.get(s, 0)
        vistos[s] = n + 1
        ancoras.add(f"{s}-{n}" if n else s)

    # Links e imagens
    alvos = re.findall(r"\]\(\s*<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\s*\)", sem_codigo)
    # links cujo texto é código, como [`backend/`](backend)
    alvos += re.findall(r"\[`[^`\n]*`\]\(([^)\s]+)\)", prosa)
    alvos += re.findall(r"\b(?:src|href)=[\"']([^\"']+)[\"']", sem_codigo)
    usados = set()
    for alvo in sorted(set(alvos)):
        if re.match(r"[a-zA-Z][a-zA-Z0-9+.-]*:|//", alvo):
            continue
        if alvo.startswith("#"):
            if unquote(alvo[1:]).lower() not in ancoras:
                erros.append(f"âncora sem título correspondente: {alvo}")
            continue
        limpo = unquote(re.split(r"[#?]", alvo)[0])
        rel = limpo.lstrip("/") if limpo.startswith("/") else os.path.normpath(os.path.join(base, limpo)).replace(os.sep, "/")
        usados.add(rel)
        achou = existe_exato(raiz, rel)
        if achou is False:
            erros.append(f"arquivo não existe: {alvo}")
        elif achou == "caixa":
            erros.append(f"maiúsculas/minúsculas diferentes do arquivo real (quebra no GitHub): {alvo}")
        elif tem_git and git(raiz, "check-ignore", "-q", "--", rel) is not None:
            erros.append(f"arquivo ignorado pelo git, o link não vai funcionar no GitHub: {alvo}")

    pastas_img = {os.path.dirname(u) for u in usados if u.lower().endswith(IMAGENS)}
    sobras = [f for f in arquivos if f.lower().endswith(IMAGENS) and os.path.dirname(f) in pastas_img and f not in usados]
    if sobras:
        avisos.append("imagens ao lado das usadas e fora do README: " + ", ".join(sobras[:15])
                      + (f" e mais {len(sobras) - 15}" if len(sobras) > 15 else ""))

    # Textos de modelo e segredos
    for m in re.finditer(r"\b(TODO|FIXME|TBD|lorem ipsum|em breve|coming soon)\b|\{\{[^}\n]*\}\}", sem_codigo, re.I):
        # "todo" em minúsculas é palavra comum em português
        if m.group(0).lower() != "todo" or m.group(0) == "TODO":
            avisos.append(f"texto provisório: {m.group(0)}")
    for nome, padrao in SEGREDOS:
        if re.search(padrao, texto):
            erros.append(f"possível segredo no README: {nome}")

    # Variáveis de ambiente
    exemplos = {f: ler_env(ler(os.path.join(raiz, f))) for f in arquivos
                if re.fullmatch(r"\.?env[.\w-]*\.(example|sample|template|dist)|\.env-(example|sample)", os.path.basename(f))}
    do_exemplo = {}
    for f, vs in exemplos.items():
        for k, v in vs.items():
            do_exemplo.setdefault(k, []).append((f, v))
    citadas = set(re.findall(r"\b[A-Z][A-Z0-9]*(?:_[A-Z0-9]+)+\b|\b[A-Z]{3,}\b", texto))
    # README de subpasta só responde pelos .env.example da própria pasta
    escopo = {k for k, fs in do_exemplo.items() if base == "." or any(f.startswith(base + "/") for f, _ in fs)}
    faltam = sorted(escopo - citadas)
    if faltam:
        avisos.append("variáveis dos .env.example fora do README: " + ", ".join(faltam))

    codigo, padroes = [], {}
    for f in arquivos:
        p = os.path.join(raiz, f)
        if f.lower().endswith((".lock", "lock.json", "lock.yaml")) or os.path.abspath(p) == readme:
            continue
        nome = os.path.basename(f)
        if (f.endswith(EXT_CODIGO) or nome.startswith((".env.", "Dockerfile", "Makefile"))) and os.path.getsize(p) < 1_000_000:
            c = ler(p)
            codigo.append(c)
            if f.endswith((".properties", ".yml", ".yaml")):
                # ${VAR:padrao} do Spring e ${VAR:-padrao} do Compose; aninhados ficam de fora
                for k, v in re.findall(r"\$\{([A-Z][A-Z0-9_]*):-?([^${}]*)\}", c):
                    padroes.setdefault(k, (f, v))
    codigo = "\n".join(codigo)

    sem_padrao = {"", "vazio", "vazia", "empty", "none", "-", "—"}
    for linha in prosa.splitlines():
        cel = [c.strip() for c in linha.strip().strip("|").split("|")]
        if not linha.lstrip().startswith("|") or len(cel) < 2:
            continue
        nomes = re.findall(r"`([A-Z][A-Z0-9_]*)`", cel[0])
        if not nomes or re.sub(r"`[A-Z][A-Z0-9_]*`|[\s/,*]", "", cel[0]):
            continue
        for n in nomes:
            if not re.search(rf"\b{n}\b", codigo):
                erros.append(f"variável documentada que não aparece no projeto: {n}")
        # Só compara tabelas com coluna de padrão (3+ colunas) e o mesmo número de valores
        # `valor` é literal (pode ser `*`); fora de crases, tira a ênfase: *(vazio)*
        vals = [v.strip().strip("`") if "`" in v else re.sub(r"[*()]", "", v).strip()
                for v in re.split(r"\s+/\s+", cel[1])]
        if len(cel) < 3 or len(vals) != len(nomes) or not all(
                "`" in v or re.sub(r"[`*()]", "", v).strip().lower() in sem_padrao
                for v in re.split(r"\s+/\s+", cel[1])):
            continue
        for n, v in zip(nomes, vals):
            v = "" if v.lower() in sem_padrao else v
            if v in do_exemplo or v in padroes:  # o padrão é o valor de outra variável
                continue
            if n in padroes and padroes[n][1].strip("\"'") != v:
                erros.append(f"padrão de {n}: README diz '{v}', {padroes[n][0]} usa '{padroes[n][1]}'")
            elif n not in padroes and n in do_exemplo and all(e != v for _, e in do_exemplo[n]):
                avisos.append(f"padrão de {n}: README diz '{v}', {do_exemplo[n][0][0]} traz '{do_exemplo[n][0][1]}'")
    for n, (f, v) in sorted(padroes.items()):
        for fe, e in do_exemplo.get(n, []):
            if e and v and e != v.strip("\"'"):
                avisos.append(f"divergência no projeto (não é do README): {n} é '{e}' em {fe} e '{v}' em {f}")

    # Valores reais dos .env que vazaram para o README (informa só o nome)
    for pasta in sorted({os.path.dirname(f) for f in arquivos} | {""}):
        real = os.path.join(raiz, pasta, ".env")
        if os.path.isfile(real):
            for k, v in ler_env(ler(real)).items():
                publico = {e for _, e in do_exemplo.get(k, [])} | {padroes.get(k, ("", ""))[1]}
                if len(v) >= 8 and v not in publico and v in texto:
                    sensivel = re.search(r"KEY|SECRET|SEGREDO|SENHA|PASS|TOKEN|CREDENC", k, re.I)
                    (erros if sensivel else avisos).append(
                        f"o valor real de {k} ({os.path.join(pasta, '.env')}) aparece no README")

    # Scripts npm/yarn/pnpm
    scripts = set()
    for f in arquivos:
        if os.path.basename(f) == "package.json":
            try:
                scripts |= set(json.loads(ler(os.path.join(raiz, f))).get("scripts", {}))
            except (ValueError, AttributeError):
                avisos.append(f"não consegui ler {f}")
    for s in sorted(set(re.findall(r"\b(?:npm|pnpm|yarn|bun) run ([\w:.-]+)", texto))):
        if s not in scripts:
            erros.append(f"script inexistente em package.json: {s}")

    for rotulo, itens in (("ERRO", erros), ("AVISO", avisos)):
        for i in dict.fromkeys(itens):
            print(f"{rotulo}  {i}")
    print(f"\n{len(set(erros))} erro(s), {len(set(avisos))} aviso(s)")
    print("Fora do alcance deste script: rotas e acesso, versões, prazos e se os comandos funcionam.")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
