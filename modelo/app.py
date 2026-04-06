import json
import uuid
import logging

# import boto3  # 🔒 Comentado: DynamoDB não deve ser provisionado no case
# from decimal import Decimal

from inference import predict

# =========================
# Logger
# =========================

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# =========================
# DynamoDB (DESABILITADO)
# =========================

# dynamodb = boto3.resource("dynamodb")
# table = dynamodb.Table("titanic")

# =========================
# Simulação de Banco (memória)
# =========================

DATABASE = {}

# =========================
# Helpers
# =========================

def parse_body(event):
    body = event.get("body", {})
    if isinstance(body, str):
        return json.loads(body)
    return body


def response(status, body):
    return {
        "statusCode": status,
        "body": json.dumps(body)
    }


# =========================
# Handlers
# =========================

def handle_post(body):
    passageiros = body.get("passageiros", [])

    if not passageiros:
        return response(400, {"error": "Lista de passageiros vazia"})

    results = []

    for p in passageiros:
        try:
            prediction = predict(p)

            item = {
                "id": str(uuid.uuid4()),
                "input": p,
                "probability": prediction["probability"]
            }

            # 🔒 DynamoDB (comentado)
            # table.put_item(Item=item)

            # ✅ Memória local
            DATABASE[item["id"]] = item

            results.append(item)

        except Exception as e:
            logger.error(f"Erro no passageiro: {p} - {str(e)}")
            results.append({
                "error": str(e),
                "input": p
            })

    return response(200, results)


def handle_get_all():
    return response(200, list(DATABASE.values()))


def handle_get_by_id(id):
    item = DATABASE.get(id)

    if not item:
        return response(404, {"error": "Passageiro não encontrado"})

    return response(200, item)


def handle_delete(id):
    if id in DATABASE:
        del DATABASE[id]
        return response(200, {"message": "Deletado com sucesso"})

    return response(404, {"error": "Passageiro não encontrado"})


# =========================
# Main handler
# =========================

def handler(event, context):
    logger.info(f"Event: {json.dumps(event)}")

    try:
        method = event.get("requestContext", {}).get("http", {}).get("method", "")
        path = event.get("rawPath", "")
        path_params = event.get("pathParameters") or {}

        body = parse_body(event)

        # POST
        if method == "POST":
            return handle_post(body)

        # GET ALL
        elif method == "GET" and path == "/sobreviventes":
            return handle_get_all()

        # GET BY ID
        elif method == "GET" and "id" in path_params:
            return handle_get_by_id(path_params["id"])

        # DELETE
        elif method == "DELETE" and "id" in path_params:
            return handle_delete(path_params["id"])

        else:
            return response(400, {"error": "Rota não suportada"})

    except Exception as e:
        logger.error(str(e))
        return response(500, {"error": str(e)})