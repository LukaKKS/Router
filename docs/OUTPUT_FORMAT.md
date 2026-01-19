# Router 출력 형식 가이드

## 🎯 핵심 개념: 누적 커버리지 기반 선택

우리 Router는 **NO Top-K!** 원칙을 따릅니다. 즉, "몇 개의 에이전트를 선택할까?"가 아니라 **"얼마나 많은 확률 질량(probability mass)을 커버할까?"** 를 기준으로 선택합니다.

### 왜 확률값(p_r)이 중요한가?

각 역할의 확률 `p_r`은:
1. **측정값(measurement)** : 역할이 문제와 얼마나 관련있는지
2. **기여도(contribution weight)** : 다운스트림 시스템에서 가중치로 사용 가능
3. **중요도 지표(importance indicator)** : 높은 p_r = 핵심 역할, 낮은 p_r = 보조 역할

⚠️ **주의**: `p_r`은 "정답 확률"이 아닙니다! 순수하게 "의미적 관련도"입니다.

---

## 📋 출력 형식

```python
result = router.route(question)

# 출력 구조:
{
  # === 선택된 역할 (Backward Compatibility) ===
  "selected_roles": [
    "Biologist",
    "Physicist",
    "Medical_Researcher",
    ...
  ],
  
  # === 역할 확률 (핵심!) ===
  "role_probabilities": {
    "Biologist": 0.0928,           # 가장 관련도 높음
    "Physicist": 0.0692,
    "Medical_Researcher": 0.0631,
    ...
    "Generalist": 0.0475           # 가장 관련도 낮지만 커버리지 위해 포함
  },
  
  # === 선택된 블록 ===
  "selected_blocks": [
    "Bio_Med",
    "CS_Eng_Physics",
    ...
  ],
  
  # === 블록 확률 ===
  "block_probabilities": {
    "Bio_Med": 0.2171,
    "CS_Eng_Physics": 0.2022,
    ...
  },
  
  # === 요약 정보 ===
  "num_agents": 16,                # 총 선택된 에이전트 수
  "num_blocks": 6,                 # 총 선택된 블록 수
  
  # === 커버리지 정보 ===
  "coverage": {
    "block_coverage": 1.0000,      # 실제 달성한 블록 커버리지
    "role_coverage": 0.9110,       # 실제 달성한 역할 커버리지
    "block_threshold": 0.9432,     # 블록 적응 임계값 ρ_B(ũ_B)
    "role_threshold": 0.8925       # 역할 적응 임계값 ρ(ũ)
  },
  
  # === 불확실성 정보 ===
  "uncertainty": {
    "block_uncertainty": 0.9897,   # 블록 레벨 불확실성 ũ_B
    "role_uncertainty": 0.9939     # 역할 레벨 불확실성 ũ
  },
  
  # === 디버그 정보 (상세) ===
  "debug_info": { ... }
}
```

---

## 🔍 출력 해석 가이드

### 1️⃣ 확률값(p_r) 해석

```python
role_probs = result['role_probabilities']

# 예시: 생물학 질문
# Biologist:         0.0928  ████▌  ← 핵심 역할
# Physicist:         0.0692  ███▍   ← 주요 역할
# Medical_Researcher:0.0631  ███▏   ← 주요 역할
# ...
# Generalist:        0.0475  ██▍    ← 보조 역할
```

**활용 방법:**
- **Weighted Voting**: `final_answer = Σ(w_r · answer_r)` where `w_r = p_r`
- **Priority Assignment**: 높은 p_r → 먼저 실행
- **Budget Allocation**: 제한된 리소스를 p_r에 비례해 배분

### 2️⃣ 불확실성(ũ) 해석

| 범위 | 의미 | 선택 전략 |
|------|------|-----------|
| ũ < 0.3 | **확실함** (단일 도메인) | 적은 에이전트, 낮은 커버리지 |
| 0.3 ≤ ũ < 0.7 | **보통** (일부 교차) | 중간 에이전트 수 |
| ũ ≥ 0.7 | **불확실함** (교차 도메인) | 많은 에이전트, 높은 커버리지 |

**예시:**
```
불확실성: 0.9939 (매우 높음)
→ 해석: 복잡한 교차 도메인 문제
→ 전략: 16개 에이전트 선택 (다양한 관점 필요)
```

### 3️⃣ 커버리지 임계값(ρ) 해석

```
ρ(ũ) = ρ_min + (ρ_max - ρ_min) · σ(β(ũ - τ))
```

**동작 원리:**
- `ũ` 낮음 → `ρ ≈ ρ_min` → 적은 누적 질량 필요 → 적은 에이전트
- `ũ` 높음 → `ρ ≈ ρ_max` → 많은 누적 질량 필요 → 많은 에이전트

**예시:**
```
Role Uncertainty: 0.9939
Adaptive Threshold: 0.8925  ← 높은 불확실성 → 높은 임계값
Actual Coverage: 0.9110     ← 16개 에이전트로 달성
```

### 4️⃣ 누적 선택 알고리즘

```python
# 의사 코드
sorted_roles = sort_by_probability(roles, descending=True)
cumulative = 0.0
selected = []

for role in sorted_roles:
    cumulative += p_role
    selected.append(role)
    
    if cumulative >= ρ(ũ):  # 임계값 도달
        break

return selected
```

**특징:**
- ✅ **NO Top-K!** : K를 직접 지정하지 않음
- ✅ **적응적** : 불확실성에 따라 자동 조절
- ✅ **원칙적** : 확률론적 의미가 명확함

---

## 💻 사용 예시

### 예시 1: 단순 선택

```python
result = router.route("What is 2+2?")

print(f"Selected: {result['num_agents']} agents")
print(f"Uncertainty: {result['uncertainty']['role_uncertainty']:.4f}")

# 출력:
# Selected: 3 agents  ← 낮은 불확실성 → 적은 에이전트
# Uncertainty: 0.1234
```

### 예시 2: 확률 기반 가중 투표

```python
result = router.route(question)

# 각 에이전트가 답변 생성
answers = {}
for role_id in result['selected_roles']:
    answers[role_id] = agent_pool[role_id].answer(question)

# 확률 가중 집계
role_probs = result['role_probabilities']
weighted_scores = {}

for option in options:
    score = sum(
        role_probs[role_id] * answers[role_id].score(option)
        for role_id in result['selected_roles']
    )
    weighted_scores[option] = score

final_answer = max(weighted_scores, key=weighted_scores.get)
```

### 예시 3: 리소스 예산 할당

```python
result = router.route(question)
total_budget = 1000  # tokens

# p_r에 비례하여 예산 배분
role_probs = result['role_probabilities']
total_prob = sum(role_probs.values())

for role_id, prob in role_probs.items():
    budget = int((prob / total_prob) * total_budget)
    agent_pool[role_id].generate(question, max_tokens=budget)
```

---

## 🎓 이론적 배경

### 누적 확률 질량 (Cumulative Probability Mass)

$$
\sum_{i=1}^{K} p_{(i)} \geq \rho(\tilde{u})
$$

where:
- $p_{(i)}$: i번째로 높은 확률
- $\rho(\tilde{u})$: 적응 커버리지 임계값
- $K$: 선택된 에이전트 수 (자동 결정)

### 적응 커버리지 함수

$$
\rho(\tilde{u}) = \rho_{\min} + (\rho_{\max} - \rho_{\min}) \cdot \sigma(\beta(\tilde{u} - \tau))
$$

**특징:**
- **S-curve** : 부드러운 전환
- **불확실성 기반** : ũ가 높으면 더 많은 에이전트
- **해석 가능** : 각 파라미터가 명확한 의미

---

## 🔬 검증 방법

### 출력 검증 체크리스트

```python
result = router.route(question)

# ✅ 기본 검증
assert len(result['selected_roles']) == result['num_agents']
assert len(result['role_probabilities']) == result['num_agents']
assert set(result['selected_roles']) == set(result['role_probabilities'].keys())

# ✅ 확률 합
total_prob = sum(result['role_probabilities'].values())
assert 0.0 < total_prob <= 1.0

# ✅ 커버리지 달성
assert result['coverage']['role_coverage'] >= result['coverage']['role_threshold']

# ✅ 불확실성 범위
assert 0.0 <= result['uncertainty']['role_uncertainty'] <= 1.0

print("✅ All checks passed!")
```

---

## 📚 추가 자료

- **README.md** : 전체 시스템 개요
- **IMPLEMENTATION_STATUS.md** : 구현 상세
- **COMPLETION_SUMMARY.md** : 최종 요약
- **example.py** : 실행 가능한 예시 코드

---

## 🎉 요약

| 항목 | 설명 |
|------|------|
| **핵심 원칙** | NO Top-K! 누적 커버리지 기반 |
| **출력 핵심** | `role_probabilities` (각 역할의 p_r) |
| **p_r 의미** | 의미적 관련도 / 기여도 가중치 |
| **선택 기준** | Σp_r ≥ ρ(ũ) (적응 임계값) |
| **에이전트 수** | 불확실성에 따라 자동 결정 |
| **활용 방법** | 가중 투표, 우선순위, 예산 배분 |

---

**Version**: 1.2.0  
**Last Updated**: 2026-01-14  
**Status**: Production Ready ✅
