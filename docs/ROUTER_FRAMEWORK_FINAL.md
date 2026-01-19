# 2-Stage Soft-Gated, Uncertainty-Aware Multi-Agent Router
## 최종 프레임워크 설명

**버전**: Final (2026-01-14)  
**Lambda**: 0.5 (Domain Prior Strength)

---

## 🎯 프레임워크 개요

### 핵심 목적
**"이 문제를 풀기 위해, 어떤 종류의 전문가들이 참여해야 하는가?"**

Router는:
- ✅ 참여 후보를 고르는 일만 한다
- ❌ 추론하지 않음
- ❌ 정답 비교/판단 안 함
- ❌ 에이전트 간 토론 구조를 설계하지 않음

---

## 📐 전체 구조 (2-Stage Pipeline)

```
Question q
    ↓
┌─────────────────────────────────────────┐
│ Stage-0: Representation Generation      │
│ → LLM: Domain hint 생성                  │
│ → Embedding: q와 t 임베딩                │
│ → Mixed: v = α·Embed(q) + (1-α)·Embed(t)│
└─────────────────────────────────────────┘
    ↓ v (mixed representation)
┌─────────────────────────────────────────┐
│ Stage-1: Adaptive Soft Block Routing    │
│ → Block scores: cos(v, p_B) + λ·π(h, B) │
│ → Block probabilities (softmax)          │
│ → Uncertainty 계산                       │
│ → Adaptive coverage threshold           │
│ → Cumulative selection (NO Top-K!)       │
└─────────────────────────────────────────┘
    ↓ Selected Blocks
┌─────────────────────────────────────────┐
│ Stage-2: Adaptive Role Routing          │
│ → Candidate roles from selected blocks  │
│ → Role scores: cos(v, p_r)              │
│ → Role probabilities (softmax)           │
│ → Uncertainty 계산                       │
│ → Adaptive coverage threshold           │
│ → Cumulative selection (NO Top-K!)       │
└─────────────────────────────────────────┘
    ↓
Selected Agents (A_0)
```

---

## 🔬 Stage-0: Representation Generation

### 목적
문제를 "의미적으로 정리"만 한다 (판단 금지!)

### 과정

#### 1. LLM Structured Summary
```python
LLM 입력: 질문 q
LLM 출력: {
    "task_format": "...",
    "domain_hint": "mathematics",  # 핵심!
    "key_concepts": [...],
    "routing_summary": "..."
}
```

**중요**: LLM은 판단하지 않음! 단지 "요약/표현"만 제공

#### 2. Mixed Embedding
```python
q_embedding = Embed(question)
t_embedding = Embed(summary_text)
v = α · q_embedding + (1-α) · t_embedding
```

**α = 0.5**: Question과 Summary를 동등하게 믹싱

### 출력
- `v`: Mixed representation vector (768-dim)
- `domain_hint`: LLM이 제공한 도메인 힌트

---

## 🎯 Stage-1: Adaptive Soft Block Routing

### 목적
**"이 문제는 어느 의미 영역(scope)에 속하는가?"**

### 과정

#### 1. Hybrid Block Scoring
```python
# Cosine similarity (primary signal)
cos_score = cosine_similarity(v, block_prototype)

# Domain prior (calibration signal)
prior = domain_priors[domain_hint][block_id]  # 예: 0.3
prior_boost = λ * prior  # λ=0.5 → 0.15

# Final score
s_B = cos_score + prior_boost
```

**λ = 0.5**: 
- Cosine: ~57% 기여
- Prior: ~43% 기여
- **균형잡힌 hybrid scoring**

#### 2. Block Probabilities
```python
p_B = exp(s_B / T_B) / Σ exp(s_B' / T_B)
```

**T_B = 0.1**: 매우 sharp한 분포 (낮은 temperature)

#### 3. Block Uncertainty
```python
ũ_B = -Σ p_B log(p_B) / log(|B|)
```

**의미**: 
- 낮음 (0.4~0.6): Single-domain 문제
- 높음 (0.8~0.9): Cross-domain 문제

**중요**: 실패 지표 ❌ / 제어 신호 ⭕

#### 4. Adaptive Coverage Threshold
```python
ρ_B(ũ_B) = ρ_min + (ρ_max - ρ_min) · σ(β(ũ_B - τ))
```

**파라미터**:
- ρ_min = 0.40 (확실할 때)
- ρ_max = 0.80 (불확실할 때)
- τ = 0.5 (threshold)
- β = 8.0 (steepness)

**동작**:
- ũ_B 낮음 → ρ_B 낮음 → 적은 block 선택
- ũ_B 높음 → ρ_B 높음 → 많은 block 선택

#### 5. Cumulative Selection (NO Top-K!)
```python
# 확률 내림차순 정렬
sorted_blocks = sort_by_probability(blocks)

# 누적 확률이 threshold에 도달할 때까지 선택
cumulative = 0.0
selected = []
for block in sorted_blocks:
    cumulative += p(block)
    selected.append(block)
    if cumulative >= ρ_B:
        break
```

**핵심**: K는 입력이 아니라 출력!

### 출력
- `selected_blocks`: 선택된 block 리스트
- `block_probabilities`: 각 block의 확률
- `block_uncertainty`: 불확실성 값

---

## 👥 Stage-2: Adaptive Role Routing

### 목적
**"선택된 영역 안에서 누가, 몇 명이 필요한가?"**

### 과정

#### 1. Candidate Roles
```python
# Stage-1에서 선택된 block들의 role만 고려
candidate_roles = []
for block in selected_blocks:
    candidate_roles.extend(block.roles)
```

**중요**: Stage-1 scope 내에서만 움직임

#### 2. Role Scoring
```python
s_r = cosine_similarity(v, role_prototype)
```

**참고**: Stage-2에서는 prior 사용 안 함 (이미 block에서 필터링됨)

#### 3. Role Probabilities
```python
p_r = exp(s_r / T_R) / Σ exp(s_r' / T_R)
```

**T_R = 0.1**: 매우 sharp한 분포

#### 4. Role Uncertainty
```python
ũ = -Σ p_r log(p_r) / log(|R_q|)
```

**의미**: Role-level 불확실성

#### 5. Adaptive Coverage Threshold
```python
ρ(ũ) = ρ_min_role + (ρ_max_role - ρ_min_role) · σ(β(ũ - τ))
```

**파라미터**:
- ρ_min_role = 0.30
- ρ_max_role = 0.75
- τ = 0.5
- β = 8.0

#### 6. Cumulative Selection
```python
# Stage-1과 동일한 방식
selected_roles = cumulative_selection(roles, ρ(ũ))
```

### 출력
- `selected_roles`: 최종 선택된 role 리스트
- `role_probabilities`: 각 role의 확률
- `role_uncertainty`: 불확실성 값

---

## 🎛️ 핵심 설계 원칙

### 1. **NO Top-K!**
```
❌ Top-K 방식:
   K=3 → 무조건 3개 선택
   → 문제마다 필요한 수가 다른데 강제로 고정

✅ Cumulative Selection:
   확률 누적이 threshold 도달할 때까지 선택
   → K는 출력 (문제에 따라 자동 결정)
```

### 2. **Uncertainty = 제어 신호 (NOT 실패 지표)**
```
❌ 잘못된 해석:
   Entropy 높음 = Router 실패

✅ 올바른 해석:
   Entropy 높음 = Cross-domain 문제
   → 더 많은 block/agent 필요
   → Coverage threshold 자동 증가
```

### 3. **2-Stage Coarse-to-Fine**
```
Stage-1: 큰 덩어리(block) 선택
  → 탐색 공간 축소
  → 의미적으로 큰 영역 결정

Stage-2: 세부 역할(role) 선택
  → Stage-1 scope 내에서만
  → 더 정밀한 선택
```

### 4. **Hybrid Scoring (Embedding + Prior)**
```
s_B = cos(v, p_B) + λ · π(h, B)

- Cosine: Semantic similarity (primary)
- Prior: Domain hint calibration (secondary)
- λ=0.5: 균형잡힌 hybrid
```

### 5. **Soft Guidance (NOT Hard Rule)**
```
Prior는 "강제"가 아니라 "힌트"
- Cosine similarity가 여전히 주도
- Prior는 경계 케이스를 결정하는 역할
```

---

## 📊 최종 출력 형식

```python
{
    # === 최종 결과 ===
    "final_agents": [
        {"agent": "Calculus_Linear_Algebra", "probability": 0.45},
        {"agent": "Probability_Statistics", "probability": 0.32},
        ...
    ],
    "num_agents": 4,
    
    # === 상세 정보 ===
    "selected_roles": ["Calculus_Linear_Algebra", ...],
    "role_probabilities": {...},
    "selected_blocks": ["MathLogic", ...],
    "block_probabilities": {...},
    "num_blocks": 2,
    
    # === Coverage & Uncertainty ===
    "coverage": {
        "block_coverage": 0.75,
        "role_coverage": 0.68,
        "block_threshold": 0.72,
        "role_threshold": 0.65
    },
    "uncertainty": {
        "block_uncertainty": 0.65,
        "role_uncertainty": 0.58
    },
    
    # === Debug Info ===
    "debug_info": {...}
}
```

---

## 🎯 핵심 하이퍼파라미터

### Stage-0
- `alpha = 0.5`: Question/Summary 믹싱 비율

### Stage-1
- `temperature_block = 0.1`: Sharp probability distribution
- `lambda_prior = 0.5`: Domain prior strength ⭐
- `rho_min = 0.40`: Minimum coverage
- `rho_max = 0.80`: Maximum coverage
- `tau = 0.5`: Uncertainty threshold
- `beta = 8.0`: Sigmoid steepness

### Stage-2
- `temperature_role = 0.1`: Sharp probability distribution
- `rho_min_role = 0.30`: Minimum coverage
- `rho_max_role = 0.75`: Maximum coverage
- `tau_role = 0.5`: Uncertainty threshold
- `beta_role = 8.0`: Sigmoid steepness

---

## 📈 성능 지표

### Routing Accuracy (50 MMLU samples, λ=0.5)
- **Block-level Accuracy**: 86% (43/50)
- **평균 블록 수**: 3.0개
- **평균 에이전트 수**: 4.1명
- **Block 불확실성**: 0.81

### Block별 성능
- MathLogic: 100% (10/10) 🏆
- CS_Eng_Physics: 90% (9/10) ✅
- Humanities: 90% (9/10) ✅
- Bio_Med: 80% (8/10) ⚠️
- Econ_Law_Social: 70% (7/10) ⚠️

---

## 🔑 핵심 철학

### 1. **Router는 "탐색 공간 축소기"**
- 최종 에이전트 선택이 아님
- Stage-2 (Dropout/Dedup)에서 추가 정제 가능
- 4.1명 → 3명으로 줄일 여유 제공

### 2. **Entropy는 문제 특성**
- 높은 entropy = 복잡한 문제 = 더 많은 협업 필요
- 낮은 entropy = 단순한 문제 = 적은 협업으로 충분

### 3. **LLM은 표현만, 판단은 안함**
- Stage-0: Domain hint 제공 (표현)
- Router: Embedding + Prior로 최종 결정 (판단)

### 4. **Cumulative Selection = 동적 K**
- 문제마다 필요한 에이전트 수가 다름
- Threshold 기반으로 자동 결정

---

## 📝 논문에서 강조할 점

1. **2-Stage Coarse-to-Fine 구조**
   - Stage-1: 의미 영역 결정
   - Stage-2: 세부 역할 선택

2. **Uncertainty-Aware Adaptive Routing**
   - Entropy를 제어 신호로 활용
   - 문제 복잡도에 따라 자동 조절

3. **Hybrid Scoring**
   - Embedding (semantic) + Prior (domain hint)
   - λ=0.5로 균형잡힌 기여

4. **NO Top-K Principle**
   - Cumulative probability mass selection
   - K는 출력, 입력 아님

5. **Soft Guidance Philosophy**
   - Prior는 보정 역할만
   - Embedding이 주도권 유지

---

**최종 버전**: 2026-01-14  
**Lambda**: 0.5 (Balanced Hybrid Scoring)  
**Status**: ✅ Production Ready
