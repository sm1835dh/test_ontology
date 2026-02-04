"""그래프 시각화 모듈.

RDF 그래프를 인터랙티브 HTML로 시각화합니다.
"""

from pathlib import Path
from typing import Optional
from rdflib import Graph, Namespace, RDF, RDFS, URIRef, Literal, BNode
from pyvis.network import Network
import networkx as nx


# 네임스페이스 정의
MUSIC = Namespace("http://example.org/music-copyright#")
DATA = Namespace("http://example.org/music-copyright/data/")

# 클래스별 색상 정의
CLASS_COLORS = {
    "MusicalWork": "#4285F4",      # 파랑
    "Recording": "#34A853",         # 초록
    "Composer": "#FBBC05",          # 노랑
    "Lyricist": "#FF9800",          # 주황
    "Creator": "#FF9800",           # 주황
    "Performer": "#EA4335",         # 빨강
    "License": "#9C27B0",           # 보라
    "Organization": "#607D8B",      # 회색
    "CopyrightCollectiveSociety": "#607D8B",  # 회색
    "RightsHolder": "#795548",      # 갈색
    "Genre": "#00BCD4",             # 청록
    "default": "#9E9E9E"            # 기본 회색
}

# 엣지 색상 정의 (주요 관계)
EDGE_COLORS = {
    "hasComposer": "#FBBC05",
    "hasLyricist": "#FF9800",
    "hasPerformer": "#EA4335",
    "recordingOf": "#4285F4",
    "isCoverOf": "#34A853",
    "hasLicense": "#9C27B0",
    "hasRightsHolder": "#795548",
    "managedBy": "#607D8B",
    "default": "#CCCCCC"
}


def get_node_type(graph: Graph, node: URIRef) -> str:
    """노드의 RDF 타입을 반환합니다."""
    for _, _, obj in graph.triples((node, RDF.type, None)):
        if isinstance(obj, URIRef):
            type_name = str(obj).split("#")[-1].split("/")[-1]
            if type_name in CLASS_COLORS:
                return type_name
    return "default"


def get_node_label(graph: Graph, node) -> str:
    """노드의 표시 레이블을 반환합니다."""
    if isinstance(node, BNode):
        return f"_:{str(node)[:8]}"

    if isinstance(node, Literal):
        return str(node)[:30]

    # URI인 경우
    node_str = str(node)

    # rdfs:label 찾기
    for _, _, label in graph.triples((node, RDFS.label, None)):
        if isinstance(label, Literal):
            return str(label)[:30]

    # music:title 찾기
    for _, _, title in graph.triples((node, MUSIC.title, None)):
        if isinstance(title, Literal):
            return str(title)[:30]

    # music:name 찾기
    for _, _, name in graph.triples((node, MUSIC.name, None)):
        if isinstance(name, Literal):
            return str(name)[:30]

    # music:stageName 찾기
    for _, _, stage_name in graph.triples((node, MUSIC.stageName, None)):
        if isinstance(stage_name, Literal):
            return str(stage_name)[:30]

    # URI의 마지막 부분 사용
    return node_str.split("#")[-1].split("/")[-1][:30]


def get_edge_label(predicate: URIRef) -> str:
    """엣지의 표시 레이블을 반환합니다."""
    pred_str = str(predicate)
    return pred_str.split("#")[-1].split("/")[-1]


def should_include_node(node, graph: Graph) -> bool:
    """시각화에 포함할 노드인지 확인합니다."""
    # Blank 노드 제외 (선택적)
    if isinstance(node, BNode):
        return False

    # Literal 제외 (데이터 값)
    if isinstance(node, Literal):
        return False

    # 온톨로지 스키마 노드 제외 (클래스, 속성 정의)
    node_str = str(node)
    if node_str.startswith("http://www.w3.org"):
        return False
    if node_str.startswith("http://xmlns.com/foaf"):
        return False
    if node_str.startswith("http://purl.org"):
        return False

    # 클래스 정의 제외 (a owl:Class, a owl:DatatypeProperty 등)
    for _, _, obj in graph.triples((node, RDF.type, None)):
        obj_str = str(obj)
        if "owl#" in obj_str or "rdfs#" in obj_str:
            if "Class" in obj_str or "Property" in obj_str:
                return False

    return True


def should_include_edge(subject, predicate, obj, graph: Graph) -> bool:
    """시각화에 포함할 엣지인지 확인합니다."""
    # 타입 정의 엣지는 노드 색상으로 표현하므로 제외
    if predicate == RDF.type:
        return False

    # 스키마 정의 엣지 제외
    pred_str = str(predicate)
    if pred_str.startswith("http://www.w3.org"):
        return False

    # 리터럴 값 연결은 제외
    if isinstance(obj, Literal):
        return False

    # Blank 노드 연결은 제외
    if isinstance(obj, BNode) or isinstance(subject, BNode):
        return False

    return True


def visualize_graph(
    rdf_graph: Graph,
    output_path: Path,
    title: str = "음악저작권 온톨로지 그래프",
    height: str = "800px",
    width: str = "100%",
    show_physics_buttons: bool = True
) -> Path:
    """RDF 그래프를 인터랙티브 HTML로 시각화합니다.

    Args:
        rdf_graph: rdflib Graph 객체
        output_path: 출력 HTML 파일 경로
        title: 그래프 제목
        height: 그래프 높이
        width: 그래프 너비
        show_physics_buttons: 물리 시뮬레이션 버튼 표시 여부

    Returns:
        생성된 HTML 파일 경로
    """
    # PyVis 네트워크 생성
    net = Network(
        height=height,
        width=width,
        bgcolor="#ffffff",
        font_color="#333333",
        directed=True,
        notebook=False,
        cdn_resources="remote"
    )

    # 물리 시뮬레이션 설정
    net.set_options("""
    {
        "nodes": {
            "font": {
                "size": 14,
                "face": "arial"
            },
            "scaling": {
                "min": 10,
                "max": 30
            }
        },
        "edges": {
            "font": {
                "size": 10,
                "align": "middle"
            },
            "arrows": {
                "to": {
                    "enabled": true,
                    "scaleFactor": 0.5
                }
            },
            "smooth": {
                "type": "continuous"
            }
        },
        "physics": {
            "enabled": true,
            "barnesHut": {
                "gravitationalConstant": -8000,
                "centralGravity": 0.3,
                "springLength": 150,
                "springConstant": 0.04,
                "damping": 0.09
            },
            "stabilization": {
                "iterations": 150
            }
        },
        "interaction": {
            "hover": true,
            "tooltipDelay": 200
        }
    }
    """)

    # 노드 수집
    nodes_added = set()
    node_degrees = {}  # 노드별 연결 수

    # 먼저 엣지를 순회하며 노드와 연결 수 수집
    for subj, pred, obj in rdf_graph:
        if not should_include_edge(subj, pred, obj, rdf_graph):
            continue
        if not should_include_node(subj, rdf_graph):
            continue
        if not should_include_node(obj, rdf_graph):
            continue

        subj_str = str(subj)
        obj_str = str(obj)

        node_degrees[subj_str] = node_degrees.get(subj_str, 0) + 1
        node_degrees[obj_str] = node_degrees.get(obj_str, 0) + 1

    # 노드 추가
    for node_str, degree in node_degrees.items():
        if node_str in nodes_added:
            continue

        node = URIRef(node_str)
        node_type = get_node_type(rdf_graph, node)
        node_label = get_node_label(rdf_graph, node)
        node_color = CLASS_COLORS.get(node_type, CLASS_COLORS["default"])

        # 노드 크기: 연결 수에 비례 (최소 15, 최대 40)
        node_size = min(40, max(15, 10 + degree * 3))

        net.add_node(
            node_str,
            label=node_label,
            color=node_color,
            size=node_size,
            title=f"{node_type}\n{node_str}",
            shape="dot"
        )
        nodes_added.add(node_str)

    # 엣지 추가
    edges_added = set()
    for subj, pred, obj in rdf_graph:
        if not should_include_edge(subj, pred, obj, rdf_graph):
            continue

        subj_str = str(subj)
        obj_str = str(obj)

        if subj_str not in nodes_added or obj_str not in nodes_added:
            continue

        edge_key = (subj_str, str(pred), obj_str)
        if edge_key in edges_added:
            continue

        edge_label = get_edge_label(pred)
        edge_color = EDGE_COLORS.get(edge_label, EDGE_COLORS["default"])

        net.add_edge(
            subj_str,
            obj_str,
            label=edge_label,
            color=edge_color,
            title=edge_label
        )
        edges_added.add(edge_key)

    # 출력 디렉토리 생성
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    # HTML 저장
    net.save_graph(str(output_path))

    # 범례 추가를 위해 HTML 수정
    add_legend_to_html(output_path, title)

    print(f"그래프 시각화 완료: {output_path}")
    print(f"  - 노드 수: {len(nodes_added)}")
    print(f"  - 엣지 수: {len(edges_added)}")

    return output_path


def add_legend_to_html(html_path: Path, title: str) -> None:
    """HTML 파일에 범례를 추가합니다."""
    with open(html_path, "r", encoding="utf-8") as f:
        html_content = f.read()

    legend_html = """
    <style>
        .legend-container {
            position: fixed;
            top: 10px;
            left: 10px;
            background: white;
            padding: 15px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            z-index: 1000;
            font-family: Arial, sans-serif;
            font-size: 12px;
            max-width: 200px;
        }
        .legend-title {
            font-weight: bold;
            margin-bottom: 10px;
            font-size: 14px;
            color: #333;
        }
        .legend-item {
            display: flex;
            align-items: center;
            margin: 5px 0;
        }
        .legend-color {
            width: 16px;
            height: 16px;
            border-radius: 50%;
            margin-right: 8px;
        }
        .graph-title {
            position: fixed;
            top: 10px;
            left: 50%;
            transform: translateX(-50%);
            font-family: Arial, sans-serif;
            font-size: 18px;
            font-weight: bold;
            color: #333;
            z-index: 1000;
        }
    </style>
    <div class="graph-title">""" + title + """</div>
    <div class="legend-container">
        <div class="legend-title">클래스 범례</div>
        <div class="legend-item">
            <div class="legend-color" style="background: #4285F4;"></div>
            <span>MusicalWork (저작물)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #34A853;"></div>
            <span>Recording (녹음물)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #FBBC05;"></div>
            <span>Composer (작곡가)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #FF9800;"></div>
            <span>Lyricist (작사가)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #EA4335;"></div>
            <span>Performer (실연자)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #9C27B0;"></div>
            <span>License (라이선스)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #607D8B;"></div>
            <span>Organization (기관)</span>
        </div>
        <div class="legend-item">
            <div class="legend-color" style="background: #795548;"></div>
            <span>RightsHolder (권리자)</span>
        </div>
    </div>
    """

    # body 태그 바로 뒤에 범례 삽입
    html_content = html_content.replace("<body>", "<body>\n" + legend_html)

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html_content)


def run_visualization(
    data_path: Path = None,
    output_path: Path = None
) -> Path:
    """시각화를 실행합니다."""
    if data_path is None:
        data_path = Path(__file__).parent.parent / "data" / "music_copyright_data.ttl"
    if output_path is None:
        output_path = Path(__file__).parent.parent / "output" / "music_copyright_graph.html"

    print(f"데이터 파일: {data_path}")
    print(f"출력 파일: {output_path}")
    print()

    # RDF 그래프 로드
    g = Graph()
    g.parse(data_path, format="turtle")
    print(f"로드된 트리플 수: {len(g)}")

    # 시각화 실행
    return visualize_graph(g, output_path)


if __name__ == "__main__":
    run_visualization()
