provider "aws" {
  region = "us-east-1"
}

# =========================
# IAM ROLE
# =========================

resource "aws_iam_role" "lambda_role" {
  name = "titanic-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Action = "sts:AssumeRole"
      Effect = "Allow"
      Principal = {
        Service = "lambda.amazonaws.com"
      }
    }]
  })
}

resource "aws_iam_role_policy_attachment" "lambda_basic" {
  role       = aws_iam_role.lambda_role.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

# resource "aws_iam_role_policy_attachment" "dynamo_access" {
#   role       = aws_iam_role.lambda_role.name
#   policy_arn = "arn:aws:iam::aws:policy/AmazonDynamoDBFullAccess"
# }

# =========================
# DYNAMODB
# =========================

# resource "aws_dynamodb_table" "titanic" {
#  name         = "titanic"
#  billing_mode = "PAY_PER_REQUEST"
#  hash_key     = "id"
#
#  attribute {
#    name = "id"
#    type = "S"
#  }
#}

# =========================
# LAMBDA (CONTAINER)
# =========================

resource "aws_lambda_function" "titanic" {
  function_name = "titanic-api"
  package_type  = "Image"
  image_uri = "750907156049.dkr.ecr.us-east-1.amazonaws.com/titanic-api:${var.image_tag}"

  role = aws_iam_role.lambda_role.arn

  memory_size = 1024
  timeout     = 30
}

# =========================
# API GATEWAY
# =========================

resource "aws_apigatewayv2_api" "api" {
  name          = "titanic-api"
  protocol_type = "HTTP"
}

resource "aws_apigatewayv2_integration" "lambda" {
  api_id                 = aws_apigatewayv2_api.api.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.titanic.invoke_arn
  payload_format_version = "2.0"
}

# ROTAS

resource "aws_apigatewayv2_route" "post_predict" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "POST /predict"
  target    = "integrations/${aws_apigatewayv2_integration.lambda.id}"
}

resource "aws_apigatewayv2_route" "get_all" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "GET /sobreviventes"
  target    = "integrations/${aws_apigatewayv2_integration.lambda.id}"
}

resource "aws_apigatewayv2_route" "get_by_id" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "GET /sobreviventes/{id}"
  target    = "integrations/${aws_apigatewayv2_integration.lambda.id}"
}

resource "aws_apigatewayv2_route" "delete" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "DELETE /sobreviventes/{id}"
  target    = "integrations/${aws_apigatewayv2_integration.lambda.id}"
}

# DEPLOY

resource "aws_apigatewayv2_stage" "default" {
  api_id      = aws_apigatewayv2_api.api.id
  name        = "$default"
  auto_deploy = true
}

# PERMISSÃO LAMBDA

resource "aws_lambda_permission" "api" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.titanic.function_name
  principal     = "apigateway.amazonaws.com"

  source_arn = "${aws_apigatewayv2_api.api.execution_arn}/*/*"
}