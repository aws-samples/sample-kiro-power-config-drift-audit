#!/usr/bin/env bash
set -euo pipefail
ENVIRONMENT=uat
aws dynamodb batch-write-item --request-items "file://seed/orders-${ENVIRONMENT}.json"
