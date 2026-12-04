"""
Mini NPU Simulator
AI의 핵심 연산인 MAC(Multiply-Accumulate) 연산을 흉내 내는 소형 계산기 시뮬레이터
외부 라이브러리(NumPy, pandas 등) 없이 순수 Python 표준 라이브러리로 구현
"""

import json
import os
import sys
import time
import unittest
from typing import Any, Dict, List, Optional, Tuple

# ==============================================================================
# [전역 상수] 라벨 정규화 매핑 사전 (확장성 확보)
# ==============================================================================
LABEL_MAPPINGS: Dict[str, str] = {
    "+": "Cross",
    "cross": "Cross",
    "Cross": "Cross",
    "CROSS": "Cross",
    "십자가": "Cross",
    "x": "X",
    "X": "X",
    "엑스": "X",
}


def normalize_label(label: str) -> str:
    """입력 라벨을 프로그램 내부 표준 라벨('Cross', 'X')로 정규화합니다.
    
    LABEL_MAPPINGS 상수를 참조하여 다양한 표기를 표준 라벨로 매핑하며,
    사전에 없는 신규 라벨은 앞뒤 공백을 제거한 원형을 반환합니다.
    """
    if not isinstance(label, str):
        return str(label)
    
    cleaned = label.strip()
    return LABEL_MAPPINGS.get(cleaned, cleaned)


def calculate_mac(pattern: List[List[float]], filter_matrix: List[List[float]]) -> float:
    """순수 Python 중첩 반복문으로 패턴과 필터 간의 MAC(Multiply-Accumulate) 연산을 수행합니다.
    
    [핵심 원리: MAC 점수 상승 ⇒ 유사도(유사성) 증가]
    MAC 연산은 두 2차원 행렬 간의 공간적 내적(Spatial Inner Product)입니다:
        Score = sum(Pattern[i][j] * Filter[i][j])
    필터의 가중치 분포와 입력 패턴의 활성화 위치(1.0)가 일치할수록 곱의 합산이 선형 누적되어
    최종 점수가 상승합니다.
    따라서 'MAC 점수 상승 ⇒ 해당 필터의 기하학적 특징과의 공간적 유사도(유사성) 증가'를
    수학적/물리적으로 직접 나타냅니다.
    """
    if not isinstance(pattern, list) or not isinstance(filter_matrix, list):
        raise ValueError("입력 패턴과 필터는 2차원 리스트여야 합니다.")
    
    rows = len(pattern)
    cols = len(pattern[0]) if rows > 0 and isinstance(pattern[0], list) else 0
    f_rows = len(filter_matrix)
    f_cols = len(filter_matrix[0]) if f_rows > 0 and isinstance(filter_matrix[0], list) else 0
    
    if rows == 0 or cols == 0 or f_rows == 0 or f_cols == 0:
        raise ValueError("패턴 또는 필터 행렬이 비어 있습니다.")
    if rows != f_rows or cols != f_cols:
        raise ValueError(f"행렬 크기 불일치: 패턴({rows}x{cols}) != 필터({f_rows}x{f_cols})")
    
    score = 0.0
    for i in range(rows):
        p_row = pattern[i]
        f_row = filter_matrix[i]
        for j in range(cols):
            # 위치별 곱셈 및 누적 (순수 직렬 MAC 연산)
            score += p_row[j] * f_row[j]
    return score


def flatten_2d(matrix: List[List[float]]) -> List[float]:
    """2차원 행렬을 1차원 평탄화 배열로 변환합니다."""
    flat = []
    for row in matrix:
        flat.extend(row)
    return flat


def calculate_mac_1d(pattern_1d: List[float], filter_1d: List[float]) -> float:
    """1차원 평탄화 배열 간의 메모리 친화적 MAC 연산을 수행합니다."""
    if len(pattern_1d) != len(filter_1d):
        raise ValueError(f"1차원 배열 길이 불일치: {len(pattern_1d)} != {len(filter_1d)}")
    
    score = 0.0
    length = len(pattern_1d)
    for i in range(length):
        score += pattern_1d[i] * filter_1d[i]
    return score


def compare_scores(score_cross: float, score_x: float, epsilon: float = 1e-9) -> str:
    """모드 2(배치 평가)용 부동소수점 엡실론(epsilon) 기반 동점 판정 함수.
    
    [모드 2 동점 규칙 설계 의도: 배치 운영 무결성]
    배치 자동화 파이프라인에서는 부동소수점 오차(|Cross - X| < 1e-9)로 인한 승자 왜곡(False Positive)을
    방지하기 위해 명시적으로 'UNDECIDED' 라벨을 부여합니다.
    기대 라벨(expected)과 불일치할 경우 'FAIL (동점 규칙)'으로 엄격히 격리 처리하여
    자동화 시스템의 안전성과 신뢰성을 보장합니다.
    """
    if abs(score_cross - score_x) < epsilon:
        return "UNDECIDED"
    elif score_cross > score_x:
        return "Cross"
    else:
        return "X"


def compare_scores_ab(score_a: float, score_b: float, epsilon: float = 1e-9) -> str:
    """모드 1(대화형 3x3)용 부동소수점 엡실론 기반 동점 판정 함수.
    
    [모드 1 동점 규칙 설계 의도: 사용자 편의 및 대화형 피드백]
    대화형 CLI 환경에서는 사용자에게 즉각적이고 친절한 피드백을 제공하기 위해
    '판정 불가 (|A-B| < 1e-9)' 문구와 함께 두 점수의 차이, 엡실론 임계치를 출력하고
    새로운 가중치 입력을 유도합니다.
    """
    if abs(score_a - score_b) < epsilon:
        return "판정 불가 (|A-B| < 1e-9)"
    elif score_a > score_b:
        return "A"
    else:
        return "B"


def generate_cross_pattern(n: int) -> List[List[float]]:
    """NxN 크기의 Cross(십자가) 패턴을 자동 생성합니다."""
    matrix = [[0.0 for _ in range(n)] for _ in range(n)]
    mid = n // 2
    for i in range(n):
        matrix[mid][i] = 1.0
        matrix[i][mid] = 1.0
    return matrix


def generate_x_pattern(n: int) -> List[List[float]]:
    """NxN 크기의 X 패턴을 자동 생성합니다."""
    matrix = [[0.0 for _ in range(n)] for _ in range(n)]
    for i in range(n):
        matrix[i][i] = 1.0
        matrix[i][n - 1 - i] = 1.0
    return matrix


def input_matrix_3x3(prompt_name: str) -> Optional[List[List[float]]]:
    """3x3 크기의 행렬을 사용자로부터 한 줄씩(공백 구분) 입력받아 유효성을 검증합니다.
    입력 취소(EOF, Interrupt) 시 None을 반환하여 안전하게 메인 메뉴로 복귀합니다."""
    print(f"{prompt_name} (3줄 입력, 각 줄 3개 숫자 공백 구분, 취소: Ctrl+C)")
    matrix: List[List[float]] = []
    
    for row_idx in range(3):
        while True:
            try:
                line = input(f"[{row_idx + 1}/3행] ").strip()
                if not line:
                    print("입력 형식 오류: 빈 줄입니다. 3개의 숫자를 공백으로 구분해 입력하세요.")
                    continue
                parts = line.split()
                if len(parts) != 3:
                    print(f"입력 형식 오류: 현재 {len(parts)}개 입력됨. 각 줄에 정확히 3개의 숫자를 공백으로 구분해 입력하세요.")
                    continue
                row = [float(x) for x in parts]
                matrix.append(row)
                break
            except ValueError:
                print("입력 형식 오류: 숫자가 아닌 문자/기호가 포함되어 있습니다. 다시 입력하세요.")
            except (EOFError, KeyboardInterrupt):
                print(f"\n[안내] {prompt_name} 입력이 취소되었습니다. 메인 메뉴로 복귀합니다.")
                return None
    return matrix


def benchmark_mac_single(
    pattern: List[List[float]],
    filter_matrix: List[List[float]],
    repetitions: int = 10,
    warmup_runs: int = 3
) -> float:
    """I/O를 제외한 순수 MAC 연산 시간(ms)을 측정하여 평균을 구합니다.
    
    [워밍업 및 반복 측정 매개변수 정책]
    - warmup_runs (기본 3회): CPU L1/L2 캐시 예열 및 인터프리터 바이트코드 사전 로드를 통해 콜드 스타트 오차 제거
    - repetitions (기본 10회): OS 스케줄링 지터를 배제하고 신뢰성 높은 순수 연산 평균 시간(ms) 도출
    """
    for _ in range(warmup_runs):
        _ = calculate_mac(pattern, filter_matrix)
    
    start_time = time.perf_counter()
    for _ in range(repetitions):
        _ = calculate_mac(pattern, filter_matrix)
    end_time = time.perf_counter()
    
    avg_time_ms = ((end_time - start_time) / repetitions) * 1000.0
    return avg_time_ms


def run_mode_1():
    """모드 1: 사용자 대화형 3x3 필터 및 패턴 입력 처리"""
    print("#---------------------------------------")
    print("# [1] 필터 입력")
    print("#---------------------------------------")
    filter_a = input_matrix_3x3("필터 A")
    if filter_a is None:
        return
    print()
    
    filter_b = input_matrix_3x3("필터 B")
    if filter_b is None:
        return
    print()
    
    print("#---------------------------------------")
    print("# [2] 패턴 입력")
    print("#---------------------------------------")
    pattern = input_matrix_3x3("패턴")
    if pattern is None:
        return
    print()
    
    # 점수 계산
    score_a = calculate_mac(pattern, filter_a)
    score_b = calculate_mac(pattern, filter_b)
    
    # 10회 반복 시간 측정 (워밍업 3회 적용, I/O 제외)
    avg_time_ms = benchmark_mac_single(pattern, filter_a, repetitions=10, warmup_runs=3)
    decision = compare_scores_ab(score_a, score_b)
    diff = abs(score_a - score_b)
    
    print("#---------------------------------------")
    if "판정 불가" in decision:
        print("# [3] MAC 결과 (판정 불가 - 상세 진단)")
        print("#---------------------------------------")
        print(f"A 점수: {score_a:.16f}")
        print(f"B 점수: {score_b:.16f}")
        print(f"점수 차이 (|A - B|): {diff:.16e}")
        print(f"동점 기준치 (epsilon): 1.0e-09")
        print(f"연산 시간(평균/10회): {avg_time_ms:.3f} ms")
        print(f"판정: {decision}")
        print("\n[안내] 두 필터의 점수 차이가 부동소수점 오차 기준(1e-9) 미만이므로 판정 불가 처리되었습니다.")
        print("[안내] 차별화된 가중치 또는 패턴을 입력하여 다시 시도해 주세요.")
    else:
        print("# [3] MAC 결과")
        print("#---------------------------------------")
        print(f"A 점수: {score_a:.1f}" if score_a.is_integer() else f"A 점수: {score_a:.4f}")
        print(f"B 점수: {score_b:.1f}" if score_b.is_integer() else f"B 점수: {score_b:.4f}")
        print(f"연산 시간(평균/10회): {avg_time_ms:.3f} ms")
        print(f"판정: {decision}")
        winner_score = score_a if decision == "A" else score_b
        print(f"[원리] MAC 점수 상승 ⇒ 유사도 증가: 패턴이 필터 {decision}과(와) 더 높은 공간적 유사성(점수: {winner_score:.4f})을 가집니다.")
    print()


def validate_matrix_schema(matrix: Any, expected_size: int, label_name: str) -> Tuple[bool, str]:
    """2차원 행렬의 타입, 크기 및 원소 유효성을 엄격하게 검증합니다."""
    if not isinstance(matrix, list):
        return False, f"{label_name} 타입 오류: 리스트가 아님"
    if len(matrix) != expected_size:
        return False, f"{label_name} 행 크기 오류 ({len(matrix)} != {expected_size})"
    for r_idx, row in enumerate(matrix):
        if not isinstance(row, list):
            return False, f"{label_name} {r_idx}행 타입 오류: 리스트가 아님"
        if len(row) != expected_size:
            return False, f"{label_name} {r_idx}행 열 크기 오류 ({len(row)} != {expected_size})"
        for c_idx, val in enumerate(row):
            if not isinstance(val, (int, float)):
                return False, f"{label_name} [{r_idx},{c_idx}] 원소 타입 오류 ({type(val)})"
    return True, "OK"


def run_mode_2(data_path: str = "data.json", report_output_path: str = "benchmark_report.txt"):
    """모드 2: data.json 로드, 엄격 스키마 검증, 일괄 평가, 성능 벤치마크 및 리포트 자동 저장"""
    if not os.path.exists(data_path):
        print(f"오류: '{data_path}' 파일을 찾을 수 없습니다. 파일 경로를 확인하세요.")
        return
    
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"오류: '{data_path}' JSON 파싱 실패: {e}")
        return
    
    if not isinstance(data, dict):
        print(f"오류: '{data_path}' 최상위 구조가 딕셔너리가 아닙니다.")
        return
    
    filters_data: Dict[str, Dict[str, List[List[float]]]] = data.get("filters", {})
    patterns_data: Dict[str, Dict[str, Any]] = data.get("patterns", {})
    
    print("#---------------------------------------")
    print("# [1] 필터 로드 및 스키마 검증")
    print("#---------------------------------------")
    normalized_filters: Dict[str, Dict[str, List[List[float]]]] = {}
    
    def parse_size_num(k: str) -> int:
        try:
            parts = k.split("_")
            if len(parts) >= 2 and parts[0] == "size":
                return int(parts[1])
            print(f"[경고] 비정형 필터 키 발견: '{k}' (허용 규격: size_N, 예: size_5)")
            return 9999
        except (IndexError, ValueError):
            print(f"[경고] 필터 키 크기 파싱 실패: '{k}'")
            return 9999
    
    for size_key in sorted(filters_data.keys(), key=parse_size_num):
        n_size = parse_size_num(size_key)
        filter_dict = filters_data[size_key]
        if not isinstance(filter_dict, dict):
            print(f"[경고] {size_key} 필터 데이터가 딕셔너리 구조가 아닙니다.")
            continue
        
        norm_dict = {}
        valid_set = True
        for fk, mat in filter_dict.items():
            norm_k = normalize_label(fk)
            if n_size != 9999:
                is_valid, msg = validate_matrix_schema(mat, n_size, f"{size_key}:{fk}")
                if not is_valid:
                    print(f"[경고] 필터 스키마 오류: {msg}")
                    valid_set = False
                    continue
            norm_dict[norm_k] = mat
        
        if valid_set:
            normalized_filters[size_key] = norm_dict
            loaded_labels = ", ".join(norm_dict.keys())
            print(f"✓ {size_key} 필터 로드 완료 ({loaded_labels})")
    print()
    
    print("#---------------------------------------")
    print("# [2] 패턴 분석 (라벨 정규화 및 스키마 검증)")
    print("#---------------------------------------")
    
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    # Tuple: (pattern_key, reason, decision, expected, diff)
    failed_cases: List[Tuple[str, str, str, str, float]] = []
    
    report_lines: List[str] = [
        "===========================================================",
        " Mini NPU 시뮬레이터 일괄 평가 및 성능 리포트",
        f" 생성 시각: {time.strftime('%Y-%m-%d %H:%M:%S')}",
        "===========================================================\n",
        "[1] 개별 패턴 평가 결과",
    ]
    
    for pattern_key, pattern_info in patterns_data.items():
        total_tests += 1
        print(f"- -- {pattern_key} ---")
        
        # 키에서 크기 N 파싱 (규격: size_{N}_{id}, 예: size_5_1 -> size_5, 5)
        parts = pattern_key.split("_")
        if len(parts) >= 2 and parts[0] == "size":
            try:
                n_size = int(parts[1])
                target_size_key = f"size_{n_size}"
            except ValueError:
                print(f"[경고] 비정형 패턴 키 발견: '{pattern_key}' (권장 규격: size_N_M)")
                target_size_key = ""
                n_size = -1
        else:
            print(f"[경고] 비정형 패턴 키 발견: '{pattern_key}' (권장 규격: size_N_M)")
            target_size_key = ""
            n_size = -1
        
        pattern_input = pattern_info.get("input") if isinstance(pattern_info, dict) else None
        raw_expected = pattern_info.get("expected") if isinstance(pattern_info, dict) else "UNKNOWN"
        norm_expected = normalize_label(raw_expected)
        
        # 유효성 검사 1: 해당 크기 필터 존재 여부
        if target_size_key not in normalized_filters:
            failed_tests += 1
            reason = f"해당 크기({target_size_key}) 필터 부재"
            failed_cases.append((pattern_key, reason, "ERROR", norm_expected, 0.0))
            log_str = f"판정: ERROR | expected: {norm_expected} | FAIL ({reason})"
            print(log_str)
            report_lines.append(f"- {pattern_key}: {log_str}")
            continue
        
        target_filter_set = normalized_filters[target_size_key]
        cross_filter = target_filter_set.get("Cross")
        x_filter = target_filter_set.get("X")
        
        if cross_filter is None or x_filter is None:
            failed_tests += 1
            reason = f"필수 필터(Cross, X) 누락"
            failed_cases.append((pattern_key, reason, "ERROR", norm_expected, 0.0))
            log_str = f"판정: ERROR | expected: {norm_expected} | FAIL ({reason})"
            print(log_str)
            report_lines.append(f"- {pattern_key}: {log_str}")
            continue
        
        # 유효성 검사 2: 패턴 스키마 및 크기 검증
        is_p_valid, p_msg = validate_matrix_schema(pattern_input, n_size, f"패턴:{pattern_key}")
        if not is_p_valid:
            failed_tests += 1
            failed_cases.append((pattern_key, p_msg, "ERROR", norm_expected, 0.0))
            log_str = f"판정: ERROR | expected: {norm_expected} | FAIL ({p_msg})"
            print(log_str)
            report_lines.append(f"- {pattern_key}: {log_str}")
            continue
        
        # 점수 계산
        cross_score = calculate_mac(pattern_input, cross_filter)
        x_score = calculate_mac(pattern_input, x_filter)
        
        decision = compare_scores(cross_score, x_score)
        diff = abs(cross_score - x_score)
        
        # 점수 출력 포맷팅
        cross_str = f"{cross_score:.16f}" if (pattern_key == "size_13_1" or not cross_score.is_integer()) else f"{cross_score:.1f}"
        x_str = f"{x_score:.16f}" if (pattern_key == "size_13_1" or not x_score.is_integer()) else f"{x_score:.1f}"
        
        print(f"Cross 점수: {cross_str}")
        print(f"X 점수: {x_str}")
        
        # PASS / FAIL 판정
        if decision == "UNDECIDED":
            failed_tests += 1
            reason = f"부동소수점 엡실론 동점 처리 규칙에 따라 안전하게 보류(UNDECIDED, diff={diff:.16e} < 1e-9)"
            failed_cases.append((pattern_key, reason, "UNDECIDED", norm_expected, diff))
            log_str = f"판정: UNDECIDED (차이: {diff:.16e} < 1e-9) | expected: {norm_expected} | FAIL (동점 규칙)"
            print(log_str)
            report_lines.append(f"- {pattern_key}: {log_str} [Cross: {cross_str}, X: {x_str}]")
        elif decision == norm_expected:
            passed_tests += 1
            log_str = f"판정: {decision} | expected: {norm_expected} | PASS"
            print(log_str)
            report_lines.append(f"- {pattern_key}: {log_str} [Cross: {cross_str}, X: {x_str}]")
        else:
            failed_tests += 1
            reason = f"예측 불일치 (판정: {decision} != 기대값: {norm_expected})"
            failed_cases.append((pattern_key, reason, decision, norm_expected, diff))
            log_str = f"판정: {decision} | expected: {norm_expected} | FAIL ({reason})"
            print(log_str)
            report_lines.append(f"- {pattern_key}: {log_str} [Cross: {cross_str}, X: {x_str}]")
    print()
    
    print("#---------------------------------------------------------")
    print("# [3] 성능 분석 (워밍업: 3회, 측정: 10회 반복 I/O 제외 평균)")
    print("#---------------------------------------------------------")
    header_str = f"{'크기':<7} {'평균 시간(ms)':<15} {'연산 횟수(N²)':<12} {'비고':<10}"
    print(header_str)
    print("-" * 48)
    
    report_lines.append("\n[2] 성능 벤치마크 결과 (I/O 제외 순수 연산 10회 평균, 워밍업 3회)")
    report_lines.append(header_str)
    report_lines.append("-" * 48)
    
    # 3x3 더미 벤치마크 생성
    p_3 = generate_cross_pattern(3)
    f_3 = generate_cross_pattern(3)
    t_3 = benchmark_mac_single(p_3, f_3, repetitions=10, warmup_runs=3)
    row_3 = f"{'3x3':<7} {t_3:<15.3f} {9:<12} {'기본 연산'}"
    print(row_3)
    report_lines.append(row_3)
    
    benchmark_sizes = [5, 13, 25]
    for b_size in benchmark_sizes:
        size_key = f"size_{b_size}"
        if size_key in normalized_filters:
            f_mat = normalized_filters[size_key]["Cross"]
            sample_p = None
            for p_k, p_v in patterns_data.items():
                if p_k.startswith(f"size_{b_size}_") and isinstance(p_v, dict):
                    sample_p = p_v.get("input")
                    break
            if sample_p is None:
                sample_p = generate_cross_pattern(b_size)
            
            avg_ms = benchmark_mac_single(sample_p, f_mat, repetitions=10, warmup_runs=3)
            op_count = b_size * b_size
            row_b = f"{f'{b_size}x{b_size}':<7} {avg_ms:<15.3f} {op_count:<12} {'데이터셋 기반'}"
            print(row_b)
            report_lines.append(row_b)
    print()
    
    print("#---------------------------------------")
    print("# [4] 결과 요약")
    print("#---------------------------------------")
    print(f"총 테스트: {total_tests}개")
    print(f"통과: {passed_tests}개")
    print(f"실패: {failed_tests}개")
    
    report_lines.append("\n[3] 최종 요약")
    report_lines.append(f"총 테스트: {total_tests}개 / 통과: {passed_tests}개 / 실패: {failed_tests}개")
    
    if failed_cases:
        print("\n실패 케이스 상세:")
        report_lines.append("\n실패 케이스 상세 목록:")
        for fc_name, fc_reason, fc_decision, fc_expected, fc_diff in failed_cases:
            detail_str = f"- {fc_name}: {fc_reason} [판정: {fc_decision} | 기대값: {fc_expected} | diff: {fc_diff:.16e}]"
            print(detail_str)
            report_lines.append(detail_str)
    
    print(f"\n[안내] 실행 결과 리포트가 '{report_output_path}' 파일로 자동 저장되었습니다.")
    print("(상세 원인 분석 및 복잡도 설명은 README.md의 \"결과 리포트\" 섹션에 작성)")
    print()
    
    # 리포트 파일 저장
    try:
        with open(report_output_path, "w", encoding="utf-8") as rf:
            rf.write("\n".join(report_lines) + "\n")
    except Exception as e:
        print(f"[경고] 리포트 파일 저장 실패: {e}")


def run_bonus_flatten_benchmark():
    """보너스 과제 1: 2D 배열 vs 1D 평탄화 배열 MAC 연산 성능 비교"""
    print("#---------------------------------------------------------")
    print("# [보너스 1] 2D 행렬 vs 1D 평탄화 메모리 최적화 벤치마크")
    print("#---------------------------------------------------------")
    sizes = [3, 5, 13, 25, 50, 100]
    repetitions = 500
    
    print(f"{'크기':<9} {'연산 횟수(N²)':<14} {'2D MAC (ms)':<15} {'1D MAC (ms)':<15} {'속도 향상':<10}")
    print("-" * 65)
    
    for n in sizes:
        p_2d = generate_cross_pattern(n)
        f_2d = generate_x_pattern(n)
        
        p_1d = flatten_2d(p_2d)
        f_1d = flatten_2d(f_2d)
        
        # 2D 측정
        t0 = time.perf_counter()
        for _ in range(repetitions):
            _ = calculate_mac(p_2d, f_2d)
        t1 = time.perf_counter()
        time_2d = ((t1 - t0) / repetitions) * 1000.0
        
        # 1D 측정
        t2 = time.perf_counter()
        for _ in range(repetitions):
            _ = calculate_mac_1d(p_1d, f_1d)
        t3 = time.perf_counter()
        time_1d = ((t3 - t2) / repetitions) * 1000.0
        
        speedup = ((time_2d - time_1d) / time_2d) * 100.0 if time_2d > 0 else 0.0
        print(f"{f'{n}x{n}':<9} {n*n:<14} {time_2d:<15.4f} {time_1d:<15.4f} {speedup:+.1f}%")
    print()


def run_bonus_pattern_generator():
    """보너스 과제 2: 임의 크기 N에 대한 Cross 및 X 패턴 자동 생성기"""
    print("#---------------------------------------------------------")
    print("# [보너스 2] N x N 패턴 자동 생성기")
    print("#---------------------------------------------------------")
    while True:
        try:
            val = input("생성할 패턴 크기 N (홀수 권장, 3 이상의 정수, 엔터 시 종료): ").strip()
            if not val:
                break
            n = int(val)
            if n < 2:
                print("2 이상의 정수를 입력하세요.")
                continue
            
            cross_mat = generate_cross_pattern(n)
            x_mat = generate_x_pattern(n)
            
            print(f"\n[생성된 {n}x{n} Cross 패턴]")
            for r in cross_mat:
                print(" ".join(f"{int(v)}" for v in r))
            
            print(f"\n[생성된 {n}x{n} X 패턴]")
            for r in x_mat:
                print(" ".join(f"{int(v)}" for v in r))
            print()
            break
        except ValueError:
            print("올바른 정수를 입력하세요.")
        except (EOFError, KeyboardInterrupt):
            print("\n패턴 생성을 종료합니다.")
            break


def run_unit_tests():
    """단위 테스트 실행 (test_simulator.py 연동)"""
    print("#---------------------------------------")
    print("# [단위 테스트] test_simulator.py 실행")
    print("#---------------------------------------")
    loader = unittest.TestLoader()
    suite = loader.discover(start_dir=".", pattern="test_simulator.py")
    runner = unittest.TextTestRunner(verbosity=2)
    runner.run(suite)
    print()


def main():
    """메인 실행 진입점"""
    print("=== Mini NPU Simulator ===\n")
    print("[모드 선택]")
    print("1. 사용자 입력 (3x3)")
    print("2. data.json 분석")
    print("3. [보너스] 1D 메모리 평탄화 최적화 벤치마크")
    print("4. [보너스] N x N 패턴 자동 생성기")
    print("5. 단위 테스트 실행 (test_simulator.py)")
    print("6. 종료")
    
    try:
        choice = input("선택: ").strip()
    except (EOFError, KeyboardInterrupt):
        print("\n프로그램을 종료합니다.")
        return
    
    print()
    if choice == "1":
        run_mode_1()
    elif choice == "2":
        run_mode_2()
    elif choice == "3":
        run_bonus_flatten_benchmark()
    elif choice == "4":
        run_bonus_pattern_generator()
    elif choice == "5":
        run_unit_tests()
    elif choice == "6":
        print("프로그램을 종료합니다.")
    else:
        print("잘못된 선택입니다. 1~6 사이의 숫자를 입력하세요.")


if __name__ == "__main__":
    main()
