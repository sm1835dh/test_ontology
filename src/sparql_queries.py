"""SPARQL 질의 모듈.

Fuseki 서버에 SPARQL 질의를 실행합니다.
"""

from SPARQLWrapper import SPARQLWrapper, JSON
from typing import Optional
import json


# 공통 프리픽스
PREFIXES = """
PREFIX music: <http://example.org/music-copyright#>
PREFIX data: <http://example.org/music-copyright/data/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX foaf: <http://xmlns.com/foaf/0.1/>
"""


class SPARQLQueryExecutor:
    """SPARQL 질의 실행기."""

    def __init__(
        self,
        endpoint: str = "http://localhost:3030/music-copyright/query"
    ):
        """SPARQLQueryExecutor 초기화.

        Args:
            endpoint: SPARQL 엔드포인트 URL
        """
        self.endpoint = endpoint
        self.sparql = SPARQLWrapper(endpoint)
        self.sparql.setReturnFormat(JSON)

    def execute_query(self, query: str, include_prefixes: bool = True) -> dict:
        """SPARQL SELECT 질의를 실행합니다.

        Args:
            query: SPARQL 질의문
            include_prefixes: 공통 프리픽스 자동 추가 여부

        Returns:
            질의 결과 딕셔너리
        """
        if include_prefixes and not query.strip().upper().startswith("PREFIX"):
            query = PREFIXES + query

        self.sparql.setQuery(query)
        try:
            results = self.sparql.query().convert()
            return results
        except Exception as e:
            return {"error": str(e)}

    def print_results(self, results: dict, title: str = "") -> None:
        """질의 결과를 보기 좋게 출력합니다."""
        if title:
            print(f"\n{'='*60}")
            print(f"  {title}")
            print(f"{'='*60}")

        if "error" in results:
            print(f"오류: {results['error']}")
            return

        if "results" not in results:
            print("결과 없음")
            return

        bindings = results["results"]["bindings"]
        if not bindings:
            print("결과 없음")
            return

        # 변수명 추출
        vars = results["head"]["vars"]

        # 컬럼 너비 계산
        widths = {var: len(var) for var in vars}
        for binding in bindings:
            for var in vars:
                if var in binding:
                    value = binding[var]["value"]
                    # URI의 경우 마지막 부분만
                    if binding[var]["type"] == "uri":
                        value = value.split("/")[-1].split("#")[-1]
                    widths[var] = max(widths[var], min(len(str(value)), 40))

        # 헤더 출력
        header = " | ".join(var.ljust(widths[var]) for var in vars)
        print(header)
        print("-" * len(header))

        # 데이터 출력
        for binding in bindings:
            row = []
            for var in vars:
                if var in binding:
                    value = binding[var]["value"]
                    if binding[var]["type"] == "uri":
                        value = value.split("/")[-1].split("#")[-1]
                    row.append(str(value)[:widths[var]].ljust(widths[var]))
                else:
                    row.append("".ljust(widths[var]))
            print(" | ".join(row))

        print(f"\n총 {len(bindings)}개 결과")


# 미리 정의된 질의들
QUERIES = {
    "all_works": {
        "title": "모든 음악 저작물 목록",
        "query": """
SELECT ?work ?title ?titleKo ?iswcCode
WHERE {
    ?work a music:MusicalWork ;
          music:title ?title .
    OPTIONAL { ?work music:titleKorean ?titleKo }
    OPTIONAL { ?work music:iswcCode ?iswcCode }
}
ORDER BY ?title
"""
    },

    "bts_recordings": {
        "title": "BTS의 모든 녹음물",
        "query": """
SELECT ?recording ?title ?releaseDate ?workTitle
WHERE {
    ?recording a music:Recording ;
               music:title ?title ;
               music:hasPerformer ?performer ;
               music:recordingOf ?work .
    ?performer music:stageName "BTS" .
    ?work music:title ?workTitle .
    OPTIONAL { ?recording music:releaseDate ?releaseDate }
}
ORDER BY ?releaseDate
"""
    },

    "iu_lyricist": {
        "title": "아이유가 작사한 곡",
        "query": """
SELECT ?work ?title ?createdDate
WHERE {
    ?work a music:MusicalWork ;
          music:title ?title ;
          music:hasLyricist ?lyricist .
    ?lyricist music:stageName "아이유" .
    OPTIONAL { ?work music:createdDate ?createdDate }
}
ORDER BY DESC(?createdDate)
"""
    },

    "cover_songs": {
        "title": "커버곡과 원곡 관계",
        "query": """
SELECT ?cover ?coverTitle ?original ?originalTitle ?performer
WHERE {
    ?cover a music:Recording ;
           music:title ?coverTitle ;
           music:isCoverOf ?original ;
           music:hasPerformer ?performerUri .
    ?original music:title ?originalTitle .
    ?performerUri music:stageName ?performer .
}
"""
    },

    "genre_stats": {
        "title": "장르별 저작물 수",
        "query": """
SELECT ?genre (COUNT(?work) as ?count)
WHERE {
    ?work a music:MusicalWork ;
          music:hasGenre ?genre .
}
GROUP BY ?genre
ORDER BY DESC(?count)
"""
    },

    "recent_releases": {
        "title": "2020년 이후 발매 녹음물",
        "query": """
SELECT ?recording ?title ?releaseDate ?performer
WHERE {
    ?recording a music:Recording ;
               music:title ?title ;
               music:releaseDate ?releaseDate ;
               music:hasPerformer ?performerUri .
    ?performerUri music:stageName ?performer .
    FILTER (?releaseDate >= "2020-01-01"^^xsd:date)
}
ORDER BY ?releaseDate
"""
    },

    "co_composers": {
        "title": "공동 작곡 저작물",
        "query": """
SELECT ?work ?title (COUNT(?composer) as ?composerCount)
WHERE {
    ?work a music:MusicalWork ;
          music:title ?title ;
          music:hasComposer ?composer .
}
GROUP BY ?work ?title
HAVING (COUNT(?composer) > 1)
"""
    },

    "licenses": {
        "title": "라이선스 정보",
        "query": """
SELECT ?license ?type ?name ?validFrom ?validUntil ?royaltyRate ?licensee
WHERE {
    ?license a music:License ;
             music:licenseType ?type ;
             music:name ?name ;
             music:validFrom ?validFrom ;
             music:validUntil ?validUntil ;
             music:royaltyRate ?royaltyRate ;
             music:licensedTo ?licenseeUri .
    ?licenseeUri music:name ?licensee .
}
ORDER BY ?validUntil
"""
    },

    "rights_holders": {
        "title": "저작권자 지분율",
        "query": """
SELECT ?work ?title ?rightsHolder ?share
WHERE {
    ?work a music:MusicalWork ;
          music:title ?title ;
          music:hasRightsHolder ?rhUri .
    ?rhUri music:name ?rightsHolder ;
           music:sharePercentage ?share .
}
ORDER BY ?work DESC(?share)
"""
    },

    "performer_stats": {
        "title": "실연자별 녹음물 수",
        "query": """
SELECT ?performer (COUNT(?recording) as ?recordingCount)
WHERE {
    ?recording a music:Recording ;
               music:hasPerformer ?performerUri .
    ?performerUri music:stageName ?performer .
}
GROUP BY ?performer
ORDER BY DESC(?recordingCount)
"""
    },

    "copyright_chain": {
        "title": "커버곡의 전체 저작권 체인",
        "query": """
SELECT ?coverTitle ?coverPerformer ?originalTitle ?originalPerformer
       ?composer ?lyricist ?rightsHolder ?sharePercent
       ?licenseType ?royaltyRate ?managedBy
WHERE {
    # 커버 녹음물
    ?cover a music:Recording ;
           music:title ?coverTitle ;
           music:isCoverOf ?originalRec ;
           music:hasPerformer ?coverPerformerUri ;
           music:recordingOf ?work .
    ?coverPerformerUri music:stageName ?coverPerformer .

    # 원본 녹음물
    ?originalRec music:title ?originalTitle ;
                 music:hasPerformer ?origPerformerUri .
    ?origPerformerUri music:stageName ?originalPerformer .

    # 원곡 저작물의 저작자 정보
    ?work music:hasComposer ?composerUri .
    ?composerUri music:stageName ?composer .

    OPTIONAL {
        ?work music:hasLyricist ?lyricistUri .
        ?lyricistUri music:stageName ?lyricist .
    }

    # 권리자와 지분율
    OPTIONAL {
        ?work music:hasRightsHolder ?rhUri .
        ?rhUri music:name ?rightsHolder ;
               music:sharePercentage ?sharePercent .
    }

    # 라이선스 정보
    OPTIONAL {
        ?work music:hasLicense ?license .
        ?license music:licenseType ?licenseType ;
                 music:royaltyRate ?royaltyRate .
    }

    # 관리단체
    OPTIONAL {
        ?composerUri music:managedBy ?orgUri .
        ?orgUri music:name ?managedBy .
    }
}
ORDER BY ?coverTitle
"""
    }
}


def run_all_queries(endpoint: str = "http://localhost:3030/music-copyright/query") -> None:
    """모든 예제 질의를 실행합니다."""
    executor = SPARQLQueryExecutor(endpoint)

    print("\n" + "=" * 60)
    print("  SPARQL 질의 실행 결과")
    print("=" * 60)

    for query_name, query_info in QUERIES.items():
        results = executor.execute_query(query_info["query"])
        executor.print_results(results, query_info["title"])
        print()


def run_single_query(
    query_name: str,
    endpoint: str = "http://localhost:3030/music-copyright/query"
) -> dict:
    """단일 질의를 실행합니다."""
    if query_name not in QUERIES:
        print(f"알 수 없는 질의: {query_name}")
        print(f"사용 가능한 질의: {', '.join(QUERIES.keys())}")
        return {}

    executor = SPARQLQueryExecutor(endpoint)
    query_info = QUERIES[query_name]
    results = executor.execute_query(query_info["query"])
    executor.print_results(results, query_info["title"])
    return results


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1:
        query_name = sys.argv[1]
        run_single_query(query_name)
    else:
        run_all_queries()
