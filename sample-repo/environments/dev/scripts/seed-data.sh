#!/usr/bin/env bash
set -euo pipefail
ENVIRONMENT=dev
aws dynamodb batch-write-item --request-items "file://seed/orders-${ENVIRONMENT}.json"
