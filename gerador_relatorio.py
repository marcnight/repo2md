import argparse
import os
import re
import sys
from datetime import datetime
from pathlib import Path

EXTENSOES_BINARIAS = {
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".webp", ".svg", ".psd",
    ".pdf", ".docx", ".doc", ".xlsx", ".xls", ".xlsm", ".pptx", ".ppt",
    ".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz",
    ".exe", ".dll", ".so", ".dylib", ".bin", ".o", ".a", ".class", ".jar",
    ".db", ".sqlite", ".sqlite3", ".mdb", ".accdb",
    ".pt", ".pth", ".h5", ".hdf5", ".pkl", ".pickle", ".joblib", ".npz", ".npy",
    ".pyc", ".pyo", ".pyd",
    ".mp3", ".mp4", ".avi", ".mkv", ".mov", ".wav", ".flac", ".ogg",
    ".woff", ".woff2", ".ttf", ".eot", ".otf",
    ".parquet", ".feather", ".arrow", ".sav",
}


def tamanho_legivel(n_bytes):
    n = float(n_bytes)
    for unidade in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unidade == "TB":
            return f"{int(n)} {unidade}" if unidade == "B" else f"{n:.1f} {unidade}"
        n /= 1024


def parece_binaria(caminho):
    if caminho.suffix.lower() in EXTENSOES_BINARIAS:
        return True
    try:
        with open(caminho, "rb") as f:
            chunk = f.read(8192)
    except OSError:
        return True
    return b"\x00" in chunk


def gerar_arvore(raiz):
    linhas = [raiz.name + "/"]

    def passe(diretorio, prefixo):
        try:
            entradas = sorted(
                diretorio.iterdir(),
                key=lambda p: (p.is_file(), p.name.lower()),
            )
        except OSError:
            return
        for i, entrada in enumerate(entradas):
            conector = "└── " if i == len(entradas) - 1 else "├── "
            sufixo = "/" if entrada.is_dir() else ""
            linhas.append(prefixo + conector + entrada.name + sufixo)
            if entrada.is_dir():
                passe(entrada, prefixo + ("    " if i == len(entradas) - 1 else "│   "))

    passe(raiz, "")
    return "\n".join(linhas)


def cerca_markdown(conteudo):
    corridas = re.findall(r"`{3,}", conteudo)
    maior = max((len(c) for c in corridas), default=2)
    return "`" * (maior + 1)


def coletar_arquivos(raiz):
    arquivos = []
    for pasta_atual, pastas, nomes in os.walk(raiz):
        pastas.sort()
        nomes.sort()
        for nome in nomes:
            caminho = Path(pasta_atual) / nome
            if caminho.is_file():
                arquivos.append(caminho)
    return arquivos


def main():
    parser = argparse.ArgumentParser(
        description="Gera um relatório em Markdown com todos os arquivos de um projeto, "
                    "mostrando o caminho de cada um e seu conteúdo."
    )
    parser.add_argument("projeto", help="Caminho da pasta do projeto")
    parser.add_argument("-o", "--saida", help="Arquivo .md de saída (padrão: <projeto>_relatorio_<data>.md)")
    parser.add_argument(
        "--salvar-no-projeto",
        action="store_true",
        help="Salva o relatório dentro da própria pasta do projeto em vez da pasta atual",
    )
    parser.add_argument(
        "--max-kb",
        type=int,
        default=1024,
        help="Tamanho máximo por arquivo para incluir conteúdo, em KB (padrão: 1024). "
             "Use 0 para não limitar.",
    )
    args = parser.parse_args()

    raiz = Path(args.projeto).expanduser().resolve()
    if not raiz.is_dir():
        print(f"Erro: '{raiz}' não é uma pasta válida.", file=sys.stderr)
        sys.exit(1)

    limite_bytes = args.max_kb * 1024 if args.max_kb > 0 else None
    arquivos = coletar_arquivos(raiz)

    total_pastas = sum(1 for _, pastas, _ in os.walk(raiz) for _ in pastas)
    tamanho_total = 0
    total_binarios = 0

    secoes = []
    for caminho in arquivos:
        relativo = caminho.relative_to(raiz)
        try:
            tamanho = caminho.stat().st_size
        except OSError:
            tamanho = 0
        tamanho_total += tamanho

        linhas_secao = [
            f"### `{relativo}`",
            "",
            f"- **Caminho completo:** `{caminho}`",
            f"- **Pasta:** `{caminho.parent}`",
            f"- **Tamanho:** {tamanho_legivel(tamanho)}",
        ]

        if parece_binaria(caminho):
            total_binarios += 1
            linhas_secao += ["- **Tipo:** binário (conteúdo não exibido)", ""]
        elif limite_bytes is not None and tamanho > limite_bytes:
            linhas_secao += [
                f"- **Tipo:** texto (conteúdo omitido: excede {args.max_kb} KB)", ""
            ]
        else:
            try:
                conteudo = caminho.read_text(encoding="utf-8", errors="replace")
            except OSError as erro:
                linhas_secao += [f"- **Erro na leitura:** {erro}", ""]
            else:
                cerca = cerca_markdown(conteudo)
                linguagem = caminho.suffix.lstrip(".").lower()
                linhas_secao += [
                    f"- **Tipo:** texto",
                    "",
                    f"{cerca}{linguagem}",
                    conteudo.rstrip("\n"),
                    cerca,
                    "",
                ]

        secoes.append("\n".join(linhas_secao))

    agora = datetime.now()
    if args.saida:
        saida = Path(args.saida).expanduser()
    elif args.salvar_no_projeto:
        saida = raiz / f"{raiz.name}_relatorio_{agora:%Y%m%d_%H%M%S}.md"
    else:
        saida = Path.cwd() / f"{raiz.name}_relatorio_{agora:%Y%m%d_%H%M%S}.md"

    saida = saida.resolve()
    relatorio = "\n".join(
        [
            f"# Relatório do Projeto: {raiz.name}",
            "",
            "| Campo | Valor |",
            "| --- | --- |",
            f"| **Caminho raiz** | `{raiz}` |",
            f"| **Relatório salvo em** | `{saida}` |",
            f"| **Gerado em** | {agora:%d/%m/%Y %H:%M:%S} |",
            f"| **Total de pastas** | {total_pastas} |",
            f"| **Total de arquivos** | {len(arquivos)} |",
            f"| **Arquivos binários** | {total_binarios} |",
            f"| **Tamanho total** | {tamanho_legivel(tamanho_total)} |",
            "",
            "## Estrutura de pastas",
            "",
            "```",
            gerar_arvore(raiz),
            "```",
            "",
            "---",
            "",
            "## Arquivos",
            "",
            *secoes,
        ]
    )

    saida.write_text(relatorio, encoding="utf-8")
    print(f"Relatório salvo em: {saida}")
    print(f"Arquivos: {len(arquivos)} | Pastas: {total_pastas} | Tamanho: {tamanho_legivel(tamanho_total)}")


if __name__ == "__main__":
    main()
