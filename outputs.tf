output "api_url" {
  description = "Basis-URL der HTTP API"
  value       = aws_apigatewayv2_api.http.api_endpoint
}

output "table_name" {
  value = aws_dynamodb_table.items.name
}

output "function_name" {
  value = aws_lambda_function.api.function_name
}
