# breast-cancer-airflow
Pipeline desenvolvido com Apache Airflow para demonstrar orquestração,
integração entre DAGs e disparo via API.


## Objetivos

O projeto tem como objetivos:

- Configurar Apache Airflow utilizando Docker Compose.
- Criar uma DAG produtora responsável pela ingestão e exportação do
  dataset.
- Validar as imagens obtidas.
- Compartilhar o dataset através de um volume Docker.
- Criar uma DAG consumidora para utilização do dataset.
- Demonstrar integração entre DAGs utilizando `TriggerDagRunOperator`.
- Demonstrar integração entre DAGs utilizando `ExternalTaskSensor`.
- Utilizar XCom para passagem de informações entre tarefas.
- Simular o treinamento de um modelo utilizando as imagens.
- Disparar a DAG produtora através da API REST do Airflow.



## Descrição

O projeto utiliza um dataset de imagens de ultrassom de mama disponível
no Hugging Face.
$k$
A DAG produtora:

- Baixa e exporta as imagens.
- Valida o dataset.
- Disponibiliza o dataset em um volume compartilhado.
- Dispara a DAG consumidora através do `TriggerDagRunOperator`.

A DAG consumidora:

- Recebe a metadata do dataset quando acionada por trigger.
- Consome as imagens.
- Simula o treinamento de um modelo.

Também existe uma segunda DAG consumidora utilizando
`ExternalTaskSensor` para demonstrar outra forma de integração entre DAGs.

## Tecnologias

- Python
- Apache Airflow
- Docker
- Docker Compose
- Hugging Face Datasets
- Airflow REST API

## Como executar

### 1. Subir o ambiente

Clone o repositório e entre na pasta:

```bash
git clone <URL_DO_REPOSITORIO>
cd breast-cancer-airflow
````

Configure o ambiente:

```bash
cp .env.example .env
```

Suba os containers:

```bash
docker compose up -d
```

Acesse o Airflow:

```text
http://localhost:8080
```

### 2. Executar o Producer

Na interface do Airflow, execute:

```text
breast_cancer_producer
```

O fluxo é:

```text
export_images
      ↓
validate_dataset
      ↓
build_dataset_metadata
      ↓
trigger_consumer
```

### 3. Testar o TriggerDagRunOperator

A DAG produtora dispara automaticamente:

```text
breast_cancer_consumer_trigger
```

A metadata contendo o `dataset_uri` é enviada para a DAG consumidora.

### 4. Testar o ExternalTaskSensor

Execute:

```text
breast_cancer_consumer_sensor
```

A DAG ficará aguardando a conclusão de:

```text
breast_cancer_producer
```

Após o producer finalizar, o sensor libera as próximas tarefas.

### 5. Disparar via API

Execute o script:

```bash
python trigger_producer.py
```

Esse script utiliza a API REST do Airflow para disparar a DAG
`breast_cancer_producer`.

## Estrutura

```text
breast-cancer-airflow/
│
├── dags/
│   ├── producer.py
│   ├── consumer_trigger.py
│   └── consumer_sensor.py
│
├── scripts/
│   ├── ingestion/
│   │   └── export_images.py
│   ├── validation/
│   │   └── validate_images.py
│   ├── consumption/
│   │   └── consume_dataset.py
│   └── training/
│       └── train_model.py
│
├── data/
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Dataset

Dataset utilizado:

`emre570/breastcancer-ultrasound-images`

As imagens são armazenadas no volume compartilhado em:

```text
/opt/airflow/data/raw
```

Os dados baixados, cache e reports gerados durante a execução não são
versionados no Git.

