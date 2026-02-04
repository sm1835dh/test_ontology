"""메인 파이프라인 모듈.

전체 온톨로지 데이터 파이프라인을 실행합니다:
1. 샘플 데이터 생성
2. RDF 변환
3. SHACL 검증
4. Fuseki 서버 로드
5. SPARQL 질의 실행
"""

import argparse
import sys
from pathlib import Path

# 프로젝트 루트를 Python 경로에 추가
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from src.generate_sample_data import save_sample_data
from src.rdf_converter import convert_json_to_rdf, export_formats
from src.shacl_validator import run_validation
from src.fuseki_loader import load_data_to_fuseki, FusekiLoader
from src.sparql_queries import run_all_queries, run_single_query
from src.graph_visualizer import visualize_graph


def step_separator(step_name: str) -> None:
    """단계 구분선을 출력합니다."""
    print()
    print("=" * 70)
    print(f"  STEP: {step_name}")
    print("=" * 70)
    print()


def run_pipeline(
    skip_fuseki: bool = False,
    skip_queries: bool = False,
    skip_visualization: bool = False,
    fuseki_host: str = "localhost",
    fuseki_port: int = 3030,
    fuseki_dataset: str = "music-copyright"
) -> bool:
    """전체 파이프라인을 실행합니다.

    Args:
        skip_fuseki: Fuseki 로드 건너뛰기
        skip_queries: SPARQL 질의 건너뛰기
        skip_visualization: 그래프 시각화 건너뛰기
        fuseki_host: Fuseki 서버 호스트
        fuseki_port: Fuseki 서버 포트
        fuseki_dataset: Fuseki 데이터셋 이름

    Returns:
        파이프라인 성공 여부
    """
    data_dir = project_root / "data"
    data_dir.mkdir(parents=True, exist_ok=True)

    # Step 1: 샘플 데이터 생성
    step_separator("1. 샘플 데이터 생성")
    json_path = save_sample_data(data_dir / "sample_data.json")

    # Step 2: RDF 변환
    step_separator("2. RDF 변환")
    ttl_path = data_dir / "music_copyright_data.ttl"
    graph = convert_json_to_rdf(json_path, ttl_path)
    export_formats(graph, ttl_path)

    # Step 2.5: 그래프 시각화
    if not skip_visualization:
        step_separator("2.5. 그래프 시각화")
        output_dir = project_root / "output"
        output_dir.mkdir(parents=True, exist_ok=True)
        html_path = output_dir / "music_copyright_graph.html"
        visualize_graph(graph, html_path)
    else:
        print("\n(그래프 시각화 건너뜀)")

    # Step 3: SHACL 검증
    step_separator("3. SHACL 검증")
    shapes_path = project_root / "shacl" / "music_copyright_shapes.ttl"
    is_valid = run_validation(ttl_path, shapes_path)

    if not is_valid:
        print("\n경고: SHACL 검증에 실패했습니다.")
        print("데이터를 수정하고 다시 실행해주세요.")
        # 검증 실패해도 계속 진행 (데모 목적)

    # Step 4: Fuseki 서버 로드
    if not skip_fuseki:
        step_separator("4. Fuseki 서버에 데이터 로드")
        fuseki_success = load_data_to_fuseki(
            ttl_path,
            host=fuseki_host,
            port=fuseki_port,
            dataset=fuseki_dataset,
            wait_for_server=True
        )

        if not fuseki_success:
            print("\nFuseki 서버 로드에 실패했습니다.")
            print("Fuseki 서버가 실행 중인지 확인해주세요.")
            print("  docker-compose up fuseki")
            if not skip_queries:
                return False
    else:
        print("\n(Fuseki 로드 건너뜀)")

    # Step 5: SPARQL 질의 실행
    if not skip_queries and not skip_fuseki:
        step_separator("5. SPARQL 질의 실행")
        endpoint = f"http://{fuseki_host}:{fuseki_port}/{fuseki_dataset}/query"
        run_all_queries(endpoint)
    else:
        print("\n(SPARQL 질의 건너뜀)")

    # 완료
    step_separator("파이프라인 완료")
    print("모든 단계가 완료되었습니다.")
    print()
    print("생성된 파일:")
    print(f"  - 샘플 데이터 (JSON): {json_path}")
    print(f"  - RDF 데이터 (Turtle): {ttl_path}")
    print(f"  - RDF 데이터 (RDF/XML): {ttl_path.with_suffix('.rdf')}")
    print(f"  - RDF 데이터 (JSON-LD): {ttl_path.with_suffix('.jsonld')}")
    print(f"  - RDF 데이터 (N-Triples): {ttl_path.with_suffix('.nt')}")
    if not skip_visualization:
        print(f"  - 그래프 시각화 (HTML): {project_root / 'output' / 'music_copyright_graph.html'}")

    if not skip_fuseki:
        print()
        print("Fuseki 서버 접속:")
        print(f"  - 웹 UI: http://{fuseki_host}:{fuseki_port}/")
        print(f"  - SPARQL 엔드포인트: http://{fuseki_host}:{fuseki_port}/{fuseki_dataset}/query")

    return True


def main():
    """메인 함수."""
    parser = argparse.ArgumentParser(
        description="음악저작권 온톨로지 데이터 파이프라인"
    )
    parser.add_argument(
        "--skip-fuseki",
        action="store_true",
        help="Fuseki 서버 로드 건너뛰기"
    )
    parser.add_argument(
        "--skip-queries",
        action="store_true",
        help="SPARQL 질의 실행 건너뛰기"
    )
    parser.add_argument(
        "--skip-visualization",
        action="store_true",
        help="그래프 시각화 건너뛰기"
    )
    parser.add_argument(
        "--fuseki-host",
        default="localhost",
        help="Fuseki 서버 호스트 (기본값: localhost)"
    )
    parser.add_argument(
        "--fuseki-port",
        type=int,
        default=3030,
        help="Fuseki 서버 포트 (기본값: 3030)"
    )
    parser.add_argument(
        "--fuseki-dataset",
        default="music-copyright",
        help="Fuseki 데이터셋 이름 (기본값: music-copyright)"
    )
    parser.add_argument(
        "--query",
        type=str,
        help="특정 SPARQL 질의만 실행 (all_works, bts_recordings, etc.)"
    )

    args = parser.parse_args()

    print()
    print("╔════════════════════════════════════════════════════════════════════╗")
    print("║        음악저작권 온톨로지 샘플 프로젝트                           ║")
    print("║        Music Copyright Ontology Sample Project                     ║")
    print("╚════════════════════════════════════════════════════════════════════╝")
    print()

    # 특정 질의만 실행하는 경우
    if args.query:
        endpoint = f"http://{args.fuseki_host}:{args.fuseki_port}/{args.fuseki_dataset}/query"
        run_single_query(args.query, endpoint)
        return

    # 전체 파이프라인 실행
    success = run_pipeline(
        skip_fuseki=args.skip_fuseki,
        skip_queries=args.skip_queries,
        skip_visualization=args.skip_visualization,
        fuseki_host=args.fuseki_host,
        fuseki_port=args.fuseki_port,
        fuseki_dataset=args.fuseki_dataset
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
