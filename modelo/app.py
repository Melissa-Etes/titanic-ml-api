import json
import uuid
import logging
import boto3
from decimal import Decimal
from inference import predict

# Logger (CloudWatch)
logger = logging.getLogger()
logger.setLevel(logging.INFO)

# DynamoDB
dynamodb = boto3.resource("dynamodb")
table = dynamodb.Table("titanic")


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


def convert_floats(obj):
    if isinstance(obj, float):
        return Decimal(str(obj))
    elif isinstance(obj, dict):
        return {k: convert_floats(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [convert_floats(i) for i in obj]
    return obj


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

            table.put_item(Item=convert_floats(item))

            results.append(item)

        except Exception as e:
            logger.error(f"Erro no passageiro: {p} - {str(e)}")
            results.append({
                "error": str(e),
                "input": p
            })

    return response(200, results)


def handle_get_all():
    result = table.scan()
    items = decimal_to_float(result.get("Items", []))
    return response(200, items)

def handle_get_by_id(id):
    result = table.get_item(Key={"id": id})

    if "Item" not in result:
        return response(404, {"error": "Passageiro não encontrado"})

    item = decimal_to_float(result["Item"])
    return response(200, item)


def handle_delete(id):
    table.delete_item(Key={"id": id})
    return response(200, {"message": "Deletado com sucesso"})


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

        # POST /sobreviventes
        if method == "POST":
            return handle_post(body)

        # GET /sobreviventes
        elif method == "GET" and path == "/sobreviventes":
            return handle_get_all()

        # GET /sobreviventes/{id}
        elif method == "GET" and "id" in path_params:
            return handle_get_by_id(path_params["id"])

        # DELETE /sobreviventes/{id}
        elif method == "DELETE" and "id" in path_params:
            return handle_delete(path_params["id"])

        else:
            return response(400, {"error": "Rota não suportada"})

    except Exception as e:
        logger.error(str(e))
        return response(500, {"error": str(e)})

def decimal_to_float(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    elif isinstance(obj, dict):
        return {k: decimal_to_float(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [decimal_to_float(i) for i in obj]
    return obj