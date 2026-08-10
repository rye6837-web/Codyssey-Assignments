"""
Mini NPU Simulator 단위 테스트 스위트
라벨 정규화, MAC 연산 정확성, 엡실론 기반 동점 판정, 패턴 생성기 등을 검증합니다.
"""

import unittest
from main import (
    normalize_label,
    calculate_mac,
    calculate_mac_1d,
    flatten_2d,
    compare_scores,
    compare_scores_ab,
    generate_cross_pattern,
    generate_x_pattern,
)


class TestLabelNormalization(unittest.TestCase):
    """라벨 정규화(normalize_label) 함수 테스트"""

    def test_cross_mappings(self):
        """Cross 계열 라벨의 표준화 검증"""
        for raw in ["+", "cross", "Cross", "CROSS", "십자가", " + ", "  cross  "]:
            self.assertEqual(normalize_label(raw), "Cross", f"Failed for: {raw}")

    def test_x_mappings(self):
        """X 계열 라벨의 표준화 검증"""
        for raw in ["x", "X", "엑스", " x ", " X "]:
            self.assertEqual(normalize_label(raw), "X", f"Failed for: {raw}")

    def test_unknown_labels(self):
        """정의되지 않은 라벨은 원형(공백제거) 유지 검증"""
        self.assertEqual(normalize_label("Circle"), "Circle")
        self.assertEqual(normalize_label(" 삼각형 "), "삼각형")


class TestMACOperations(unittest.TestCase):
    """MAC(Multiply-Accumulate) 연산 함수 테스트"""

    def test_calculate_mac_identity(self):
        """기본 3x3 단위 행렬 MAC 연산 검증"""
        pattern = [
            [1.0, 0.0, 1.0],
            [0.0, 1.0, 0.0],
            [1.0, 0.0, 1.0],
        ]
        filter_mat = [
            [1.0, 0.0, 1.0],
            [0.0, 1.0, 0.0],
            [1.0, 0.0, 1.0],
        ]
        score = calculate_mac(pattern, filter_mat)
        self.assertAlmostEqual(score, 5.0)

    def test_calculate_mac_similarity_property(self):
        """MAC 점수 상승이 패턴과 필터 간 유사성 증가를 반영하는지 검증"""
        base_filter = [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
        # 낮은 유사성 패턴
        low_sim_pattern = [
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
            [1.0, 0.0, 0.0],
        ]
        # 높은 유사성 패턴
        high_sim_pattern = [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
            [0.0, 0.0, 1.0],
        ]
        low_score = calculate_mac(low_sim_pattern, base_filter)
        high_score = calculate_mac(high_sim_pattern, base_filter)
        self.assertGreater(high_score, low_score, "완전 일치 패턴의 MAC 점수가 더 높아야 합니다.")

    def test_calculate_mac_size_mismatch_exception(self):
        """행/열 크기 불일치 시 ValueError 발생 검증"""
        p = [[1.0, 2.0], [3.0, 4.0]]
        f = [[1.0, 2.0, 3.0], [4.0, 5.0, 6.0]]
        with self.assertRaises(ValueError):
            calculate_mac(p, f)

    def test_flatten_and_1d_mac(self):
        """2D 평탄화 및 1D MAC 연산 동등성 검증"""
        p_2d = [[1.0, 2.0], [3.0, 4.0]]
        f_2d = [[0.5, 1.5], [2.5, 3.5]]
        score_2d = calculate_mac(p_2d, f_2d)
        
        p_1d = flatten_2d(p_2d)
        f_1d = flatten_2d(f_2d)
        score_1d = calculate_mac_1d(p_1d, f_1d)
        self.assertAlmostEqual(score_2d, score_1d)


class TestEpsilonDecision(unittest.TestCase):
    """부동소수점 엡실론 기반 동점 판정 로직 테스트"""

    def test_compare_scores_clear_cross(self):
        """Cross 점수가 확연히 높은 경우"""
        self.assertEqual(compare_scores(5.0, 3.0), "Cross")

    def test_compare_scores_clear_x(self):
        """X 점수가 확연히 높은 경우"""
        self.assertEqual(compare_scores(2.0, 4.5), "X")

    def test_compare_scores_undecided_floating_point_error(self):
        """IEEE 754 부동소수점 오차(1e-16 수준 차이) 동점 판정(UNDECIDED) 검증"""
        # 0.1을 9번 반복 누적(0.8999999999999999) vs 0.9 (size_13_1 사례)
        val_accum = 0.0
        for _ in range(9):
            val_accum += 0.1
        val_direct = 0.9
        diff = abs(val_accum - val_direct)
        self.assertGreater(diff, 0.0)  # 미세한 부동소수점 오차 존재
        self.assertLess(diff, 1e-9)    # epsilon(1e-9) 범위 이내
        self.assertEqual(compare_scores(val_direct, val_accum), "UNDECIDED")

    def test_compare_scores_ab(self):
        """모드 1 전용 판정 함수 검증"""
        self.assertEqual(compare_scores_ab(10.0, 5.0), "A")
        self.assertEqual(compare_scores_ab(3.0, 7.0), "B")
        self.assertIn("판정 불가", compare_scores_ab(5.0000000001, 5.0000000002))


class TestPatternGenerators(unittest.TestCase):
    """패턴 자동 생성기 테스트"""

    def test_generate_cross_pattern(self):
        """3x3 Cross 패턴 생성 구조 검증"""
        cross = generate_cross_pattern(3)
        expected = [
            [0.0, 1.0, 0.0],
            [1.0, 1.0, 1.0],
            [0.0, 1.0, 0.0],
        ]
        self.assertEqual(cross, expected)

    def test_generate_x_pattern(self):
        """3x3 X 패턴 생성 구조 검증"""
        x_mat = generate_x_pattern(3)
        expected = [
            [1.0, 0.0, 1.0],
            [0.0, 1.0, 0.0],
            [1.0, 0.0, 1.0],
        ]
        self.assertEqual(x_mat, expected)


if __name__ == "__main__":
    unittest.main()
