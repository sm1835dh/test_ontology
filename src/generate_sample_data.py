"""샘플 데이터 생성 모듈.

음악저작권 온톨로지 샘플 데이터를 생성합니다.
한국 음악 예시 (BTS, 아이유 등)를 기반으로 합니다.
"""

import json
from pathlib import Path
from datetime import date


def generate_sample_data() -> dict:
    """샘플 데이터를 생성합니다."""

    data = {
        "organizations": [
            {
                "id": "komca",
                "name": "한국음악저작권협회",
                "name_en": "Korea Music Copyright Association",
                "type": "CopyrightCollectiveSociety",
                "acronym": "KOMCA"
            },
            {
                "id": "fkmp",
                "name": "한국음악실연자연합회",
                "name_en": "Federation of Korean Music Performers",
                "type": "CopyrightCollectiveSociety",
                "acronym": "FKMP"
            }
        ],

        "creators": [
            # 작곡가들
            {
                "id": "creator_pdogg",
                "name": "강효원",
                "stage_name": "Pdogg",
                "role": "Composer",
                "managed_by": "komca"
            },
            {
                "id": "creator_bang",
                "name": "방시혁",
                "stage_name": "방시혁",
                "role": "Composer",
                "managed_by": "komca"
            },
            {
                "id": "creator_david",
                "name": "David Stewart",
                "stage_name": "David Stewart",
                "role": "Composer",
                "managed_by": None
            },
            {
                "id": "creator_jonghoon",
                "name": "이종훈",
                "stage_name": "이종훈",
                "role": "Composer",
                "managed_by": "komca"
            },
            {
                "id": "creator_jehwi",
                "name": "제휘",
                "stage_name": "제휘",
                "role": "Composer",
                "managed_by": "komca"
            },
            # 작사가들
            {
                "id": "lyricist_jessica",
                "name": "Jessica Agombar",
                "stage_name": "Jessica Agombar",
                "role": "Lyricist",
                "managed_by": None
            },
            {
                "id": "lyricist_bang",
                "name": "방시혁",
                "stage_name": "방시혁",
                "role": "Lyricist",
                "managed_by": "komca"
            },
            {
                "id": "lyricist_iu",
                "name": "이지은",
                "stage_name": "아이유",
                "role": "Lyricist",
                "managed_by": "komca"
            },
            {
                "id": "creator_iu_composer",
                "name": "이지은",
                "stage_name": "아이유",
                "role": "Composer",
                "managed_by": "komca"
            }
        ],

        "performers": [
            {
                "id": "performer_bts",
                "name": "방탄소년단",
                "stage_name": "BTS",
                "members": ["RM", "Jin", "SUGA", "j-hope", "Jimin", "V", "Jung Kook"],
                "managed_by": "fkmp"
            },
            {
                "id": "performer_iu",
                "name": "이지은",
                "stage_name": "아이유",
                "managed_by": "fkmp"
            },
            {
                "id": "performer_bigbang",
                "name": "빅뱅",
                "stage_name": "BIGBANG",
                "managed_by": "fkmp"
            },
            {
                "id": "performer_taeyeon",
                "name": "김태연",
                "stage_name": "태연",
                "managed_by": "fkmp"
            },
            {
                "id": "performer_cover_artist",
                "name": "김커버",
                "stage_name": "커버가수",
                "managed_by": "fkmp"
            }
        ],

        "musical_works": [
            {
                "id": "work_dynamite",
                "title": "Dynamite",
                "title_ko": "다이너마이트",
                "iswc_code": "T-123.456.789-0",
                "created_date": "2020-08-21",
                "composers": ["creator_david"],
                "lyricists": ["lyricist_jessica"],
                "genre": "KPop",
                "rights_holders": [
                    {"id": "rh_dynamite_1", "name": "Big Hit Music", "share": 50.0},
                    {"id": "rh_dynamite_2", "name": "Sony/ATV Music Publishing", "share": 50.0}
                ]
            },
            {
                "id": "work_springday",
                "title": "Spring Day",
                "title_ko": "봄날",
                "iswc_code": "T-234.567.890-1",
                "created_date": "2017-02-13",
                "composers": ["creator_bang", "creator_pdogg"],
                "lyricists": ["lyricist_bang"],
                "genre": "Ballad",
                "rights_holders": [
                    {"id": "rh_springday_1", "name": "Big Hit Music", "share": 100.0}
                ]
            },
            {
                "id": "work_lilac",
                "title": "LILAC",
                "title_ko": "라일락",
                "iswc_code": "T-345.678.901-2",
                "created_date": "2021-03-25",
                "composers": ["creator_iu_composer", "creator_jonghoon"],
                "lyricists": ["lyricist_iu"],
                "genre": "KPop",
                "rights_holders": [
                    {"id": "rh_lilac_1", "name": "EDAM Entertainment", "share": 100.0}
                ]
            },
            {
                "id": "work_celebrity",
                "title": "Celebrity",
                "title_ko": "셀러브리티",
                "iswc_code": "T-456.789.012-3",
                "created_date": "2021-01-27",
                "composers": ["creator_iu_composer", "creator_jonghoon"],
                "lyricists": ["lyricist_iu"],
                "genre": "KPop",
                "rights_holders": [
                    {"id": "rh_celebrity_1", "name": "EDAM Entertainment", "share": 100.0}
                ]
            },
            {
                "id": "work_nightletter",
                "title": "Through the Night",
                "title_ko": "밤편지",
                "iswc_code": "T-567.890.123-4",
                "created_date": "2017-03-24",
                "composers": ["creator_jehwi", "creator_iu_composer"],
                "lyricists": ["lyricist_iu"],
                "genre": "Ballad",
                "rights_holders": [
                    {"id": "rh_nightletter_1", "name": "EDAM Entertainment", "share": 100.0}
                ]
            }
        ],

        "recordings": [
            {
                "id": "rec_dynamite_original",
                "title": "Dynamite",
                "isrc_code": "KRA492000001",
                "release_date": "2020-08-21",
                "duration": "PT3M19S",
                "musical_work": "work_dynamite",
                "performers": ["performer_bts"],
                "is_cover_of": None
            },
            {
                "id": "rec_springday_original",
                "title": "봄날 (Spring Day)",
                "isrc_code": "KRA491700001",
                "release_date": "2017-02-13",
                "duration": "PT4M34S",
                "musical_work": "work_springday",
                "performers": ["performer_bts"],
                "is_cover_of": None
            },
            {
                "id": "rec_lilac_original",
                "title": "라일락 (LILAC)",
                "isrc_code": "KRA492100001",
                "release_date": "2021-03-25",
                "duration": "PT3M34S",
                "musical_work": "work_lilac",
                "performers": ["performer_iu"],
                "is_cover_of": None
            },
            {
                "id": "rec_celebrity_original",
                "title": "Celebrity",
                "isrc_code": "KRA492100002",
                "release_date": "2021-01-27",
                "duration": "PT3M14S",
                "musical_work": "work_celebrity",
                "performers": ["performer_iu"],
                "is_cover_of": None
            },
            {
                "id": "rec_nightletter_original",
                "title": "밤편지 (Through the Night)",
                "isrc_code": "KRA491700002",
                "release_date": "2017-03-24",
                "duration": "PT4M25S",
                "musical_work": "work_nightletter",
                "performers": ["performer_iu"],
                "is_cover_of": None
            },
            # 커버 버전
            {
                "id": "rec_springday_cover",
                "title": "봄날 (Cover)",
                "isrc_code": "KRA492300001",
                "release_date": "2023-02-13",
                "duration": "PT4M40S",
                "musical_work": "work_springday",
                "performers": ["performer_taeyeon"],
                "is_cover_of": "rec_springday_original"
            },
            {
                "id": "rec_nightletter_cover",
                "title": "밤편지 (Cover)",
                "isrc_code": "KRA492300002",
                "release_date": "2023-03-24",
                "duration": "PT4M30S",
                "musical_work": "work_nightletter",
                "performers": ["performer_cover_artist"],
                "is_cover_of": "rec_nightletter_original"
            }
        ],

        "licenses": [
            {
                "id": "license_streaming",
                "type": "streaming",
                "name": "디지털 스트리밍 라이선스",
                "valid_from": "2024-01-01",
                "valid_until": "2024-12-31",
                "royalty_rate": 0.065,
                "licensed_to": "Spotify Korea",
                "works": ["work_dynamite", "work_springday", "work_lilac", "work_celebrity", "work_nightletter"]
            },
            {
                "id": "license_broadcast",
                "type": "broadcast",
                "name": "방송 사용 라이선스",
                "valid_from": "2024-01-01",
                "valid_until": "2024-06-30",
                "royalty_rate": 0.03,
                "licensed_to": "KBS",
                "works": ["work_springday", "work_nightletter"]
            },
            {
                "id": "license_sync",
                "type": "sync",
                "name": "영상 동기화 라이선스",
                "valid_from": "2024-03-01",
                "valid_until": "2025-02-28",
                "royalty_rate": 0.10,
                "licensed_to": "Samsung Electronics",
                "works": ["work_dynamite"]
            }
        ]
    }

    return data


def save_sample_data(output_path: Path = None) -> Path:
    """샘플 데이터를 JSON 파일로 저장합니다."""
    if output_path is None:
        output_path = Path(__file__).parent.parent / "data" / "sample_data.json"

    output_path.parent.mkdir(parents=True, exist_ok=True)

    data = generate_sample_data()

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"샘플 데이터가 {output_path}에 저장되었습니다.")
    print(f"  - 기관: {len(data['organizations'])}개")
    print(f"  - 저작자: {len(data['creators'])}개")
    print(f"  - 실연자: {len(data['performers'])}개")
    print(f"  - 음악 저작물: {len(data['musical_works'])}개")
    print(f"  - 녹음물: {len(data['recordings'])}개")
    print(f"  - 라이선스: {len(data['licenses'])}개")

    return output_path


if __name__ == "__main__":
    save_sample_data()
