"""SHACL 검증 모듈.

RDF 데이터를 SHACL shapes로 검증합니다.
"""

from pathlib import Path
from pyshacl import validate
from rdflib import Graph


def load_graph(file_path: Path, format: str = "turtle") -> Graph:
    """RDF 파일을 로드합니다."""
    g = Graph()
    g.parse(file_path, format=format)
    return g


def validate_data(
    data_path: Path,
    shapes_path: Path,
    inference: str = "rdfs",
    abort_on_first: bool = False
) -> tuple[bool, Graph, str]:
    """RDF 데이터를 SHACL shapes로 검증합니다.

    Args:
        data_path: 검증할 RDF 데이터 파일 경로
        shapes_path: SHACL shapes 파일 경로
        inference: 추론 모드 ("rdfs", "owlrl", "both", None)
        abort_on_first: 첫 번째 오류에서 중단할지 여부

    Returns:
        tuple: (검증 통과 여부, 검증 결과 그래프, 검증 결과 텍스트)
    """
    # 데이터 그래프 로드
    data_graph = load_graph(data_path)

    # SHACL shapes 그래프 로드
    shapes_graph = load_graph(shapes_path)

    # SHACL 검증 수행
    conforms, results_graph, results_text = validate(
        data_graph,
        shacl_graph=shapes_graph,
        inference=inference,
        abort_on_first=abort_on_first,
        meta_shacl=False,
        advanced=True,
        debug=False
    )

    return conforms, results_graph, results_text


def print_validation_results(conforms: bool, results_text: str) -> None:
    """검증 결과를 출력합니다."""
    print("=" * 60)
    print("SHACL 검증 결과")
    print("=" * 60)

    if conforms:
        print("검증 통과: 모든 데이터가 SHACL shapes를 만족합니다.")
    else:
        print("검증 실패: 다음 항목들이 규칙을 위반했습니다.")
        print("-" * 60)
        print(results_text)


def run_validation(data_path: Path = None, shapes_path: Path = None, inference: str = None) -> bool:
    """SHACL 검증을 실행합니다."""
    if data_path is None:
        data_path = Path(__file__).parent.parent / "data" / "music_copyright_data.ttl"
    if shapes_path is None:
        shapes_path = Path(__file__).parent.parent / "shacl" / "music_copyright_shapes.ttl"

    print(f"데이터 파일: {data_path}")
    print(f"SHACL shapes: {shapes_path}")
    print()

    conforms, results_graph, results_text = validate_data(data_path, shapes_path, inference=inference)
    print_validation_results(conforms, results_text)

    return conforms


def create_invalid_data_for_testing() -> Path:
    """테스트용 잘못된 데이터를 생성합니다."""
    invalid_data = """
@prefix music: <http://example.org/music-copyright#> .
@prefix data: <http://example.org/music-copyright/data/> .
@prefix xsd: <http://www.w3.org/2001/XMLSchema#> .
@prefix rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#> .

# 오류 1: title 없는 MusicalWork
data:invalid_work_no_title a music:MusicalWork ;
    music:iswcCode "T-999.999.999-9" .

# 오류 2: 잘못된 ISWC 형식
data:invalid_work_bad_iswc a music:MusicalWork ;
    music:title "Invalid ISWC Test" ;
    music:iswcCode "INVALID-CODE" .

# 오류 3: recordingOf 없는 Recording
data:invalid_recording a music:Recording ;
    music:title "Recording without work" ;
    music:isrcCode "KRA492300099" .

# 오류 4: 잘못된 ISRC 형식
data:invalid_recording_bad_isrc a music:Recording ;
    music:title "Bad ISRC Recording" ;
    music:isrcCode "INVALID" ;
    music:recordingOf data:work_dynamite .

# 오류 5: 범위 밖 royaltyRate
data:invalid_license a music:License ;
    music:licenseType "streaming" ;
    music:validFrom "2024-01-01"^^xsd:date ;
    music:validUntil "2024-12-31"^^xsd:date ;
    music:royaltyRate 1.5 .

# 정상 데이터 (비교용)
data:valid_work a music:MusicalWork ;
    music:title "Valid Work" ;
    music:iswcCode "T-111.222.333-4" ;
    music:hasCreator data:valid_creator .

data:valid_creator a music:Composer ;
    music:name "Valid Composer" .

data:valid_performer a music:Performer ;
    music:name "Valid Performer" .

data:valid_recording a music:Recording ;
    music:title "Valid Recording" ;
    music:isrcCode "KRA492300001" ;
    music:recordingOf data:valid_work ;
    music:hasPerformer data:valid_performer .
"""
    output_path = Path(__file__).parent.parent / "data" / "invalid_test_data.ttl"
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(invalid_data)

    print(f"테스트용 잘못된 데이터가 {output_path}에 저장되었습니다.")
    return output_path


def test_validation_with_invalid_data() -> None:
    """잘못된 데이터로 검증 테스트를 수행합니다."""
    print("\n" + "=" * 60)
    print("테스트: 잘못된 데이터 검증")
    print("=" * 60 + "\n")

    invalid_data_path = create_invalid_data_for_testing()
    shapes_path = Path(__file__).parent.parent / "shacl" / "music_copyright_shapes.ttl"

    conforms, results_graph, results_text = validate_data(invalid_data_path, shapes_path)
    print_validation_results(conforms, results_text)

    if not conforms:
        print("\n예상대로 검증이 실패했습니다. (이것은 올바른 동작입니다)")
    else:
        print("\n경고: 잘못된 데이터가 검증을 통과했습니다!")


if __name__ == "__main__":
    # 정상 데이터 검증
    print("=== 정상 데이터 검증 ===\n")
    conforms = run_validation()

    # 잘못된 데이터 검증 테스트
    test_validation_with_invalid_data()
