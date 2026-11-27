#!/usr/bin/env bash
set -e

exec granian search_api.connectors.asgi:app \
    --host 0.0.0.0 \
    --port 8000 \
    --interface asgi
