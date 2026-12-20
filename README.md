# MVP Sprint 3 — Backend | Controle de insumos e classificação de vinhos

Projeto da Pós-Graduação em Engenharia de Software da PUC-Rio. O sistema de controle de insumos para restaurantes foi ampliado com uma funcionalidade de aprendizado de máquina que sugere a variedade de uva de um vinho a partir de seu nome, país e região de origem.

## Repositórios

- [Backend e notebook](https://github.com/bonilha-rogante/puc_mvp_sprint3_backend)
- [Frontend](https://github.com/bonilha-rogante/puc_mvp_sprint3_frontend)

## Estrutura

- `app_api/` — API principal (Flask, Flask-OpenAPI3, SQLAlchemy e MySQL), que carrega o modelo.
- `cep_service/` — microsserviço Flask responsável pela consulta de endereços à API ViaCEP.
- [classificao_uvas.ipynb](classificao_uvas.ipynb) — notebook de treinamento e avaliação ([abrir no Google Colab](https://colab.research.google.com/github/bonilha-rogante/puc_mvp_sprint3_backend/blob/main/classificao_uvas.ipynb)).
- `app_api/ml/wine_model.joblib` — pipeline treinado, contendo o CountVectorizer e o SVM.
- `app_api/tests/` — conjunto de teste e teste automatizado com PyTest.

## Machine Learning

O problema é de classificação multiclasse. O modelo prevê uma das cinco variedades selecionadas: Cabernet Sauvignon, Chardonnay, Pinot Noir, Riesling e Sauvignon Blanc.

O dataset utilizado foi o [Wine Reviews](https://www.kaggle.com/datasets/zynicide/wine-reviews), publicado por Zack Thoutt no Kaggle, com dados de avaliações da Wine Enthusiast. O dataset original é disponibilizado sob a licença CC BY-NC-SA 4.0. O conjunto de teste incluído neste repositório deriva desse dataset e segue a mesma licença.

Após a limpeza, foram utilizados 41.009 registros, sendo 32.807 para treinamento e 8.202 para teste. As entradas textuais foram representadas com CountVectorizer, e os modelos foram avaliados com validação cruzada e Grid Search.

| Algoritmo | Acurácia média inicial | Acurácia média após otimização |
| --- | ---: | ---: |
| KNN | 65,18% | 65,18% |
| Árvore de Classificação | 63,58% | 66,00% |
| Naive Bayes | 66,57% | 67,16% |
| SVM | 69,91% | 70,42% |

O SVM foi selecionado com `C=0.1`, sem padronização adicional. No conjunto de teste, obteve acurácia de **71,41%** e F1-score macro de **70,73%**. A aplicação apresenta uma sugestão entre as cinco variedades do modelo.

## Como executar

### Pré-requisitos

- Docker instalado e em execução.
- MySQL em execução na máquina host, na porta 3306.
- Banco de dados `mvp_03` criado no MySQL.

```sql
CREATE DATABASE IF NOT EXISTS mvp_03;
```

### 1. Clonar o backend

```bash
git clone https://github.com/bonilha-rogante/puc_mvp_sprint3_backend.git
cd puc_mvp_sprint3_backend
```

### 2. Configurar o MySQL

```bash
cp app_api/.env.example app_api/.env
```

Abra `app_api/.env` e informe as credenciais do MySQL da sua máquina. No Docker Desktop, `DB_HOST=host.docker.internal` permite que o container acesse o MySQL instalado no host. As tabelas são criadas automaticamente pela API.

### 3. Criar a rede e iniciar os serviços

```bash
docker network inspect mvp_network >/dev/null 2>&1 || docker network create mvp_network

docker build -t cep_service ./cep_service
docker run -d --name cep_service --network mvp_network -p 5002:5002 cep_service

docker build -t app_api ./app_api
docker run -d --name app_api --network mvp_network --env-file app_api/.env -p 5001:5001 app_api
```

Se os containers já tiverem sido criados com a versão atual, use `docker start cep_service app_api`. Ao reconstruir uma imagem, recrie o respectivo container para utilizar a nova versão.

### 4. Acessar a API

- Swagger: <http://localhost:5001/openapi>
- Serviço de CEP: <http://localhost:5002/>

A rota `POST /wine/predict` recebe os campos `title`, `country` e `province` por formulário. Exemplo:

```bash
curl -X POST http://localhost:5001/wine/predict \
  -F 'title=Laroche 2006 Chablis' \
  -F 'country=France' \
  -F 'province=Burgundy'
```

A resposta contém a chave `variety` com a variedade prevista.

### Vinhos para testar no Swagger ou no frontend

Utilize os exemplos abaixo para realizar predições. Alguns nomes foram abreviados para facilitar o preenchimento. A variedade esperada corresponde ao dataset; o resultado previsto pelo modelo pode variar.

| Nome (`title`) | País (`country`) | Região (`province`) | Uva esperada |
| --- | --- | --- | --- |
| La Patache 2006 Médoc | France | Bordeaux | Cabernet Sauvignon |
| Colcanyon 2010 | US | California | Cabernet Sauvignon |
| Laroche 2006 Chablis | France | Burgundy | Chardonnay |
| Meiomi 2016 | US | California | Chardonnay |
| Bomb 2009 | US | Oregon | Pinot Noir |
| Louis Latour 2012 Beaune | France | Burgundy | Pinot Noir |
| Coiled 2011 | US | Idaho | Riesling |
| Hugel 2010 | France | Alsace | Riesling |
| Villebois 2014 Sancerre | France | Loire Valley | Sauvignon Blanc |
| Michel Vattan 2010 Sancerre | France | Loire Valley | Sauvignon Blanc |

### 5. Executar o frontend

Siga as instruções do [repositório do frontend](https://github.com/bonilha-rogante/puc_mvp_sprint3_frontend).

## Teste automatizado

O PyTest verifica o modelo com os 8.202 registros reservados para teste. Os requisitos mínimos são acurácia de 68% e F1-score macro de 67%.

Com a imagem `app_api` construída, execute:

```bash
docker run --rm app_api python -m pytest -s tests/test_wine_model.py
```

Resultado obtido: `1 passed`, com acurácia de 71,41% e F1-score macro de 70,73%.
