# items-service

Serverless-API zum Lesen und Anlegen von Artikeln im Katalog des Shops.

- **API Gateway (HTTP API):** `GET /items/{id}` (öffentlich), `POST /items` (IAM-Auth, SigV4)
- **Lambda (Python 3.13):** liest Artikel (`200`/`404`) und legt neue an (`201`, `400` bei ungültiger Eingabe, `409` bei existierender ID)
- **DynamoDB:** Tabelle `shop-items` (On-Demand). Die Katalogdaten pflegt der Katalog-Import.
- **CloudWatch:** Custom Metric `ItemNotFound`, Alarme auf `ItemNotFound` und Lambda-Fehler

## Deployment

Jeder Push auf `main` deployt über GitHub Actions (`.github/workflows/deploy.yml`) in das Environment `production`.
Die Pipeline meldet sich per OIDC in AWS an. Der Terraform-State liegt in S3.

Benötigte Repository-Variablen: `AWS_ACCOUNT_ID`, `AWS_DEPLOY_ROLE_ARN`, `TF_STATE_BUCKET`.

Lokal planen:

```sh
terraform init -backend-config="bucket=<state-bucket>" -backend-config="key=items-service/terraform.tfstate" -backend-config="region=eu-central-1"
terraform plan -var allowed_account_id=<account-id>
```
