# 🚢 Titanic ML API

API serverless para predição de sobrevivência no Titanic utilizando Machine Learning, AWS e Terraform.

---

## 🧠 Visão Geral

Este projeto implementa uma API REST capaz de receber dados de passageiros e retornar a probabilidade de sobrevivência com base em um modelo treinado.

A solução foi construída com foco em simular um ambiente real de produção, incluindo deploy em cloud, versionamento e infraestrutura como código.

---

## 🏗️ Arquitetura

Client → API Gateway → AWS Lambda (container) → Modelo ML

> ⚠️ Observação: O uso de banco de dados foi removido conforme restrição do case. A persistência é simulada em memória.

---

## 🚀 Tecnologias Utilizadas

* Python
* Docker
* AWS Lambda
* API Gateway
* Terraform
* OpenAPI (Swagger)

---

## 🔌 Endpoints

### 🔹 POST `/predict`

Realiza a predição de sobrevivência.

**Request:**

```json
{
  "passageiros": [
    {
      "Pclass": 3,
      "Sex": "male",
      "Age": 22,
      "Fare": 7.25,
      "Parch": 0,
      "SibSp": 1,
      "Embarked": "S"
    }
  ]
}
```

**Response:**

```json
[
  {
    "id": "uuid",
    "input": {...},
    "probability": 0.15
  }
]
```

---

### 🔹 GET `/sobreviventes`

Lista todos os passageiros processados.

---

### 🔹 GET `/sobreviventes/{id}`

Retorna um passageiro específico.

---

### 🔹 DELETE `/sobreviventes/{id}`

Remove um passageiro.

---

## 🧠 Decisão Arquitetural

O desafio especifica que o DynamoDB não deve ser provisionado.

Para atender a esse requisito:

* A lógica de persistência foi implementada em memória (dict Python)
* O código foi estruturado para permitir fácil substituição por um banco real

### ⚠️ Limitação

Os dados não são persistidos entre execuções da Lambda (cold start).

---

## ☁️ Deploy

A aplicação foi deployada utilizando:

* Docker + ECR para empacotamento
* AWS Lambda para execução
* API Gateway para exposição HTTP
* Terraform para provisionamento da infraestrutura

---

## 🧪 Teste da API

Exemplo de chamada:

```bash
curl -X POST https://SEU-ENDPOINT/predict \
-H "Content-Type: application/json" \
-d "{\"passageiros\":[{\"Pclass\":3,\"Sex\":\"male\",\"Age\":22,\"Fare\":7.25,\"Parch\":0,\"SibSp\":1,\"Embarked\":\"S\"}]}"
```

---

## 📦 Estrutura do Projeto

```
modelo/
  ├── app.py
  ├── inference.py
  ├── model.pkl

terraform/
  ├── main.tf

openapi.yaml
README.md
```

---

## 📈 Melhorias Futuras

* Persistência com banco real (DynamoDB)
* Versionamento de modelo
* Monitoramento (CloudWatch)
* Cache para redução de latência

---

## 🧠 Aprendizados

* Deploy de modelos ML em ambiente serverless
* Uso de Docker para portabilidade
* Integração entre serviços AWS
* Importância de IaC (Terraform)
* Adaptação de arquitetura a restrições de negócio

---

## 👨‍💻 Autor

Projeto desenvolvido como parte de um desafio técnico para Engenharia de Machine Learning.
