# 음악저작권 온톨로지 샘플 프로젝트

음악저작권협회를 위한 온톨로지 샘플 프로젝트입니다. RDF 기반 시맨틱 웹 기술을 활용하여 음악 저작권 데이터를 모델링, 검증, 저장, 질의하는 전체 파이프라인을 구현합니다.

## 주요 기능

- **온톨로지 설계**: 음악 저작물, 저작자, 실연자, 녹음물, 라이선스 등 음악저작권 도메인 모델링
- **RDF 변환**: JSON 샘플 데이터를 RDF(Turtle, RDF/XML, JSON-LD) 형식으로 변환
- **SHACL 검증**: 데이터 무결성 검증을 위한 SHACL shapes 정의 및 검증
- **Fuseki 연동**: Apache Jena Fuseki 서버를 통한 트리플 스토어 관리
- **SPARQL 질의**: 다양한 예제 SPARQL 질의 제공
- **Docker 지원**: 전체 환경을 Docker로 컨테이너화

## 프로젝트 구조

```
test_ontology/
├── pyproject.toml              # uv 프로젝트 설정
├── Dockerfile                  # Python 앱 Docker 이미지
├── docker-compose.yml          # Docker Compose 설정
├── README.md
├── ontology/
│   └── music_copyright.ttl     # 온톨로지 스키마 (OWL/RDFS)
├── shacl/
│   └── music_copyright_shapes.ttl  # SHACL 검증 규칙
├── data/
│   ├── sample_data.json        # 원본 샘플 데이터
│   ├── music_copyright_data.ttl    # RDF 데이터 (Turtle)
│   ├── music_copyright_data.rdf    # RDF 데이터 (RDF/XML)
│   ├── music_copyright_data.jsonld # RDF 데이터 (JSON-LD)
│   └── music_copyright_data.nt     # RDF 데이터 (N-Triples)
├── queries/
│   └── example_queries.rq      # SPARQL 질의 예제
├── src/
│   ├── __init__.py
│   ├── generate_sample_data.py # 샘플 데이터 생성
│   ├── rdf_converter.py        # RDF 변환
│   ├── shacl_validator.py      # SHACL 검증
│   ├── fuseki_loader.py        # Fuseki 데이터 로드
│   ├── sparql_queries.py       # SPARQL 질의 실행
│   └── main.py                 # 메인 파이프라인
└── scripts/
    └── entrypoint.sh           # Docker 엔트리포인트
```

## 온톨로지 구조

### 클래스 (Classes)

| 클래스 | 설명 |
|--------|------|
| `music:MusicalWork` | 음악 저작물 (곡) |
| `music:Creator` | 저작자 (작곡가, 작사가) |
| `music:Composer` | 작곡가 (Creator 하위 클래스) |
| `music:Lyricist` | 작사가 (Creator 하위 클래스) |
| `music:RightsHolder` | 저작권자 |
| `music:Performer` | 실연자 (가수, 연주자) |
| `music:Recording` | 음반/녹음물 |
| `music:License` | 이용허락 |
| `music:Organization` | 기관 |
| `music:CopyrightCollectiveSociety` | 저작권 신탁관리단체 |

### 주요 속성 (Properties)

| 속성 | 도메인 | 범위 | 설명 |
|------|--------|------|------|
| `music:hasComposer` | MusicalWork | Composer | 작곡가 관계 |
| `music:hasLyricist` | MusicalWork | Lyricist | 작사가 관계 |
| `music:hasPerformer` | Recording | Performer | 실연자 관계 |
| `music:recordingOf` | Recording | MusicalWork | 원곡 관계 |
| `music:isCoverOf` | Recording | Recording | 커버 관계 |
| `music:hasLicense` | MusicalWork | License | 라이선스 관계 |
| `music:iswcCode` | MusicalWork | xsd:string | ISWC 코드 |
| `music:isrcCode` | Recording | xsd:string | ISRC 코드 |

## 샘플 데이터

한국 음악 예시를 기반으로 한 샘플 데이터:

- **음악 저작물**: Dynamite, 봄날, LILAC, Celebrity, 밤편지
- **저작자**: 방시혁, Pdogg, 아이유, 이종훈, 제휘 등
- **실연자**: BTS, 아이유, 태연 등
- **녹음물**: 원곡 5개 + 커버 2개
- **라이선스**: 스트리밍, 방송, 영상 동기화

## 설치 및 실행

### 요구 사항

- Python 3.12+
- uv (Python 패키지 관리자)
- Docker & Docker Compose (선택)

### 로컬 실행 (uv)

```bash
# 프로젝트 클론
git clone <repository-url>
cd test_ontology

# uv 설치 (설치되어 있지 않은 경우)
curl -LsSf https://astral.sh/uv/install.sh | sh

# 의존성 설치
uv sync

# 파이프라인 실행 (Fuseki 없이)
uv run python src/main.py --skip-fuseki

# 또는 개별 모듈 실행
uv run python src/generate_sample_data.py  # 샘플 데이터 생성
uv run python src/rdf_converter.py         # RDF 변환
uv run python src/shacl_validator.py       # SHACL 검증
```

### Docker 실행

```bash
# 전체 환경 빌드 및 실행
docker-compose up --build

# 또는 Fuseki만 실행 (개발 모드)
docker-compose --profile dev up fuseki-only

# 로컬에서 파이프라인 실행
uv run python src/main.py
```

### Fuseki 접속

- **웹 UI**: http://localhost:3030/
- **SPARQL 엔드포인트**: http://localhost:3030/music-copyright/query
- **관리자 비밀번호**: admin123

## SPARQL 질의 예제

### 모든 음악 저작물 조회

```sparql
PREFIX music: <http://example.org/music-copyright#>

SELECT ?work ?title ?iswcCode
WHERE {
    ?work a music:MusicalWork ;
          music:title ?title .
    OPTIONAL { ?work music:iswcCode ?iswcCode }
}
ORDER BY ?title
```

### BTS의 모든 녹음물 조회

```sparql
PREFIX music: <http://example.org/music-copyright#>

SELECT ?recording ?title ?releaseDate
WHERE {
    ?recording a music:Recording ;
               music:title ?title ;
               music:hasPerformer ?performer .
    ?performer music:stageName "BTS" .
    OPTIONAL { ?recording music:releaseDate ?releaseDate }
}
```

### 커버곡과 원곡 관계 조회

```sparql
PREFIX music: <http://example.org/music-copyright#>

SELECT ?cover ?coverTitle ?original ?originalTitle ?performer
WHERE {
    ?cover a music:Recording ;
           music:title ?coverTitle ;
           music:isCoverOf ?original ;
           music:hasPerformer ?performerUri .
    ?original music:title ?originalTitle .
    ?performerUri music:stageName ?performer .
}
```

더 많은 질의 예제는 `queries/example_queries.rq` 파일을 참조하세요.

## CLI 옵션

```bash
# 전체 파이프라인 실행
uv run python src/main.py

# Fuseki 로드 건너뛰기
uv run python src/main.py --skip-fuseki

# SPARQL 질의 건너뛰기
uv run python src/main.py --skip-queries

# 특정 SPARQL 질의만 실행
uv run python src/main.py --query all_works
uv run python src/main.py --query bts_recordings
uv run python src/main.py --query iu_lyricist

# Fuseki 서버 설정
uv run python src/main.py --fuseki-host localhost --fuseki-port 3030 --fuseki-dataset music-copyright
```

## SHACL 검증 규칙

- **MusicalWork**: title 필수, ISWC 코드 형식 검증 (T-XXX.XXX.XXX-X)
- **Recording**: recordingOf 필수, ISRC 코드 형식 검증, 실연자 필수
- **License**: licenseType 필수 (streaming/broadcast/sync 등), 유효기간 필수, royaltyRate 0~1 범위
- **Creator/Performer**: name 필수

## 기술 스택

- **Python 3.12+**: 메인 프로그래밍 언어
- **uv**: Python 패키지 관리자
- **rdflib**: RDF 데이터 생성 및 처리
- **pyshacl**: SHACL 검증
- **SPARQLWrapper**: SPARQL 질의 클라이언트
- **Apache Jena Fuseki**: 트리플 스토어 서버
- **Docker**: 컨테이너화

## 라이선스

이 프로젝트는 내부 샘플용으로 제작되었습니다.

## 참고 자료

- [RDF 1.1 Primer](https://www.w3.org/TR/rdf11-primer/)
- [SHACL Specification](https://www.w3.org/TR/shacl/)
- [SPARQL 1.1 Query Language](https://www.w3.org/TR/sparql11-query/)
- [Apache Jena Fuseki](https://jena.apache.org/documentation/fuseki2/)
