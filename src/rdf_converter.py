"""RDF 변환 모듈.

JSON 샘플 데이터를 RDF/Turtle 형식으로 변환합니다.
"""

import json
from pathlib import Path
from rdflib import Graph, Namespace, Literal, URIRef, BNode
from rdflib.namespace import RDF, RDFS, XSD, OWL, FOAF


# 네임스페이스 정의
MUSIC = Namespace("http://example.org/music-copyright#")
SCHEMA = Namespace("http://schema.org/")
DATA = Namespace("http://example.org/music-copyright/data/")


def create_graph() -> Graph:
    """새 RDF 그래프를 생성하고 네임스페이스를 바인딩합니다."""
    g = Graph()
    g.bind("music", MUSIC)
    g.bind("schema", SCHEMA)
    g.bind("data", DATA)
    g.bind("foaf", FOAF)
    g.bind("xsd", XSD)
    g.bind("rdf", RDF)
    g.bind("rdfs", RDFS)
    g.bind("owl", OWL)
    return g


def convert_organizations(g: Graph, organizations: list) -> None:
    """기관 데이터를 RDF로 변환합니다."""
    for org in organizations:
        org_uri = DATA[org["id"]]
        org_type = MUSIC.CopyrightCollectiveSociety if org["type"] == "CopyrightCollectiveSociety" else MUSIC.Organization

        g.add((org_uri, RDF.type, org_type))
        g.add((org_uri, MUSIC.name, Literal(org["name"], lang="ko")))
        g.add((org_uri, MUSIC.name, Literal(org["name_en"], lang="en")))
        if org.get("acronym"):
            g.add((org_uri, RDFS.label, Literal(org["acronym"])))


def convert_creators(g: Graph, creators: list) -> None:
    """저작자 데이터를 RDF로 변환합니다."""
    for creator in creators:
        creator_uri = DATA[creator["id"]]

        # 역할에 따른 타입 설정
        if creator["role"] == "Composer":
            g.add((creator_uri, RDF.type, MUSIC.Composer))
        elif creator["role"] == "Lyricist":
            g.add((creator_uri, RDF.type, MUSIC.Lyricist))
        else:
            g.add((creator_uri, RDF.type, MUSIC.Creator))

        g.add((creator_uri, MUSIC.name, Literal(creator["name"], lang="ko")))
        g.add((creator_uri, MUSIC.stageName, Literal(creator["stage_name"])))
        g.add((creator_uri, FOAF.name, Literal(creator["name"])))

        if creator.get("managed_by"):
            g.add((creator_uri, MUSIC.managedBy, DATA[creator["managed_by"]]))


def convert_performers(g: Graph, performers: list) -> None:
    """실연자 데이터를 RDF로 변환합니다."""
    for performer in performers:
        performer_uri = DATA[performer["id"]]

        g.add((performer_uri, RDF.type, MUSIC.Performer))
        g.add((performer_uri, MUSIC.name, Literal(performer["name"], lang="ko")))
        g.add((performer_uri, MUSIC.stageName, Literal(performer["stage_name"])))
        g.add((performer_uri, FOAF.name, Literal(performer["name"])))

        if performer.get("members"):
            for member in performer["members"]:
                g.add((performer_uri, SCHEMA.member, Literal(member)))

        if performer.get("managed_by"):
            g.add((performer_uri, MUSIC.managedBy, DATA[performer["managed_by"]]))


def convert_musical_works(g: Graph, works: list) -> None:
    """음악 저작물 데이터를 RDF로 변환합니다."""
    for work in works:
        work_uri = DATA[work["id"]]

        g.add((work_uri, RDF.type, MUSIC.MusicalWork))
        g.add((work_uri, MUSIC.title, Literal(work["title"])))
        g.add((work_uri, MUSIC.titleKorean, Literal(work["title_ko"], lang="ko")))
        g.add((work_uri, MUSIC.iswcCode, Literal(work["iswc_code"])))
        g.add((work_uri, MUSIC.createdDate, Literal(work["created_date"], datatype=XSD.date)))

        # 장르
        if work.get("genre"):
            g.add((work_uri, MUSIC.hasGenre, MUSIC[work["genre"]]))

        # 작곡가
        for composer_id in work.get("composers", []):
            g.add((work_uri, MUSIC.hasComposer, DATA[composer_id]))

        # 작사가
        for lyricist_id in work.get("lyricists", []):
            g.add((work_uri, MUSIC.hasLyricist, DATA[lyricist_id]))

        # 저작권자
        for rh in work.get("rights_holders", []):
            rh_uri = DATA[rh["id"]]
            g.add((rh_uri, RDF.type, MUSIC.RightsHolder))
            g.add((rh_uri, MUSIC.name, Literal(rh["name"])))
            g.add((rh_uri, MUSIC.sharePercentage, Literal(rh["share"], datatype=XSD.decimal)))
            g.add((work_uri, MUSIC.hasRightsHolder, rh_uri))


def convert_recordings(g: Graph, recordings: list) -> None:
    """녹음물 데이터를 RDF로 변환합니다."""
    for rec in recordings:
        rec_uri = DATA[rec["id"]]

        g.add((rec_uri, RDF.type, MUSIC.Recording))
        g.add((rec_uri, MUSIC.title, Literal(rec["title"])))
        g.add((rec_uri, MUSIC.isrcCode, Literal(rec["isrc_code"])))
        g.add((rec_uri, MUSIC.releaseDate, Literal(rec["release_date"], datatype=XSD.date)))
        g.add((rec_uri, MUSIC.duration, Literal(rec["duration"], datatype=XSD.duration)))

        # 원곡 연결
        g.add((rec_uri, MUSIC.recordingOf, DATA[rec["musical_work"]]))

        # 실연자
        for performer_id in rec.get("performers", []):
            g.add((rec_uri, MUSIC.hasPerformer, DATA[performer_id]))

        # 커버 원본
        if rec.get("is_cover_of"):
            g.add((rec_uri, MUSIC.isCoverOf, DATA[rec["is_cover_of"]]))


def convert_licenses(g: Graph, licenses: list) -> None:
    """라이선스 데이터를 RDF로 변환합니다."""
    for lic in licenses:
        lic_uri = DATA[lic["id"]]

        g.add((lic_uri, RDF.type, MUSIC.License))
        g.add((lic_uri, MUSIC.licenseType, Literal(lic["type"])))
        g.add((lic_uri, MUSIC.name, Literal(lic["name"], lang="ko")))
        g.add((lic_uri, MUSIC.validFrom, Literal(lic["valid_from"], datatype=XSD.date)))
        g.add((lic_uri, MUSIC.validUntil, Literal(lic["valid_until"], datatype=XSD.date)))
        g.add((lic_uri, MUSIC.royaltyRate, Literal(lic["royalty_rate"], datatype=XSD.decimal)))

        # 라이선스 허여 대상 (조직)
        licensee_uri = DATA[lic["id"] + "_licensee"]
        g.add((licensee_uri, RDF.type, MUSIC.Organization))
        g.add((licensee_uri, MUSIC.name, Literal(lic["licensed_to"])))
        g.add((lic_uri, MUSIC.licensedTo, licensee_uri))

        # 적용 저작물
        for work_id in lic.get("works", []):
            g.add((DATA[work_id], MUSIC.hasLicense, lic_uri))


def convert_json_to_rdf(json_path: Path, output_path: Path = None) -> Graph:
    """JSON 샘플 데이터를 RDF로 변환합니다."""
    with open(json_path, "r", encoding="utf-8") as f:
        data = json.load(f)

    g = create_graph()

    # 온톨로지 스키마 임포트
    ontology_path = json_path.parent.parent / "ontology" / "music_copyright.ttl"
    if ontology_path.exists():
        g.parse(ontology_path, format="turtle")

    # 데이터 변환
    convert_organizations(g, data.get("organizations", []))
    convert_creators(g, data.get("creators", []))
    convert_performers(g, data.get("performers", []))
    convert_musical_works(g, data.get("musical_works", []))
    convert_recordings(g, data.get("recordings", []))
    convert_licenses(g, data.get("licenses", []))

    # 파일로 저장
    if output_path is None:
        output_path = json_path.parent / "music_copyright_data.ttl"

    g.serialize(destination=output_path, format="turtle")

    print(f"RDF 데이터가 {output_path}에 저장되었습니다.")
    print(f"  - 총 트리플 수: {len(g)}개")

    return g


def export_formats(g: Graph, base_path: Path) -> None:
    """다양한 RDF 형식으로 내보냅니다."""
    # RDF/XML
    rdf_xml_path = base_path.with_suffix(".rdf")
    g.serialize(destination=rdf_xml_path, format="xml")
    print(f"RDF/XML 저장: {rdf_xml_path}")

    # JSON-LD
    jsonld_path = base_path.with_suffix(".jsonld")
    g.serialize(destination=jsonld_path, format="json-ld")
    print(f"JSON-LD 저장: {jsonld_path}")

    # N-Triples
    nt_path = base_path.with_suffix(".nt")
    g.serialize(destination=nt_path, format="nt")
    print(f"N-Triples 저장: {nt_path}")


if __name__ == "__main__":
    json_path = Path(__file__).parent.parent / "data" / "sample_data.json"
    output_path = Path(__file__).parent.parent / "data" / "music_copyright_data.ttl"

    g = convert_json_to_rdf(json_path, output_path)
    export_formats(g, output_path)
