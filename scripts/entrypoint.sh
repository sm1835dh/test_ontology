#!/bin/bash
set -e

echo "======================================"
echo "  Music Copyright Ontology Pipeline"
echo "======================================"
echo ""

# 환경 변수 기본값 설정
FUSEKI_HOST=${FUSEKI_HOST:-fuseki}
FUSEKI_PORT=${FUSEKI_PORT:-3030}
FUSEKI_DATASET=${FUSEKI_DATASET:-music-copyright}

echo "Configuration:"
echo "  FUSEKI_HOST: $FUSEKI_HOST"
echo "  FUSEKI_PORT: $FUSEKI_PORT"
echo "  FUSEKI_DATASET: $FUSEKI_DATASET"
echo ""

# 파이프라인 실행
echo "Starting pipeline..."
uv run python src/main.py \
    --fuseki-host "$FUSEKI_HOST" \
    --fuseki-port "$FUSEKI_PORT" \
    --fuseki-dataset "$FUSEKI_DATASET"

# 종료 상태 저장
EXIT_CODE=$?

if [ $EXIT_CODE -eq 0 ]; then
    echo ""
    echo "======================================"
    echo "  Pipeline completed successfully!"
    echo "======================================"
    echo ""
    echo "Fuseki Web UI: http://localhost:$FUSEKI_PORT/"
    echo "SPARQL Endpoint: http://localhost:$FUSEKI_PORT/$FUSEKI_DATASET/query"
    echo ""
    echo "Container will keep running. Press Ctrl+C to stop."
    echo ""

    # 컨테이너가 종료되지 않도록 유지
    tail -f /dev/null
else
    echo ""
    echo "======================================"
    echo "  Pipeline failed with exit code: $EXIT_CODE"
    echo "======================================"
    exit $EXIT_CODE
fi
