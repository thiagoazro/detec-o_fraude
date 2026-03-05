🏦 Fraud Detection MLOps

XGBoost + MLflow (in-cluster) + Docker + Kubernetes

Projeto prático de MLOps simulando um pipeline real de detecção de fraudes bancárias com:

Dataset grande (milhões de transações em CSV)

Treinamento com XGBoost

Tracking e Model Registry com MLflow rodando no cluster

Serving com FastAPI

Orquestração com Kubernetes

Containers separados para treino e serving

🏗️ Arquitetura

MLflow Tracking Server roda dentro do Kubernetes.

Dataset é montado via PersistentVolumeClaim (PVC).

Um Kubernetes Job:

Lê o CSV existente

Treina XGBoost

Loga métricas e artefatos no MLflow

Registra modelo no Model Registry

Promove para estágio Production

Um Deployment de Serving:

Carrega modelo via models:/fraud-xgb/Production

Expõe API REST (/health, /predict)

📂 Estrutura do Projeto
fraud-mlops-xgb/
│
├── docker/
│   ├── Dockerfile.mlflow
│   ├── Dockerfile.train
│   └── Dockerfile.serve
│
├── k8s/
│   ├── 00-namespace.yaml
│   ├── 01-mlflow-pvc.yaml
│   ├── 02-mlflow-deployment.yaml
│   ├── 03-mlflow-service.yaml
│   ├── 04-train-job.yaml
│   ├── 05-serve-deployment.yaml
│   ├── 06-serve-service.yaml
│   ├── 07-data-pvc.yml
│   └── 08-upload-pod.yaml
│
├── src/
│   ├── train.py
│   └── serve.py
│
├── requirements-train.txt
├── requirements-serve.txt
├── transactions_1M.csv
└── README.md

🐳 Build & Push das Imagens

Substitua SEU_REGISTRY pelo seu Docker Hub ou GHCR.

docker build -f docker/Dockerfile.mlflow -t SEU_REGISTRY/mlflow-server:latest .
docker build -f docker/Dockerfile.train  -t SEU_REGISTRY/fraud-train:latest .
docker build -f docker/Dockerfile.serve  -t SEU_REGISTRY/fraud-serve:latest .

docker push SEU_REGISTRY/mlflow-server:latest
docker push SEU_REGISTRY/fraud-train:latest
docker push SEU_REGISTRY/fraud-serve:latest

🚀 Deploy no Kubernetes
1️⃣ Criar Namespace
kubectl apply -f k8s/00-namespace.yaml

2️⃣ Subir MLflow
kubectl apply -f k8s/01-mlflow-pvc.yaml
kubectl apply -f k8s/02-mlflow-deployment.yaml
kubectl apply -f k8s/03-mlflow-service.yaml


Verificar:

kubectl -n mlops-demo get pods

3️⃣ Criar PVC de Dados
kubectl apply -f k8s/07-data-pvc.yml

4️⃣ Upload do CSV para o PVC

Criar pod temporário:

kubectl apply -f k8s/08-upload-pod.yaml


Copiar o arquivo:

kubectl -n mlops-demo cp ./transactions_1M.csv data-uploader:/data/transactions_1M.csv


Conferir:

kubectl -n mlops-demo exec -it data-uploader -- ls -lh /data


Remover pod:

kubectl -n mlops-demo delete pod data-uploader

5️⃣ Rodar Treinamento (Job)
kubectl apply -f k8s/04-train-job.yaml
kubectl -n mlops-demo logs -f job/fraud-train-job


Ao final, o modelo estará:

Registrado como fraud-xgb

Promovido para estágio Production

6️⃣ Subir API de Serving
kubectl apply -f k8s/05-serve-deployment.yaml
kubectl apply -f k8s/06-serve-service.yaml


Verificar:

kubectl -n mlops-demo get pods
kubectl -n mlops-demo get svc

🔍 Validação
📊 MLflow UI
kubectl -n mlops-demo port-forward svc/mlflow-svc 5000:5000


Abra:

http://localhost:5000


Você deverá visualizar:

Experimento fraud-xgb-mlops

Métricas (AUPRC, AUROC, Recall@Precision)

Artefatos (confusion_matrix.png)

Modelo registrado no Registry

🔎 Teste do Serving
kubectl -n mlops-demo port-forward svc/fraud-serving-svc 8000:8000
curl http://localhost:8000/health


Resposta esperada:

{
  "status": "ok",
  "model_uri": "models:/fraud-xgb/Production"
}

🔮 Teste de Predição

A API espera 12 features na ordem:

amount, hour, dow, channel, international, new_merchant,
acct_age_days, txn_count_24h, txn_amount_24h,
distance_km, device_change, ip_risk


Exemplo:

curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"x":[[120.0,14,2,1,0,0,400,2,220.0,3.2,0,0.15]]}'

📈 Métricas Avaliadas

AUPRC (principal para fraude)

AUROC

Precision @ threshold

Recall @ target precision

Matriz de Confusão

O threshold é selecionado automaticamente para manter:

Precision ≥ 0.90

🧠 Conceitos MLOps Demonstrados

✔ Separação de ambientes (train vs serve)
✔ Versionamento e Registry de modelos
✔ MLflow rodando dentro do cluster
✔ Job batch para treino
✔ Deployment para serving
✔ Uso de PVC para dados
✔ Health checks e probes
✔ Modelo carregado dinamicamente via stage Production

🎓 Observação Final

Este projeto simula um pipeline real de detecção de fraude bancária, cobrindo:

Ciclo completo de vida do modelo

Governança via Model Registry

Deploy reproduzível

Separação clara entre dados, treino e serving

flowchart TB
  %% =========================
  %% MLOps Fraud Detection Stack
  %% =========================

  subgraph DEV["Repositório / Fonte"]
    CSV["transactions_1M.csv\n(1M+ transações)"]
    SRC["src/\ntrain.py | serve.py"]
    DOCKER["docker/\nDockerfile.train | Dockerfile.serve | Dockerfile.mlflow"]
    K8S["k8s/\nmanifests YAML"]
  end

  subgraph KUBE["Kubernetes Cluster (namespace: mlops-demo)"]
    subgraph STORAGE["Persistent Volumes"]
      PVC_MLFLOW["PVC: mlflow-pvc\n(SQLite + artifacts)"]
      PVC_DATA["PVC: data-pvc\nDataset CSV"]
    end

    subgraph MLFLOW["MLflow Tracking + Model Registry"]
      MLFLOW_DEP["Deployment: mlflow\nmlflow-server:latest"]
      MLFLOW_SVC["Service: mlflow-svc\nClusterIP :5000"]
    end

    subgraph TRAINING["Training"]
      TRAIN_JOB["Job: fraud-train-job\nfraud-train:latest\n(XGBoost)"]
    end

    subgraph SERVING["Serving"]
      SERVE_DEP["Deployment: fraud-serving\nfraud-serve:latest\n(FastAPI)"]
      SERVE_SVC["Service: fraud-serving-svc\nNodePort :30080 -> :8000"]
      HEALTH["/health"]
      PRED["/predict"]
    end
  end

  %% Data loading path
  CSV -->|kubectl cp| PVC_DATA
  PVC_DATA -->|mount /data| TRAIN_JOB

  %% MLflow persistence
  PVC_MLFLOW --> MLFLOW_DEP
  MLFLOW_DEP --> MLFLOW_SVC

  %% Training logs & registry
  TRAIN_JOB -->|log params/metrics/artifacts| MLFLOW_SVC
  TRAIN_JOB -->|register model\npromote to Production| MLFLOW_SVC

  %% Serving loads model
  SERVE_DEP -->|load model via\nmodels:/fraud-xgb/Production| MLFLOW_SVC
  SERVE_DEP --> SERVE_SVC
  SERVE_SVC --> HEALTH
  SERVE_SVC --> PRED

  %% Source to cluster
  SRC --> DOCKER --> K8S
