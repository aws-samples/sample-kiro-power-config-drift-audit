#!/usr/bin/env bash
set -euo pipefail
ENVIRONMENT=prod
aws secretsmanager rotate-secret --secret-id "/orders-platform/${ENVIRONMENT}/payment-api-key"
