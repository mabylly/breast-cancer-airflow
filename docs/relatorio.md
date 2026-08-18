# Relatório Técnico — Breast Cancer Airflow

## 1. Introdução

O Apache Airflow é uma plataforma utilizada para criação, agendamento e
orquestração de workflows. Por meio de DAGs (Directed Acyclic Graphs), é
possível definir tarefas, suas dependências e a ordem em que devem ser
executadas.

Neste projeto, o Airflow foi utilizado para orquestrar um pipeline de
preparação e consumo de imagens, demonstrando a comunicação entre diferentes
DAGs, passagem de metadata, execução de tarefas dependentes e disparo de uma
DAG através da API REST.

O pipeline utiliza um dataset de imagens de ultrassom de mama disponível no
Hugging Face. As imagens são exportadas para um volume compartilhado e
posteriormente consumidas por uma DAG responsável por simular uma etapa de
treinamento de modelo.



## 2. Arquitetura do Pipeline

O pipeline é composto por uma DAG produtora, duas DAGs consumidoras e uma
etapa de simulação de treinamento.

O fluxo principal pode ser iniciado através da API REST do Airflow, que
dispara a DAG produtora.

A DAG produtora realiza a exportação das imagens do Hugging Face, valida o
dataset e disponibiliza os arquivos em um volume compartilhado entre os
containers.

A integração com as DAGs consumidoras é demonstrada de duas formas:

- `TriggerDagRunOperator`, utilizado para disparar diretamente a DAG
  consumidora e enviar a metadata do dataset.
- `ExternalTaskSensor`, utilizado para aguardar a conclusão da DAG produtora
  antes de iniciar o consumo.

Após o consumo das imagens, é executada uma etapa que simula o treinamento
de um modelo.

![Arquitetura do Pipeline](docs/arquitetura_pipeline.png)


## 3. Implementação

### 3.1 DAG Produtora

A DAG `breast_cancer_producer` é responsável pela preparação do dataset.

O fluxo é composto pelas seguintes tarefas:

```text
export_images
      ↓
validate_dataset
      ↓
build_dataset_metadata
      ↓
trigger_consumer
````

#### export_images

Realiza o download do dataset e exporta as imagens para o volume compartilhado.

As imagens são organizadas por split e classe.

#### validate_dataset

Realiza a validação das imagens exportadas e gera os resultados da validação.

#### build_dataset_metadata

Constrói a metadata necessária para informar à DAG consumidora onde o dataset
está localizado.

A metadata utilizada no projeto contém o caminho do dataset:

```python
{
    "dataset_uri": "/opt/airflow/data/raw"
}
```

#### trigger_consumer

Utiliza o `TriggerDagRunOperator` para disparar a DAG:

`breast_cancer_consumer_trigger`

A metadata contendo o `dataset_uri` é enviada através da configuração da
execução da DAG.

### Resultado da execução

A execução da DAG produtora foi concluída com sucesso, conforme demonstrado
no Graph abaixo:

![Execução da DAG Produtora](docs/producer_success.png)

---

### 3.2 DAG Consumidora — TriggerDagRunOperator

A DAG `breast_cancer_consumer_trigger` é iniciada pelo
`TriggerDagRunOperator` presente na DAG produtora.

Nesse fluxo, a metadata é recebida através do `dag_run.conf`.

A DAG consumidora:

1. Recebe o `dataset_uri`.
2. Consome as imagens disponíveis no volume compartilhado.
3. Passa os caminhos das imagens através de XCom.
4. Executa a simulação do treinamento.

Fluxo:

```text
Producer
   ↓
TriggerDagRunOperator
   ↓
Consumer
   ↓
Consume Dataset
   ↓
Train Model
```

A execução da DAG consumidora foi concluída com sucesso:

![Execução da DAG Consumidora via Trigger](docs\consumer_trigger_success.png)

---

### 3.3 DAG Consumidora — ExternalTaskSensor

A DAG `breast_cancer_consumer_sensor` utiliza o
`ExternalTaskSensor` para aguardar a conclusão da DAG produtora.

O sensor verifica a execução correspondente da DAG
`breast_cancer_producer` e libera as tarefas seguintes quando a execução
esperada é concluída com sucesso.

Fluxo:

```text
Producer
   ↓
ExternalTaskSensor
   ↓
Consume Dataset
   ↓
Train Model
```

Nesse fluxo, o `ExternalTaskSensor` utiliza `execution_delta` para relacionar
a execução da DAG consumidora à execução correspondente da DAG produtora.

A execução da DAG consumidora utilizando o sensor foi concluída com sucesso:

![Execução da DAG Consumidora via ExternalTaskSensor](docs/consumer_sensor_success.png)

---

### 3.4 Passagem de Metadata e XCom

O projeto utiliza XCom para comunicação entre tarefas dentro das DAGs.

Na DAG produtora, o resultado da tarefa `export_images` é disponibilizado
para as tarefas seguintes.

A metadata construída pelo producer contém o caminho do dataset:

```python
{
    "dataset_uri": "/opt/airflow/data/raw"
}
```

No fluxo utilizando `TriggerDagRunOperator`, essa informação é enviada para
a DAG consumidora através do `dag_run.conf`.

Na DAG consumidora, os caminhos das imagens retornados pela função
`consume_dataset` são armazenados em XCom e posteriormente recuperados pela
tarefa de treinamento.

---

### 3.5 Simulação do Treinamento

Após o consumo do dataset, o pipeline executa uma etapa de simulação de
treinamento.

O objetivo dessa etapa não é realizar um treinamento real de machine
learning, mas demonstrar como uma etapa de processamento poderia ser
orquestrada pelo Airflow.

A tarefa recebe os caminhos das imagens consumidas e utiliza a biblioteca
`logging` para registrar o início e o andamento da simulação.

Exemplo dos registros gerados:

```text
Starting training with 780 images.
Training started.
...
Training completed successfully.
```


## 4. Resultados

Os testes realizados demonstraram o funcionamento das principais etapas do
pipeline.

Foi possível:

* Executar a DAG produtora com sucesso.
* Exportar e validar o dataset.
* Compartilhar as imagens através do volume Docker.
* Enviar metadata através do `TriggerDagRunOperator`.
* Aguardar a DAG produtora utilizando `ExternalTaskSensor`.
* Consumir as imagens nas DAGs consumidoras.
* Passar os caminhos das imagens através de XCom.
* Executar a simulação do treinamento.
* Disparar a DAG produtora através da API REST do Airflow.

Os Graphs apresentados nas seções de implementação demonstram as execuções
bem-sucedidas das DAGs.


## 5. Desafios Encontrados e Soluções

### 5.1 Sincronização de horário

Durante os testes ocorreu um erro relacionado ao token de autenticação do
Airflow:

```text
Invalid auth token: The token is not yet valid (iat)
```

O problema estava relacionado à diferença de horário entre os ambientes.

A solução foi sincronizar corretamente o horário dos containers e do ambiente
utilizado pelo Airflow.

### 5.2 Sincronização do ambiente

Também foram encontrados problemas relacionados à versão e ao ambiente do
Airflow durante a implementação das integrações entre DAGs.

A solução adotada foi atualizar a versão do Airflow utilizada no projeto,
garantindo um ambiente consistente para execução das DAGs e dos operadores
utilizados.


## 6. Melhorias e Extensões Futuras

Como possíveis extensões para o projeto, podem ser consideradas:

* Substituir a simulação por um treinamento real de machine learning.
* Utilizar armazenamento de objetos, como Amazon S3, para os datasets.
* Adicionar monitoramento e alertas para falhas no pipeline.
* Implementar versionamento do dataset.
* Adicionar métricas de execução e desempenho.
* Utilizar ambientes separados para desenvolvimento e produção.


## 7. Conclusão

O desenvolvimento do projeto permitiu aplicar conceitos de orquestração de
pipelines utilizando Apache Airflow, incluindo criação de DAGs, definição de
dependências, passagem de metadata, utilização de XCom e integração entre
DAGs.

Também foi possível comparar duas formas de integração entre workflows:
`TriggerDagRunOperator` e `ExternalTaskSensor`, além de realizar o disparo da
DAG produtora através da API REST.

A estrutura desenvolvida pode ser utilizada como base para pipelines mais
complexos, nos quais etapas de ingestão, validação, processamento e
treinamento precisam ser executadas de forma organizada e controlada.

