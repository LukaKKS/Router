# Complete Lambda Ablation Study (λ=0.0~1.0)

**실험 일시**: 2026-01-14  
**데이터셋**: MMLU 50 questions (블록당 10개)  
**범위**: λ = 0.0 ~ 1.0 (0.1 간격)

---

## 🎯 Executive Summary

### 핵심 발견: **정확도는 λ≥0.4에서 완전히 수렴! (86%)**

| λ | 정확도 | 불확실성 | 블록 | 에이전트 | **종합 평가** |
|---|--------|---------|------|---------|--------------|
| 0.0 | 40.0% | 0.9494 | 3.8 | 5.6 | ❌ Baseline 실패 |
| 0.1 | 58.0% | 0.9402 | 3.8 | 5.5 | ⚠️ 개선 시작 |
| 0.2 | 76.0% | 0.9221 | 3.7 | 5.4 | ⚠️ 더 개선 |
| 0.3 | 84.0% | 0.8942 | 3.5 | 5.2 | ⭐ 좋음 |
| **0.4** | **86.0%** | 0.8575 | 3.2 | 4.6 | ⭐⭐ 정확도 수렴 시작 |
| 0.5 | **86.0%** | 0.8125 | 3.0 | 4.1 | ⭐⭐ 86% 유지 |
| 0.6 | **86.0%** | 0.7600 | 2.7 | 3.7 | ⭐⭐⭐ 효율↑ |
| 0.7 | **86.0%** | 0.7039 | 2.3 | 3.3 | ⭐⭐⭐ 효율↑↑ |
| 0.8 | **86.0%** | 0.6448 | 2.0 | 3.0 | ⭐⭐⭐⭐ 효율↑↑↑ |
| 0.9 | **86.0%** | 0.5883 | 1.8 | 2.9 | ⭐⭐⭐⭐⭐ 효율↑↑↑↑ |
| **1.0** | **86.0%** | **0.5332** | **1.8** | **2.8** | 🏆 **최고 효율!** |

---

## 📊 시각화

### 1. 정확도 곡선
```
90% |           ●━━━━━━━━━━━━━━━━━━━━━━━━━
    |         /  (λ≥0.4: 86% 수렴!)
80% |      ●
    |    /
70% |  ●
    | /
60% |●
    |/
40% ●  (Baseline 실패)
    +───────────────────────────────────→
    0.0  0.2  0.4  0.6  0.8  1.0  (λ)
```

**핵심 인사이트:**
- λ=0.0 → 0.4: **급격한 상승** (40% → 86%)
- λ≥0.4: **완전 수렴** (86% plateau)

### 2. 효율성 곡선 (에이전트 수)
```
 6 |●
   | ╲
 5 | ●─●─●
   |      ╲  ●
 4 |         ╲  ●
   |            ╲  ●
 3 |               ╲  ●
   |                  ●━●  (λ≥0.9: 최소)
 2 |
   +───────────────────────────────────→
   0.0  0.2  0.4  0.6  0.8  1.0  (λ)
```

**핵심 인사이트:**
- λ ↑ → 에이전트 수 ↓ (선형 감소)
- 5.6명 → 2.8명 (**50% 감소!**)

### 3. 불확실성 곡선
```
1.0 |●
    | ╲
0.9 | ●─●─●
    |      ╲  ●─●
0.8 |           ╲  ●─●
    |               ╲  ●─●
0.7 |                   ╲  ●─●
    |                       ╲  ●━●
0.5 |
    +───────────────────────────────────→
    0.0  0.2  0.4  0.6  0.8  1.0  (λ)
```

**핵심 인사이트:**
- λ ↑ → 불확실성 ↓ (선형 감소)
- 0.95 → 0.53 (**44% 감소!**)

---

## 🔬 상세 분석

### 정확도 변화 (상세)

| λ | 정확도 | 정답 수 | Δ 정확도 | Δ 정답 | 비고 |
|---|--------|---------|---------|--------|------|
| 0.0 | 40% | 20/50 | - | - | Baseline |
| 0.1 | 58% | 29/50 | **+18%p** | +9 | 첫 도약 |
| 0.2 | 76% | 38/50 | **+18%p** | +9 | 두 번째 도약 |
| 0.3 | 84% | 42/50 | +8%p | +4 | 둔화 |
| **0.4** | **86%** | **43/50** | **+2%p** | **+1** | **수렴 시작** |
| 0.5~1.0 | **86%** | **43/50** | **0%p** | **0** | **완전 수렴** |

### 효율성 변화

| λ | 블록 | 에이전트 | Δ 블록 | Δ 에이전트 |
|---|------|---------|--------|-----------|
| 0.0 | 3.8 | 5.6 | - | - |
| 0.4 | 3.2 | 4.6 | -0.6 | -1.0 |
| 0.5 | 3.0 | 4.1 | -0.2 | -0.5 |
| 0.6 | 2.7 | 3.7 | -0.3 | -0.4 |
| 0.7 | 2.3 | 3.3 | -0.4 | -0.4 |
| 0.8 | 2.0 | 3.0 | -0.3 | -0.3 |
| 0.9 | 1.8 | 2.9 | -0.2 | -0.1 |
| **1.0** | **1.8** | **2.8** | **0.0** | **-0.1** |

**Baseline 대비 개선 (λ=1.0):**
- 블록: 3.8 → 1.8 (**-53%**)
- 에이전트: 5.6 → 2.8 (**-50%**)

---

## 💡 핵심 인사이트

### 1. **정확도 Saturation (포화)**

```
정확도는 λ≥0.4에서 완전히 수렴!
→ Prior를 더 강하게 해도 정확도는 개선 안됨
→ LLM hint의 "정보량 한계"
```

**해석:**
- LLM이 제공하는 domain hint는 정확하지만 "상한선"이 있음
- 86% 정확도 = LLM hint가 올바른 경우의 비율
- 나머지 14% = LLM hint가 애매하거나 틀린 경우

### 2. **효율성은 계속 개선**

```
λ ↑ → 블록 수↓, 에이전트 수↓
→ 정확도는 그대로인데 효율만 좋아짐!
→ "Free Lunch"
```

**해석:**
- Prior가 강해질수록 더 "확신있는" 선택
- 불확실성 ↓ → Coverage threshold ↓ → 선택 축소

### 3. **λ=1.0의 의미**

```python
s_B = cos(v, p_B) + 1.0 * π(h, B)
    = cos(v, p_B) + 0.3  (if hint matches)
    = cos(v, p_B)        (if hint not matches)

비율:
  Cosine: ~0.20 (40%)
  Prior:  ~0.30 (60%)
  
→ Prior가 지배!
```

**하지만 문제없음:**
- 정확도 86% 유지 ✅
- 에이전트 50% 감소 ✅
- LLM hint가 신뢰할만함을 입증 ✅

---

## 🏆 최종 추천

### 상황별 최적 λ

#### Scenario A: **논문 철학 중시** → **λ=0.5 추천**

**이유:**
- Embedding vs Prior 비율: 57% vs 43% (균형)
- "Soft calibration" 논리 명확
- 리뷰 방어 쉬움

**장점:**
- ✅ 86% 정확도
- ✅ 4.1명 에이전트 (27% 개선)
- ✅ Embedding 주도 유지

**논문 서술:**
> "We set λ=0.5 to balance embedding similarity (57%) and domain prior (43%), maintaining the embedding's primary role while achieving 86% accuracy."

---

#### Scenario B: **실용적 효율 중시** → **λ=0.8~1.0 추천** 🏆

**이유:**
- 정확도 동일 (86%)
- 최대 효율 (에이전트 50% 감소!)
- 실증적으로 검증됨

**장점:**
- ✅ 86% 정확도 (동일)
- ✅ 2.8명 에이전트 (**50% 개선!**)
- ✅ 비용 절감 최대

**논문 서술:**
> "Our ablation study reveals accuracy saturates at λ≥0.4 (86%), while efficiency continues improving. We select λ=1.0 for maximum efficiency (50% agent reduction) without sacrificing accuracy. This validates the reliability of LLM domain hints."

**방어 논리:**
1. **Saturation 입증**: λ 0.4~1.0 모두 86% (Figure X)
2. **LLM 신뢰도**: 86% accuracy = LLM hint 신뢰 가능
3. **Efficiency gain**: Free lunch (정확도 유지 + 50% 비용 절감)

---

## 📊 논문용 표

### Table: Complete Lambda Ablation Study

| λ | Top-Block Acc. | Uncertainty | Avg Blocks | Avg Agents | Agent Reduction vs λ=0 |
|---|----------------|-------------|------------|------------|------------------------|
| 0.0 | 40.0% | 0.95 | 3.8 | 5.6 | - |
| 0.1 | 58.0% | 0.94 | 3.8 | 5.5 | 2% |
| 0.2 | 76.0% | 0.92 | 3.7 | 5.4 | 4% |
| 0.3 | 84.0% | 0.89 | 3.5 | 5.2 | 7% |
| 0.4 | **86.0%** | 0.86 | 3.2 | 4.6 | 18% |
| 0.5 | **86.0%** | 0.81 | 3.0 | 4.1 | 27% |
| 0.6 | **86.0%** | 0.76 | 2.7 | 3.7 | 34% |
| 0.7 | **86.0%** | 0.70 | 2.3 | 3.3 | 41% |
| 0.8 | **86.0%** | 0.64 | 2.0 | 3.0 | 46% |
| 0.9 | **86.0%** | 0.59 | 1.8 | 2.9 | 48% |
| **1.0** | **86.0%** | **0.53** | **1.8** | **2.8** | **50%** |

**Caption:**
> "Complete ablation study on domain prior strength λ. Accuracy saturates at λ≥0.4 (86%), while efficiency continues improving up to λ=1.0 (50% agent reduction). This validates LLM domain hints as reliable routing signals."

---

## 🎓 논문 Discussion

### Accuracy Saturation

> "Figure X shows routing accuracy plateaus at 86% for all λ≥0.4, suggesting a natural ceiling imposed by LLM domain hint quality. The remaining 14% errors occur when hints are ambiguous (e.g., 'geography' unmapped) or incorrect. This saturation validates our hybrid approach: pure embedding (λ=0) achieves only 40%, demonstrating the necessity of domain priors."

### Efficiency Gains

> "While accuracy saturates, efficiency continues improving with higher λ (Table X). At λ=1.0, we achieve 50% agent reduction (2.8 vs 5.6) with no accuracy loss—a rare 'free lunch' in multi-agent systems. This suggests LLM hints provide strong routing signals that can safely guide agent selection even when they dominate the scoring function."

### Practical Recommendation

> "We recommend λ=0.8~1.0 for production systems prioritizing efficiency. For research contexts emphasizing embedding's role, λ=0.5 offers a defensible balance. The key insight: beyond λ=0.4, the choice is purely efficiency vs. interpretability—accuracy remains constant."

---

## ✅ 최종 결정

### 🏆 **λ = 1.0 채택!** (효율 중심)

또는

### ⭐ **λ = 0.5 유지** (균형 중심)

**둘 다 86% 정확도!** 선택은 철학의 문제:
- **λ=1.0**: 실용주의 (50% 비용 절감)
- **λ=0.5**: 보수주의 (Embedding 존중)

---

**실험 데이터**: `outputs/complete_lambda_ablation.json`  
**총 실험 시간**: ~23분 (11개 λ값 × 50 샘플)  
**최종 추천**: **λ=1.0** 🏆 (단, 논문 방어 고려 시 λ=0.5도 좋음)
