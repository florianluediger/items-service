resource "aws_cloudwatch_metric_alarm" "item_not_found" {
  alarm_name          = "${var.project_name}-item-not-found"
  alarm_description   = "Viele Anfragen auf nicht existierende Items"
  namespace           = local.metric_namespace
  metric_name         = "ItemNotFound"
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 5
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
}

resource "aws_cloudwatch_metric_alarm" "lambda_errors" {
  alarm_name          = "${var.project_name}-api-errors"
  alarm_description   = "Fehler in der API-Lambda"
  namespace           = "AWS/Lambda"
  metric_name         = "Errors"
  dimensions          = { FunctionName = aws_lambda_function.api.function_name }
  statistic           = "Sum"
  period              = 300
  evaluation_periods  = 1
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
}
