data "aws_iam_policy_document" "lambda_assume" {
  statement {
    actions = ["sts:AssumeRole"]
    principals {
      type        = "Service"
      identifiers = ["lambda.amazonaws.com"]
    }
  }
}

resource "aws_iam_role" "api_lambda" {
  name               = "${var.project_name}-api-lambda"
  assume_role_policy = data.aws_iam_policy_document.lambda_assume.json
}

resource "aws_iam_role_policy_attachment" "api_lambda_logs" {
  role       = aws_iam_role.api_lambda.name
  policy_arn = "arn:aws:iam::aws:policy/service-role/AWSLambdaBasicExecutionRole"
}

data "aws_iam_policy_document" "items_read_only" {
  statement {
    sid = "ReadItems"
    actions = [
      "dynamodb:GetItem",
      "dynamodb:Query",
      "dynamodb:Scan",
    ]
    resources = [aws_dynamodb_table.items.arn]
  }
}

resource "aws_iam_role_policy" "items_read_only" {
  name   = "items-read-only"
  role   = aws_iam_role.api_lambda.id
  policy = data.aws_iam_policy_document.items_read_only.json
}

data "aws_iam_policy_document" "items_create" {
  statement {
    sid       = "CreateItems"
    actions   = ["dynamodb:PutItem"]
    resources = [aws_dynamodb_table.items.arn]
  }
}

resource "aws_iam_role_policy" "items_create" {
  name   = "items-create"
  role   = aws_iam_role.api_lambda.id
  policy = data.aws_iam_policy_document.items_create.json
}
