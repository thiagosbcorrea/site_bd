<div align="center">

# Banco de dados e Protótipo para a visualização de dados da Coleção de Macrofósseis · UFRJ

**Protótipo web que transforma consultas SQL em visualizações de dados**

![Python](https://img.shields.io/badge/Python-3-3776AB?logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?logo=flask&logoColor=white)
![MySQL](https://img.shields.io/badge/MySQL-4479A1?logo=mysql&logoColor=white)
![Bootstrap](https://img.shields.io/badge/Bootstrap-7952B3?logo=bootstrap&logoColor=white)

## Demonstração

[![Assista à demonstração do protótipo](3-prototipo-figma/1-inicio.png)](https://drive.google.com/file/d/1LOdaqdTkPriI_5jrT5VxC-BeZOD1JyaQ/view?usp=sharing)

[▶ Assistir ao vídeo de demonstração](https://drive.google.com/file/d/1LOdaqdTkPriI_5jrT5VxC-BeZOD1JyaQ/view?usp=sharing)

</div>

---

## Sobre o projeto

Este repositório reúne o protótipo funcional desenvolvido como trabalho final na disciplina de **Banco de Dados 1** da UFRJ, sob orientação da professora **Vivian Santos Silva**.

O objetivo foi percorrer o ciclo completo de um banco de dados: modelagem(Conceitual e Lógica), criação e população do banco, consultas em SQL e, por fim, uma aplicação web local que apresenta o resultado dessas consultas de forma visual.

O tema do trabalho é a **Coleção de Macrofósseis do Instituto de Geociências da UFRJ (IGEO)**.

## Origem dos dados

Os dados foram obtidos através do contato direto com a Coleção de Macrofósseis. Confira o dataset: 

[Ver o dataset (CSV)](1-Dataset/Dataset_sujo.csv)

Com esses dados e algumas trocas com a equipe da coleção foi possível realizar a modelagem e os requisitos para o BD. 
Todos os dados são públicos e já foram compartilhados em outros veículos da coleção.

## O que o protótipo mostra

Cada guia da aplicação apresenta uma consulta ou parte de uma consulta, de formas diferentes usando um teor de divulgação científica:

| Guia | O que apresenta |
|---|---|
| Início | Busca e visão geral dos fósseis da coleção |
| Mapa de coletas | Pontos de coletas e suas descrições plotados em mapa interativo |
| Taxonomia | Classificação dos fósseis já realizadas |
| Tempo geológico | Distribuição dos fósseis ao longo do tempo geológico |
| Conservação | Quantidade de fósseis em estado de conservação bom, regular e ruim |
| Maiores coletas | Ranking das maiores coletas |

## Protótipo de design (Figma)

Antes da implementação, as telas foram criadas no Figma, cada visualização foi pensada individualmente e são baseadas nas conslutas realizadas no BD, como requisito do trabalho. A protótipo funcional final segue essas telas estáticas.

| | |
|---|---|
| **1. Início** | **2. Mapa de coletas** |
| ![Início](3-prototipo-figma/1-inicio.png) | ![Mapa de coletas](3-prototipo-figma/2-mapa_de_coletas.png) |
| **3. Taxonomia** | **4. Tempo geológico** |
| ![Taxonomia](3-prototipo-figma/3-taxonomia.png) | ![Tempo geológico](3-prototipo-figma/4-tempo-geologico.png) |
| **5. Conservação** | **6. Maiores coletas** |
| ![Conservação](3-prototipo-figma/5-conservacao.png) | ![Maiores coletas](3-prototipo-figma/6-maiores-coletas.png) |


## Protótipo final (Funcional localmente)

As seguintes telas correspondem as últimas atualizações visuais e funcionais do protótipo

| | |
|---|---|
| **1. Início** | **2. Mapa de coletas** |
| ![Início](4-prototipo-screenshots\inicio.png) | ![Mapa de coletas](4-prototipo-screenshots\maiores_coletas.png) |
| **3. Taxonomia** | **4. Tempo geológico** |
| ![Taxonomia](4-prototipo-screenshots\taxonomia.png) | ![Tempo geológico](4-prototipo-screenshots\tempo_geologico.png) |
| **5. Conservação** | **6. Maiores coletas** |
| ![Conservação](4-prototipo-screenshots\conservacao.png) | ![Maiores coletas](4-prototipo-screenshots\maiores_coletas.png) |

## Tecnologias

- **Python 3**, linguagem da aplicação
- **Flask**, servidor web e rotas
- **PyMySQL**, conexão entre o Python e o MySQL
- **MySQL**, banco de dados relacional (`fossil_ufrj`)
- **Folium**, mapa interativos
- **Bootstrap 5**, layout e componentes visuais

## Arquitetura

```
Navegador → Flask (app.py) → PyMySQL → MySQL
                ↓
        Template HTML → página renderizada
```

Cada guia é uma rota do Flask que executa uma consulta SQL, recebe o resultado como lista de dicionários e entrega os dados a um template HTML, que herda o cabeçalho e o menu de um template base.

```
site_bd/
├── 1-Dataset/            dataset recebido em xlsx e csv
├── 2-Arquivos_SQL/       scripts para criar e popular o BD localmente
├── 3-prototipo-figma/    as 6 telas criadas no Figma
├── app.py                rotas e consultas SQL
├── requirements.txt      dependências do projeto
├── templates/            páginas HTML (base.html + uma por guia)
└── static/               CSS e imagens
```

## Como executar

### Pré-requisitos

- Python 3 instalado
- MySQL instalado e em execução
- Recomendado: Visual Studio Code

### 1. Preparar o ambiente

Clone o repositório (ou baixe o ZIP) e abra a pasta no VS Code. No terminal integrado:

```
python -m venv venv
```

```
venv\Scripts\Activate.ps1
```

```
pip install -r requirements.txt
```
### 2. Carregar o banco de dados

O banco precisa estar criado e populado no MySQL do seu computador. Os scripts estão na pasta [2-Arquivos_SQL](2-Arquivos_SQL). Conecte-se ao MySQL e execute, nesta ordem, os scripts **01** e **02**.

### 3. Criar o arquivo de configuração

Na raiz do projeto, crie o arquivo `config.yaml`:

```yaml
host: localhost
port: 3306
user: root
password: SUA_SENHA_DO_BD_LOCAL
database: fossil_ufrj
```

### 4. Executar

Abra o `app.py` e pressione **F5** (ou rode `python app.py`). O terminal mostrará o endereço local, normalmente `http://127.0.0.1:5000`.

## Equipe

| Nome | GitHub |
|---|---|
| Thiago Simões Blandi Correa | [@thiagosbcorrea](https://github.com/thiagosbcorrea) |
| Luciana dos Santos Socal | [@lucianasocal](https://github.com/lucianasocal) |


**Professora:** Vivian Santos Silva
**Disciplina:** Banco de Dados 1 · UFRJ · SEMESTRE : 2026.2

## Referências e Créditos
Documentação Oficial e Ferramentas =
• Flask: Documentação Oficial
• Jinja: Template Designer Documentation
• PyMySQL: Documentação PyMySQL
• Bootstrap: Introduction · Bootstrap v5.1
• HTML: HTML: Linguagem de Marcação de Hipertexto | MDN
• Flask-Leaflet: flask-leaflet · PyPI
• Folium: Documentação do Folium

Tutoriais e Vídeos de Apoio =
• Artigo: Python Folium: Create Web Maps From Your Data – Real Python
• Vídeo: O tutorial mais completo sobre como criar MAPAS no PYTHON utilizando a biblioteca FOLIUM!
• Vídeo: Aprenda Flask em 10min (Criar Sites em Python)
• Playlist: Folium - Mapa no Python
•7ª edição (revisada / mais recente): HEUSER, Carlos Alberto. Projeto de banco de dados. 7. ed. [S. l.]: Clube de Autores, 2024.

