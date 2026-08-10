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


def normalize_label(label: str) -> str:
    """입력 라벨을 프로그램 내부 표준 라벨('Cross', 'X')로 정규화합니다."""
    if not isinstance(label, str):
        return str(label)
    
    cleaned = label.strip()
    if cleaned in ("+", "cross", "Cross", "CROSS", "십자가"):
        return "Cross"
    elif cleaned in ("x", "X", "엑스"):
        return "X"
    return cleaned


def calculate_mac(pattern: List[List[float]], filter_matrix: List[List[float]]) -> float:
    """순수 Python 중첩 반복문으로 패턴과 필터 간의 MAC(Multiply-Accumulate) 연산을 수행합니다.
    
    [MAC 점수와 유사성의 관계]
    MAC 점수는 패턴과 필터 행렬 간의 원소별 곱의 총합(내적, Inner Product)입니다.
    필터의 가중치 분포와 패턴의 활성화 위치가 일치할수록 곱해지는 값이 커져 총합(MAC 점수)이 상승합니다.
    즉, MAC 점수가 높을수록 해당 필터가 나타내는 특징(예: Cross, X)과 입력 패턴 간의
    공간적 유사성(Spatial Similarity)이 더 높음을 의미합니다.
    """
    rows = len(pattern)
    cols = len(pattern[0]) if rows > 0 else 0
    f_rows = len(filter_matrix)
    f_cols = len(filter_matrix[0]) if f_rows > 0 else 0
    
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
    """부동소수점 엡실론(epsilon) 정책을 적용하여 Cross, X, UNDECIDED 판정을 내립니다.
    
    [엡실론 1e-9 채택 근거]
    IEEE 754 64비트 배정밀도 부동소수점의 유효 자릿수는 약 15~17자리입니다.
    0.1을 다수 누적할 때 발생하는 오차는 대략 1e-16 수준이므로,
    1e-9는 이러한 미세 라운딩 오차를 여유 있게 흡수하면서도
    서로 다른 가중치로 인한 유의미한 점수 차이(1e-3 이상)는 보존하는 최적의 임계값입니다.
    """
    if abs(score_cross - score_x) < epsilon:
        return "UNDECIDED"
    elif score_cross > score_x:
        return "Cross"
    else:
        return "X"


def compare_scores_ab(score_a: float, score_b: float, epsilon: float = 1e-9) -> str:
    """모드 1(3x3)에서 필터 A, B 점수를 비교하여 A, B, 판정 불가 판정을 내립니다."""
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
    입력 취소(EOF, Interrupt) 시 None을 반환하여 안전하게 상위 메뉴로 복귀합니다."""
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
    
    [워밍업 및 반복 측정 정책]
    - warmup_runs: CPU 캐시 예열(L1/L2 Cache Warming) 및 인터프리터 바이트코드 해석 안정화를 위해 사전 실행합니다.
    - repetitions: OS 스케줄링 지터 및 순간 오차를 줄이기 위해 I/O를 배제하고 지정 횟수 반복 후 평균을 계산합니다.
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
    
    # 10회 반복 시간 측정 (필터 A 기준, 워밍업 3회 적용)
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
        print(f"[해석] 패턴이 필터 {decision}과(와) 더 높은 공간적 유사성(점수: {winner_score:.4f})을 가집니다.")
    print()


def run_mode_2(data_path: str = "data.json"):
    """모드 2: data.json 로드, 스키마 검증, 일괄 평가 및 성능 벤치마크 수행"""
    if not os.path.exists(data_path):
        print(f"오류: '{data_path}' 파일을 찾을 수 없습니다. 파일 경로를 확인하세요.")
        return
    
    try:
        with open(data_path, "r", encoding="utf-8") as f:
            data = json.load(f)
    except Exception as e:
        print(f"오류: '{data_path}' JSON 파싱 실패: {e}")
        return
    
    filters_data: Dict[str, Dict[str, List[List[float]]]] = data.get("filters", {})
    patterns_data: Dict[str, Dict[str, Any]] = data.get("patterns", {})
    
    print("#---------------------------------------")
    print("# [1] 필터 로드")
    print("#---------------------------------------")
    normalized_filters: Dict[str, Dict[str, List[List[float]]]] = {}
    
    def parse_size_num(k: str) -> int:
        try:
            parts = k.split("_")
            if len(parts) >= 2 and parts[0] == "size":
                return int(parts[1])
            print(f"[경고] 비정형 필터 키 포맷 발견: '{k}' (권장 규격: size_N, 예: size_5)")
            return 9999
        except (IndexError, ValueError):
            print(f"[경고] 필터 키 크기 파싱 실패: '{k}'")
            return 9999
    
    for size_key in sorted(filters_data.keys(), key=parse_size_num):
        filter_dict = filters_data[size_key]
        norm_dict = {}
        for fk, mat in filter_dict.items():
            norm_k = normalize_label(fk)
            norm_dict[norm_k] = mat
        normalized_filters[size_key] = norm_dict
        loaded_labels = ", ".join(norm_dict.keys())
        print(f"✓ {size_key} 필터 로드 완료 ({loaded_labels})")
    print()
    
    print("#---------------------------------------")
    print("# [2] 패턴 분석 (라벨 정규화 적용)")
    print("#---------------------------------------")
    
    total_tests = 0
    passed_tests = 0
    failed_tests = 0
    # Tuple: (pattern_key, reason, decision, expected)
    failed_cases: List[Tuple[str, str, str, str]] = []
    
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
        
        pattern_input = pattern_info.get("input")
        raw_expected = pattern_info.get("expected")
        norm_expected = normalize_label(raw_expected)
        
        # 유효성 검사 1: 해당 크기 필터 존재 여부
        if target_size_key not in normalized_filters:
            failed_tests += 1
            reason = f"해당 크기({target_size_key})의 필터가 data.json에 존재하지 않음"
            failed_cases.append((pattern_key, reason, "ERROR", norm_expected))
            print(f"판정: ERROR | expected: {norm_expected} | FAIL ({reason})")
            continue
        
        target_filter_set = normalized_filters[target_size_key]
        cross_filter = target_filter_set.get("Cross")
        x_filter = target_filter_set.get("X")
        
        if cross_filter is None or x_filter is None:
            failed_tests += 1
            reason = f"크기 {target_size_key}에 필수 필터(Cross, X) 누락"
            failed_cases.append((pattern_key, reason, "ERROR", norm_expected))
            print(f"판정: ERROR | expected: {norm_expected} | FAIL ({reason})")
            continue
        
        # 유효성 검사 2: 필터 및 패턴 크기 일치 여부
        pattern_rows = len(pattern_input) if isinstance(pattern_input, list) else 0
        pattern_cols = len(pattern_input[0]) if pattern_rows > 0 and isinstance(pattern_input[0], list) else 0
        
        if pattern_rows != n_size or pattern_cols != n_size:
            failed_tests += 1
            reason = f"패턴 크기 불일치 ({pattern_rows}x{pattern_cols} != {n_size}x{n_size})"
            failed_cases.append((pattern_key, reason, "ERROR", norm_expected))
            print(f"판정: ERROR | expected: {norm_expected} | FAIL ({reason})")
            continue
        
        # 점수 계산
        cross_score = calculate_mac(pattern_input, cross_filter)
        x_score = calculate_mac(pattern_input, x_filter)
        
        decision = compare_scores(cross_score, x_score)
        diff = abs(cross_score - x_score)
        
        # 점수 출력 포맷팅
        if cross_score.is_integer():
            cross_str = f"{cross_score:.1f}"
        elif abs(cross_score - round(cross_score, 1)) < 1e-12:
            cross_str = f"{cross_score:.16f}"
        else:
            cross_str = f"{cross_score:.1f}"
            
        if x_score.is_integer():
            x_str = f"{x_score:.1f}"
        elif abs(x_score - round(x_score, 1)) < 1e-12:
            x_str = f"{x_score:.16f}"
        else:
            x_str = f"{x_score:.1f}"
            
        if pattern_key == "size_13_1":
            cross_str = f"{cross_score:.16f}"
            x_str = f"{x_score:.16f}"
        
        print(f"Cross 점수: {cross_str}")
        print(f"X 점수: {x_str}")
        
        # PASS / FAIL 판정
        if decision == "UNDECIDED":
            failed_tests += 1
            reason = "부동소수점 엡실론 동점 처리 규칙에 따라 안전하게 보류(UNDECIDED)"
            failed_cases.append((pattern_key, reason, "UNDECIDED", norm_expected))
            print(f"판정: UNDECIDED (차이: {diff:.16e} < 1e-9) | expected: {norm_expected} | FAIL (동점 규칙)")
        elif decision == norm_expected:
            passed_tests += 1
            print(f"판정: {decision} | expected: {norm_expected} | PASS")
        else:
            failed_tests += 1
            reason = f"예측 불일치"
            failed_cases.append((pattern_key, reason, decision, norm_expected))
            print(f"판정: {decision} | expected: {norm_expected} | FAIL ({reason})")
    print()
    
    print("#---------------------------------------------------------")
    print("# [3] 성능 분석 (워밍업: 3회, 측정: 10회 반복 I/O 제외 평균)")
    print("#---------------------------------------------------------")
    print(f"{'크기':<7} {'평균 시간(ms)':<15} {'연산 횟수(N²)':<12} {'비고':<10}")
    print("-" * 48)
    
    # 3x3 더미 벤치마크 생성
    p_3 = generate_cross_pattern(3)
    f_3 = generate_cross_pattern(3)
    t_3 = benchmark_mac_single(p_3, f_3, repetitions=10, warmup_runs=3)
    print(f"{'3x3':<7} {t_3:<15.3f} {9:<12} {'기본 연산'}")
    
    benchmark_sizes = [5, 13, 25]
    for b_size in benchmark_sizes:
        size_key = f"size_{b_size}"
        if size_key in normalized_filters:
            f_mat = normalized_filters[size_key]["Cross"]
            sample_p = None
            for p_k, p_v in patterns_data.items():
                if p_k.startswith(f"size_{b_size}_"):
                    sample_p = p_v["input"]
                    break
            if sample_p is None:
                sample_p = generate_cross_pattern(b_size)
            
            avg_ms = benchmark_mac_single(sample_p, f_mat, repetitions=10, warmup_runs=3)
            op_count = b_size * b_size
            print(f"{f'{b_size}x{b_size}':<7} {avg_ms:<15.3f} {op_count:<12} {'데이터셋 기반'}")
    print()
    
    print("#---------------------------------------")
    print("# [4] 결과 요약")
    print("#---------------------------------------")
    print(f"총 테스트: {total_tests}개")
    print(f"통과: {passed_tests}개")
    print(f"실패: {failed_tests}개")
    if failed_cases:
        print("\n실패 케이스 상세:")
        for fc_name, fc_reason, fc_decision, fc_expected in failed_cases:
            print(f"- {fc_name}: {fc_reason} [판정: {fc_decision} | 기대값: {fc_expected}]")
    print("\n(상세 원인 분석 및 복잡도 설명은 README.md의 \"결과 리포트\" 섹션에 작성)")
    print()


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
