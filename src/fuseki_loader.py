"""Fuseki 로더 모듈.

RDF 데이터를 Apache Jena Fuseki 서버에 업로드합니다.
"""

import requests
from pathlib import Path
from typing import Optional
import time


class FusekiLoader:
    """Apache Jena Fuseki 서버와 상호작용하는 클래스."""

    def __init__(
        self,
        host: str = "localhost",
        port: int = 3030,
        dataset: str = "music-copyright",
        admin_user: str = "admin",
        admin_password: str = "admin123"
    ):
        """FusekiLoader 초기화.

        Args:
            host: Fuseki 서버 호스트
            port: Fuseki 서버 포트
            dataset: 데이터셋 이름
            admin_user: 관리자 사용자명
            admin_password: 관리자 비밀번호
        """
        self.base_url = f"http://{host}:{port}"
        self.dataset = dataset
        self.data_url = f"{self.base_url}/{dataset}/data"
        self.query_url = f"{self.base_url}/{dataset}/query"
        self.update_url = f"{self.base_url}/{dataset}/update"
        self.admin_auth = (admin_user, admin_password)

    def is_server_running(self) -> bool:
        """Fuseki 서버가 실행 중인지 확인합니다."""
        try:
            response = requests.get(f"{self.base_url}/$/ping", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def wait_for_server(self, timeout: int = 60, interval: int = 2) -> bool:
        """서버가 준비될 때까지 대기합니다."""
        print(f"Fuseki 서버 연결 대기 중... ({self.base_url})")
        elapsed = 0
        while elapsed < timeout:
            if self.is_server_running():
                print("Fuseki 서버 연결 성공!")
                return True
            time.sleep(interval)
            elapsed += interval
            print(f"  대기 중... ({elapsed}초)")
        print(f"Fuseki 서버 연결 실패 (타임아웃: {timeout}초)")
        return False

    def dataset_exists(self) -> bool:
        """데이터셋이 존재하는지 확인합니다."""
        try:
            response = requests.get(
                f"{self.base_url}/$/datasets/{self.dataset}",
                auth=self.admin_auth,
                timeout=5
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def create_dataset(self) -> bool:
        """데이터셋을 생성합니다."""
        try:
            response = requests.post(
                f"{self.base_url}/$/datasets",
                data={
                    "dbName": self.dataset,
                    "dbType": "mem"  # 메모리 기반 (영구 저장은 "tdb2" 사용)
                },
                auth=self.admin_auth,
                timeout=10
            )
            if response.status_code == 200:
                print(f"데이터셋 '{self.dataset}' 생성 완료")
                return True
            else:
                print(f"데이터셋 생성 실패: {response.status_code} - {response.text}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"데이터셋 생성 중 오류: {e}")
            return False

    def clear_dataset(self) -> bool:
        """데이터셋의 모든 데이터를 삭제합니다."""
        try:
            response = requests.post(
                self.update_url,
                data={"update": "CLEAR ALL"},
                auth=self.admin_auth,
                timeout=30
            )
            if response.status_code == 200:
                print(f"데이터셋 '{self.dataset}' 초기화 완료")
                return True
            else:
                print(f"데이터셋 초기화 실패: {response.status_code}")
                return False
        except requests.exceptions.RequestException as e:
            print(f"데이터셋 초기화 중 오류: {e}")
            return False

    def upload_file(
        self,
        file_path: Path,
        graph_uri: Optional[str] = None,
        clear_first: bool = False
    ) -> bool:
        """RDF 파일을 Fuseki에 업로드합니다.

        Args:
            file_path: 업로드할 RDF 파일 경로
            graph_uri: 명명된 그래프 URI (None이면 기본 그래프)
            clear_first: 업로드 전 데이터셋 초기화 여부

        Returns:
            성공 여부
        """
        if clear_first:
            self.clear_dataset()

        # 파일 확장자에 따른 Content-Type 결정
        content_types = {
            ".ttl": "text/turtle",
            ".rdf": "application/rdf+xml",
            ".nt": "application/n-triples",
            ".jsonld": "application/ld+json",
            ".n3": "text/n3"
        }

        suffix = file_path.suffix.lower()
        content_type = content_types.get(suffix, "text/turtle")

        try:
            with open(file_path, "rb") as f:
                data = f.read()

            url = self.data_url
            if graph_uri:
                url = f"{url}?graph={graph_uri}"

            response = requests.post(
                url,
                data=data,
                headers={"Content-Type": content_type},
                auth=self.admin_auth,
                timeout=60
            )

            if response.status_code in (200, 201, 204):
                print(f"파일 업로드 성공: {file_path}")
                return True
            else:
                print(f"파일 업로드 실패: {response.status_code} - {response.text}")
                return False

        except FileNotFoundError:
            print(f"파일을 찾을 수 없습니다: {file_path}")
            return False
        except requests.exceptions.RequestException as e:
            print(f"업로드 중 오류: {e}")
            return False

    def get_triple_count(self) -> int:
        """데이터셋의 트리플 수를 반환합니다."""
        query = "SELECT (COUNT(*) as ?count) WHERE { ?s ?p ?o }"
        try:
            response = requests.get(
                self.query_url,
                params={"query": query},
                headers={"Accept": "application/sparql-results+json"},
                timeout=30
            )
            if response.status_code == 200:
                result = response.json()
                count = int(result["results"]["bindings"][0]["count"]["value"])
                return count
        except Exception:
            pass
        return -1

    def execute_query(self, query: str) -> dict:
        """SPARQL SELECT 쿼리를 실행합니다."""
        try:
            response = requests.get(
                self.query_url,
                params={"query": query},
                headers={"Accept": "application/sparql-results+json"},
                timeout=60
            )
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"Query failed: {response.status_code}"}
        except requests.exceptions.RequestException as e:
            return {"error": str(e)}


def load_data_to_fuseki(
    data_path: Path = None,
    host: str = "localhost",
    port: int = 3030,
    dataset: str = "music-copyright",
    wait_for_server: bool = True
) -> bool:
    """RDF 데이터를 Fuseki 서버에 로드합니다."""
    if data_path is None:
        data_path = Path(__file__).parent.parent / "data" / "music_copyright_data.ttl"

    loader = FusekiLoader(host=host, port=port, dataset=dataset)

    # 서버 연결 확인
    if wait_for_server:
        if not loader.wait_for_server():
            return False
    elif not loader.is_server_running():
        print("Fuseki 서버가 실행되고 있지 않습니다.")
        print("다음 명령으로 Fuseki를 실행해주세요:")
        print("  docker-compose up fuseki")
        return False

    # 데이터셋 확인/생성
    if not loader.dataset_exists():
        print(f"데이터셋 '{dataset}'이 존재하지 않습니다. 생성합니다.")
        if not loader.create_dataset():
            return False

    # 데이터 업로드
    if not loader.upload_file(data_path, clear_first=True):
        return False

    # 결과 확인
    count = loader.get_triple_count()
    print(f"업로드된 트리플 수: {count}")

    return True


if __name__ == "__main__":
    load_data_to_fuseki()
