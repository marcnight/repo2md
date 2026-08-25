# repo2md

Ferramenta CLI em Python que converte um repositório/diretório inteiro em um único arquivo Markdown.

Ideal para revisão de código, documentação, archivamento ou alimentação de LLMs com o contexto completo de um projeto.

## Funcionalidades

- Gera um relatório completo de todos os arquivos de um projeto em formato Markdown
- Detecção automática de arquivos binários (imagens, PDFs, executáveis, etc.)
- Árvore de diretórios com visualização ASCII
- Tabela de resumo com metadados do projeto (total de pastas, arquivos, tamanho, etc.)
- Conteúdo de arquivos de texto embutido em blocos de código com syntax highlighting
- Controle do tamanho máximo de arquivo para inclusão no relatório
- Suporte completo a UTF-8 com tratamento de erros de encoding
- Gera markdown seguro (fences de backticks protegidos contra conteúdo que contenha backticks)

## Pré-requisitos

- Python 3.6+
- Nenhuma dependência externa necessária (usa apenas bibliotecas padrão do Python)

## Instalação

```bash
git clone https://github.com/seu-usuario/repo2md.git
cd repo2md
```

## Uso

```bash
# Uso básico - gera relatório no diretório atual
python gerador_relatorio.py /caminho/para/seu/projeto

# Definir arquivo de saída customizado
python gerador_relatorio.py /caminho/para/seu/projeto -o ~/relatorios/documentacao.md

# Salvar relatório dentro da pasta do projeto
python gerador_relatorio.py /caminho/para/seu/projeto --salvar-no-projeto

# Incluir arquivos de até 5MB
python gerador_relatorio.py /caminho/para/seu/projeto --max-kb 5120

# Incluir conteúdo de TODOS os arquivos independentemente do tamanho
python gerador_relatorio.py /caminho/para/seu/projeto --max-kb 0
```

## Opções

| Argumento | Tipo | Padrão | Descrição |
|---|---|---|---|
| `projeto` | posicional | obrigatório | Caminho para a pasta do projeto a ser escaneada |
| `-o`, `--saida` | string | automático | Caminho do arquivo `.md` de saída. Se omitido, gera `<nome>_relatorio_<data>.md` |
| `--salvar-no-projeto` | flag | `False` | Salva o relatório dentro da pasta do projeto ao invés do diretório atual |
| `--max-kb` | int | `1024` | Tamanho máximo (em KB) para incluir conteúdo. Use `0` para sem limite |

## Saída Gerada

O relatório gerado contém as seguintes seções:

### Tabela de Resumo

| Campo | Valor |
| --- | --- |
| **Caminho raiz** | `/caminho/do/projeto` |
| **Gerado em** | 25/08/2026 14:30:00 |
| **Total de pastas** | 42 |
| **Total de arquivos** | 156 |
| **Arquivos binários** | 23 |
| **Tamanho total** | 1.5 MB |

### Árvore de Diretórios

```
meu_projeto/
├── src/
│   ├── main.py
│   └── utils.py
├── README.md
└── config.yaml
```

### Conteúdo dos Arquivos

Cada arquivo é documentado com metadados (caminho, pasta, tamanho, tipo) e o conteúdo integral em blocos de código com a linguagem detectada pela extensão.

Arquivos binários são marcados como `binário (conteúdo não exibido)`.

## Formatos Binários Detectados

O tool reconhece automaticamente os seguintes formatos como binários:

- **Imagens:** `.png`, `.jpg`, `.jpeg`, `.gif`, `.bmp`, `.ico`, `.webp`, `.svg`, `.psd`
- **Documentos:** `.pdf`, `.docx`, `.doc`, `.xlsx`, `.xls`, `.pptx`, `.ppt`
- **Arquivos compactados:** `.zip`, `.rar`, `.7z`, `.tar`, `.gz`, `.bz2`, `.xz`
- **Executáveis/Bibliotecas:** `.exe`, `.dll`, `.so`, `.dylib`, `.bin`, `.o`, `.a`, `.class`, `.jar`
- **Banco de dados:** `.db`, `.sqlite`, `.sqlite3`, `.mdb`, `.accdb`
- **Modelos ML/Dados:** `.pt`, `.pth`, `.h5`, `.hdf5`, `.pkl`, `.pickle`, `.npz`, `.npy`
- **Python compilado:** `.pyc`, `.pyo`, `.pyd`
- **Mídia:** `.mp3`, `.mp4`, `.avi`, `.mkv`, `.mov`, `.wav`, `.flac`, `.ogg`
- **Fontes:** `.woff`, `.woff2`, `.ttf`, `.eot`, `.otf`
- **Dados:** `.parquet`, `.feather`, `.arrow`, `.sav`

## Licença

Este projeto não possui licença definida.
