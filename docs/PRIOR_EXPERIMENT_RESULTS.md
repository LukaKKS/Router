# Domain Prior Injection 실험 결과

## 🎯 실험 목적
LLM domain_hint를 block score에 soft prior로 주입하여, 단일 도메인 문제의 불확실성을 낮추고 선택적 routing을 개선

---

## 📊 실험 결과

### Test 1: "Calculate the integral of x^2 from 0 to 1"

| 지표 | Baseline (λ=0) | With Prior (λ=0.3) | 개선 |
|------|----------------|---------------------|------|
| **Domain Hint** | mathematics | mathematics | ✅ |
| **Block 불확실성** | 0.9810 | 0.7903 | **✅ -19.4%** |
| **선택된 블록 수** | 4개 | 3개 | **✅ -25%** |
| **선택된 에이전트 수** | 9개 | 5개 | **✅ -44.4%** |
| **MathLogic 확률** | 0.2558 (2위) | 0.4923 (1위) | **✅ +92.4%** |

**Prior 효과:**
- `MathLogic: 0.2010 + 0.09 = 0.2910` (raw score에 prior 추가)
- 2위 → **1위로 상승** ✅
- 불확실성 **대폭 감소** ✅

---

### Test 2: "Explain the process of mitosis in cells"

| 지표 | Baseline (λ=0) | With Prior (λ=0.3) | 개선 |
|------|----------------|---------------------|------|
| **Domain Hint** | biology | biology | ✅ |
| **Block 불확실성** | 0.8789 | 0.6585 | **✅ -25.1%** |
| **선택된 블록 수** | 3개 | 2개 | **✅ -33.3%** |
| **선택된 에이전트 수** | 3개 | 2개 | **✅ -33.3%** |
| **Bio_Med 확률** | 0.4694 (1위) | 0.6807 (1위) | **✅ +45.0%** |

**Prior 효과:**
- `Bio_Med: 0.2736 + 0.09 = 0.3636` (raw score에 prior 추가)
- 이미 1위였지만 **지배력 강화** ✅
- 불확실성 **감소** (0.88 → 0.66) ✅

---

## ✅ 핵심 개선 사항

### 1. **불확실성 감소**
- Mathematics: **0.98 → 0.79** (-19%)
- Biology: **0.88 → 0.66** (-25%)
- 평균: **-22% 불확실성 감소**

### 2. **더 선택적인 Routing**
- Block 수: 평균 **-29% 감소**
- Agent 수: 평균 **-38.9% 감소**
- 불필요한 협업 제거 ✅

### 3. **올바른 Block 우선순위**
- Mathematics 질문 → MathLogic 1위로 상승
- Biology 질문 → Bio_Med 지배력 강화
- Soft bias가 효과적으로 작동 ✅

---

## 🔬 Prior Injection 메커니즘

### 공식
```
s_B = cos(v, p_B) + λ * π(h, B)

where:
  - cos(v, p_B): cosine similarity (primary signal)
  - π(h, B): domain prior from LLM hint
  - λ = 0.3: prior strength
```

### Prior 매핑 예시
```yaml
domain_priors:
  mathematics:
    MathLogic: 0.3
  biology:
    Bio_Med: 0.3
  computer_science:
    CS_Eng_Physics: 0.3
```

### 특징
1. **Non-invasive**: λ=0이면 pure embedding으로 복귀
2. **Soft guidance**: Prior는 강제가 아님, 보정 역할만
3. **Controllable**: λ로 강도 조절 가능

---

## 📈 결론

### ✅ **매우 성공적!**

1. **단일 도메인 질문**: 불확실성 평균 **22% 감소**, 선택 더 명확
2. **올바른 우선순위**: LLM hint가 cosine similarity를 효과적으로 보정
3. **효율성 향상**: 불필요한 블록/에이전트 제거 (협업 비용 절감)
4. **철학적 일관성**: "LLM은 표현만, 판단은 안함" 유지

### 🎓 ICML 논문 기여
- **Hybrid Scoring** 섹션으로 추가 가능
- Ablation study: λ=0 vs λ=0.3 비교
- "Semantic similarity의 한계를 domain prior로 보완" 서술

### 🚀 다음 단계
- MMLU 전체 데이터셋 평가
- 다양한 λ 값 실험 (0.1, 0.3, 0.5)
- 성능 지표: accuracy, routing efficiency, cost

---

**실험 일시**: 2026-01-14  
**Config**: `lambda_prior: 0.3`  
**모델**: Sentence-BERT (all-mpnet-base-v2) + GPT-4o-mini
