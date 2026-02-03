# Gerador de Cortadores de Formas

Gere cortadores de formas personalizados para impressão 3D a partir de imagens SVG. Pipeline simples SVG → OpenSCAD → STL.

*English version available in [README.md](README.md)*

## Visão Geral

Esta ferramenta converte gráficos vetoriais SVG em modelos 3D (arquivos STL) prontos para impressão 3D. Perfeita para criar cortadores de formas personalizados com seus próprios designs.

**O que ela faz:**
- Pega seu arquivo SVG (logos, desenhos, formas)
- Converte traços em preenchimentos (requisito do OpenSCAD)
- Gera uma estrutura de cortador de formas em 3 camadas
- Exporta arquivos STL prontos para imprimir

## Configuração no Windows (WSL 2)

### Pré-requisitos

- Windows 10 versão 2004 ou posterior, OU Windows 11
- Acesso de administrador ao seu computador

### Passo 1: Habilitar o WSL 2

Abra o **PowerShell como Administrador** (clique com botão direito no menu Iniciar → Windows PowerShell (Admin)) e execute:

```sh
wsl --install
```

Isso irá:
- Habilitar o WSL 2
- Instalar o Ubuntu 22.04 LTS (padrão)
- Configurar o subsistema Linux

**Reinicie seu computador** quando solicitado.

### Passo 2: Configurar o Ubuntu

Após reiniciar, inicie o Ubuntu:

1. Abra o menu Iniciar e procure por "Ubuntu" ou "Ubuntu 22.04 LTS"
2. Clique para iniciar (a primeira inicialização levará alguns minutos para completar a configuração)

O Ubuntu então solicitará que você:

1. Crie um nome de usuário (minúsculas, sem espaços)
2. Crie uma senha (você não verá enquanto digita)
3. Confirme a senha

Aguarde a instalação ser concluída.

### Passo 3: Atualizar o Ubuntu

No terminal do Ubuntu, execute:

```sh
sudo apt update
sudo apt upgrade -y
```

### Passo 4: Instalar as Ferramentas Necessárias

Instale OpenSCAD, Inkscape e ferramentas de processamento de imagem:

```sh
sudo apt install -y openscad inkscape librsvg2-bin python3 python3-pip
```

Instale o `uv` (executor de pacotes Python):

```sh
curl -LsSf https://astral.sh/uv/install.sh | sh
```

Feche e reabra o terminal do Ubuntu para que o `uv` fique disponível.

### Passo 5: Verificar a Instalação

Verifique se as ferramentas estão instaladas:

```sh
openscad --version
inkscape --version
rsvg-convert --version
uv --version
```

Você deve ver números de versão para cada ferramenta.

## Começando

### Clonar ou Baixar o Projeto

No seu terminal do Ubuntu:

```sh
cd ~
git clone <url-do-repositório>
cd cortadores
```

Ou baixe e extraia o arquivo ZIP para seu diretório home.

### Tornar os Scripts Executáveis

```sh
chmod +x scripts/*.py
```

## Fluxo de Trabalho Completo

### 1. Processar Seu SVG

Coloque seu arquivo SVG em `projects/nome-forma/nome-forma.svg`, depois converta traços em preenchimentos e remova fundos claros:

```sh
./scripts/svg-process.py \
  projects/nome-forma/nome-forma.svg \
  projects/nome-forma/nome-forma-processed.svg
```

**Por que isso importa:** O OpenSCAD só importa caminhos preenchidos. Caminhos com traços são invisíveis.

### 2. Visualizar Seu SVG Processado (Opcional)

Crie uma prévia com visualização de fundo transparente:

```sh
./scripts/svg-to-png-checkered.py \
  projects/nome-forma/nome-forma-processed.svg \
  projects/nome-forma/nome-forma-processed.png
```

Abra o PNG para verificar se seu design está correto. Este passo é opcional.

### 3. Gerar o Arquivo STL

Navegue até o diretório OpenSCAD e exporte:

```sh
cd openscad
openscad -o ../projects/nome-forma/nome-forma.stl \
  -D svg_file='"../projects/nome-forma/nome-forma-processed.svg"' \
  -D target_width_mm=50 \
  -D source_width_mm=45 \
  cortador.scad
```

**Parâmetros importantes:**
- `target_width_mm`: Largura desejada do cortador de formas em milímetros (ex: 50 = 5cm de largura)
- `source_width_mm`: Largura do SVG como o OpenSCAD a interpreta
  - Para pixels SVG sem unidade: `source_width_mm = pixels / 72 * 25.4`
  - Exemplo: `width="128"` → `source_width_mm=45`
  - Se o SVG tem unidades (`width="50mm"`), use esse valor diretamente

### 4. Visualizar o Modelo STL

Retorne à raiz do projeto e renderize uma prévia:

```sh
cd ..
./scripts/stl-to-png-preview.py \
  projects/nome-forma/nome-forma.stl \
  projects/nome-forma/nome-forma-preview.png
```

**Este passo é obrigatório** - ele verifica se o STL foi importado corretamente antes da impressão.

## Resolução de Problemas

### Erros "Command not found"

**Solução:** Verifique se as ferramentas estão instaladas com `which openscad` ou `which inkscape`. Se estiverem faltando, reinstale usando os comandos apt acima.

### "Permission denied" ao executar scripts

**Solução:** Torne os scripts executáveis:

```sh
chmod +x scripts/*.py
```

### WSL não encontra meus arquivos

**Dica:** Trabalhe no seu diretório home do Linux (`~/cortadores`), não em caminhos do Windows (`/mnt/c/Users/...`). Isso evita problemas de permissão e caminho.

### STL mostra forma errada ou recursos faltando

**Causa:** SVG usa traços ao invés de preenchimentos.

**Solução:** Execute `svg-process.py` - ele converte automaticamente traços em preenchimentos.

### STL está com tamanho errado

**Causa:** Cálculo incorreto de `source_width_mm`.

**Solução:** Para pixels SVG sem unidade, use: `source_width_mm = largura_svg_pixels / 72 * 25.4`

### STL mostra apenas um retângulo

**Causa:** Fundo claro bloqueando o design.

**Solução:** Execute `svg-process.py` - ele remove automaticamente preenchimentos claros.

## Estrutura do Projeto

```
projects/{nome-forma}/
  ├── {nome-forma}.svg              # Arquivo SVG original
  ├── {nome-forma}-processed.svg    # Processado (só preenchimentos, sem fundos claros)
  ├── {nome-forma}.stl              # Modelo 3D final para impressão
  └── {nome-forma}-preview.png      # Renderização da prévia do STL

openscad/
  └── cortador.scad                 # Template do modelo 3D

scripts/
  ├── svg-process.py                # Converter traços + remover fundos
  ├── svg-to-png-checkered.py       # Criar prévia do SVG (opcional)
  └── stl-to-png-preview.py         # Criar prévia do STL

docs/
  └── openscad/
      └── svg-import.md             # Referência técnica
```

## Documentação Adicional

- **CLAUDE.md** - Referência detalhada do fluxo de trabalho e restrições técnicas
- **docs/openscad/svg-import.md** - Requisitos de importação SVG e detalhes de conversão DPI

## Suporte

Para detalhes técnicos sobre restrições de importação SVG do OpenSCAD, veja `docs/openscad/svg-import.md`.

Para o fluxo de trabalho completo com opções avançadas, veja `CLAUDE.md`.
