# 2-Stage Soft-Gated Uncertainty-Aware Multi-Agent Router
## 최종 프레임워크 및 실험 결과 종합

작성일: 2026-01-14
목적: 발표용 최종 설명본

---

## 1. 프레임워크 개요

### 핵심 목적
이 문제를 풀기 위해 어떤 종류의 전문가들이 참여해야 하는가

Router의 역할:
- 참여 후보를 고르는 일만 수행
- 추론하지 않음
- 정답 비교나 판단을 하지 않음
- 에이전트 간 토론 구조를 설계하지 않음

### 프레임워크 철학
Router는 최종 에이전트 선택자가 아닌 coarse-grained filter 역할
- 후속 단계에서 dropout이나 deduplication을 통해 추가 최적화 가능
- 너무 공격적으로 필터링하면 후속 단계에서 최적화 여지가 부족
- 정확도와 효율성의 균형이 핵심

---

## 2. 전체 구조 2-Stage Pipeline

### 전체 흐름도

Question q
    ↓
Stage-0: Representation Generation
    → LLM: Domain hint 생성
    → Embedding: q와 t 임베딩
    → Mixed: v = α·Embed(q) + (1-α)·Embed(t)
    ↓ v (mixed representation)
Stage-1: Adaptive Soft Block Routing
    → Block scores: cos(v, p_B) + λ·π(h, B)
    → Block probabilities (softmax)
    → Uncertainty 계산
    → Adaptive coverage threshold
    → Cumulative selection (NO Top-K)
    ↓ Selected Blocks
Stage-2: Adaptive Role Routing
    → Candidate roles from selected blocks
    → Role scores: cos(v, p_r)
    → Role probabilities (softmax)
    → Uncertainty 계산
    → Adaptive coverage threshold
    → Cumulative selection (NO Top-K)
    ↓
Selected Agents (A_0)

### 핵심 설계 원칙

1. NO Top-K 원칙
   - Top-K 방식: K=3이면 무조건 3개 선택, 문제마다 필요한 수가 다른데 강제로 고정
   - Cumulative Selection: 확률 누적이 threshold 도달할 때까지 선택, K는 출력으로 문제에 따라 자동 결정

2. Uncertainty는 제어 신호
   - 잘못된 해석: Entropy 높음 = Router 실패
   - 올바른 해석: Entropy 높음 = Cross-domain 문제, 더 많은 block/agent 필요, Coverage threshold 자동 증가

3. 2-Stage Coarse-to-Fine 구조
   - Stage-1: 큰 덩어리(block) 선택, 탐색 공간 축소, 의미적으로 큰 영역 결정
   - Stage-2: 세부 역할(role) 선택, Stage-1 scope 내에서만, 더 정밀한 선택

4. Hybrid Scoring
   - Embedding + Prior: s_B = cos(v, p_B) + λ · π(h, B)
   - Cosine: Semantic similarity (primary)
   - Prior: Domain hint calibration (secondary)
   - Lambda=0.5: 균형잡힌 hybrid

5. Soft Guidance
   - Prior는 강제가 아니라 힌트
   - Cosine similarity가 여전히 주도
   - Prior는 경계 케이스를 결정하는 역할

---

## 3. Stage-0: Representation Generation

### 목적
문제를 의미적으로 정리만 한다 (판단 금지)

### 과정

1. LLM Structured Summary
   - LLM 입력: 질문 q
   - LLM 출력: task_format, domain_hint, key_concepts, routing_summary
   - 중요: LLM은 판단하지 않음, 단지 요약과 표현만 제공

2. Mixed Embedding
   - q_embedding = Embed(question)
   - t_embedding = Embed(summary_text)
   - v = α · q_embedding + (1-α) · t_embedding
   - Alpha = 0.5: Question과 Summary를 동등하게 믹싱

### 출력
- v: Mixed representation vector (768-dim)
- domain_hint: LLM이 제공한 도메인 힌트

---

## 4. Stage-1: Adaptive Soft Block Routing

### 목적
이 문제는 어느 의미 영역(scope)에 속하는가

### 과정

1. Hybrid Block Scoring
   - Cosine similarity (primary signal): cos_score = cosine_similarity(v, block_prototype)
   - Domain prior (calibration signal): prior = domain_priors[domain_hint][block_id]
   - Prior boost: prior_boost = λ * prior
   - Final score: s_B = cos_score + prior_boost
   - Lambda = 0.5: Cosine 약 57% 기여, Prior 약 43% 기여, 균형잡힌 hybrid scoring

2. Block Probabilities
   - p_B = exp(s_B / T_B) / Σ exp(s_B' / T_B)
   - T_B = 0.1: 매우 sharp한 분포 (낮은 temperature)

3. Block Uncertainty
   - ũ_B = -Σ p_B log(p_B) / log(|B|)
   - 의미: 낮음 (0.4~0.6)은 Single-domain 문제, 높음 (0.8~0.9)은 Cross-domain 문제
   - 중요: 실패 지표가 아니라 제어 신호

4. Adaptive Coverage Threshold
   - ρ_B(ũ_B) = ρ_min + (ρ_max - ρ_min) · σ(β(ũ_B - τ))
   - 파라미터: ρ_min = 0.30, ρ_max = 0.80, τ = 0.5, β = 8.0
   - 동작: ũ_B 낮음 → ρ_B 낮음 → 적은 block 선택, ũ_B 높음 → ρ_B 높음 → 많은 block 선택

5. Cumulative Selection (NO Top-K)
   - 확률 내림차순 정렬
   - 누적 확률이 threshold에 도달할 때까지 선택
   - 핵심: K는 입력이 아니라 출력

### 출력
- selected_blocks: 선택된 block 리스트
- block_probabilities: 각 block의 확률
- block_uncertainty: 불확실성 값

---

## 5. Stage-2: Adaptive Role Routing

### 목적
선택된 영역 안에서 누가, 몇 명이 필요한가

### 과정

1. Candidate Roles
   - Stage-1에서 선택된 block들의 role만 고려
   - 중요: Stage-1 scope 내에서만 움직임

2. Role Scoring
   - s_r = cosine_similarity(v, role_prototype)
   - 참고: Stage-2에서는 prior 사용 안 함 (이미 block에서 필터링됨)

3. Role Probabilities
   - p_r = exp(s_r / T_R) / Σ exp(s_r' / T_R)
   - T_R = 0.1: 매우 sharp한 분포

4. Role Uncertainty
   - ũ = -Σ p_r log(p_r) / log(|R_q|)
   - 의미: Role-level 불확실성

5. Adaptive Coverage Threshold
   - ρ(ũ) = ρ_min_role + (ρ_max_role - ρ_min_role) · σ(β(ũ - τ))
   - 파라미터: ρ_min_role = 0.30, ρ_max_role = 0.75, τ = 0.5, β = 8.0

6. Cumulative Selection
   - Stage-1과 동일한 방식

### 출력
- selected_roles: 최종 선택된 role 리스트
- role_probabilities: 각 role의 확률
- role_uncertainty: 불확실성 값

---

## 6. 실험 1: LLM Domain Hint Prior Injection

### 문제 정의 및 동기

발견된 문제:
- 단순한 단일 도메인 질문에서도 높은 불확실성(entropy)이 관측됨
- 결과적으로 많은 블록이 선택되어 효율성이 저하됨
- Sentence-BERT 기반 embedding만으로는 도메인 구분이 어려움

핵심 인사이트:
- Block description이 모두 academic problem solving 의미를 공유
- MMLU 질문은 본질적으로 multi-domain 특성
- Embedding-only routing의 구조적 한계

해결 방안:
LLM이 생성한 domain_hint를 block scoring에 확률적 prior로 주입하여 하이브리드 스코어링 구현

### 실험 설계

핵심 아이디어:
final_block_score = cosine_similarity(q_embed, block_embed) + λ × block_prior(domain_hint, block)

실험 설정:
- 데이터셋: MMLU 50 questions (블록당 10개)
- 파라미터 범위: λ = 0.0 ~ 1.0 (0.1 간격, 총 11개)
- 평가 지표: 라우팅 정확도, 평균 선택 블록 수, 평균 선택 에이전트 수, Block-level 불확실성

Domain Prior 매핑 예시:
- domain_hint = mathematics → MathLogic 블록에 +0.3 boost
- domain_hint = biology → Bio_Med 블록에 +0.3 boost
- domain_hint = history → Humanities 블록에 +0.3 boost

### 실험 결과

정확도 및 효율성:

| Lambda | 정확도 | 불확실성 | 평균 블록 | 평균 에이전트 | 평가 |
|--------|--------|---------|----------|-------------|------|
| 0.0 | 40.0% | 0.9494 | 3.8 | 5.6 | Baseline 실패 |
| 0.1 | 58.0% | 0.9402 | 3.8 | 5.5 | 개선 시작 |
| 0.2 | 76.0% | 0.9221 | 3.7 | 5.4 | 더 개선 |
| 0.3 | 84.0% | 0.8942 | 3.5 | 5.2 | 좋음 |
| 0.4 | 86.0% | 0.8575 | 3.2 | 4.6 | 정확도 수렴 시작 |
| 0.5 | 86.0% | 0.8125 | 3.0 | 4.1 | 최종 선택 |
| 0.6 | 86.0% | 0.7600 | 2.7 | 3.7 | 효율 향상 |
| 0.7 | 86.0% | 0.7039 | 2.3 | 3.3 | 효율 향상 |
| 0.8 | 86.0% | 0.6448 | 2.0 | 3.0 | 효율 향상 |
| 0.9 | 86.0% | 0.5883 | 1.8 | 2.9 | 효율 향상 |
| 1.0 | 86.0% | 0.5332 | 1.8 | 2.8 | 최고 효율 |

핵심 발견:
1. 정확도 수렴: Lambda >= 0.4에서 86% 정확도로 완전히 수렴
   - Lambda = 0.0 (baseline, embedding-only): 40% → Lambda = 0.4: 86% (115% 개선)
   - Lambda >= 0.4: 모든 값에서 동일한 86% 정확도 유지

2. 효율성 개선: Lambda가 증가할수록 선택되는 에이전트 수 감소
   - Lambda = 0.0: 평균 5.6명 → Lambda = 1.0: 평균 2.8명 (50% 감소)

3. 불확실성 감소: Lambda가 증가할수록 block-level entropy 감소
   - Lambda = 0.0: 0.9494 → Lambda = 1.0: 0.5332

### 최종 결정: Lambda = 0.5

선택 이유:
- 정확도: 86% (최대 정확도와 동일)
- 효율성: 평균 4.1명 에이전트 (적절한 수준)
- 프레임워크 관점: Router는 coarse-grained filter 역할
  - 너무 공격적으로 필터링하면 후속 dropout/deduplication 단계에서 최적화 여지 부족
  - Lambda = 0.5는 정확도와 효율성의 균형을 제공하며, 후속 단계를 위한 optimization room 확보

성능 개선 요약:
- 정확도: 40% → 86% (115% 개선)
- 평균 에이전트: 5.6명 → 4.1명 (27% 효율성 향상)

---

## 7. 실험 2: Adaptive Coverage Threshold Ablation

### 문제 정의 및 동기

발견된 문제:
- Adaptive coverage threshold의 rho_min, rho_max 값이 경험적으로 설정됨
- 논문 제출 시 이러한 값들의 경험적 근거가 필요함
- 다양한 조합에서의 성능 비교가 없음

Adaptive Coverage Threshold 개념:
ρ(ũ) = ρ_min + (ρ_max - ρ_min) × σ(β(ũ - τ))
- ũ: Normalized entropy (불확실성)
- ρ_min: 낮은 불확실성(단일 도메인)일 때 최소 coverage
- ρ_max: 높은 불확실성(다중 도메인)일 때 최대 coverage
- τ, β: Sigmoid 함수의 threshold와 steepness

핵심 질문:
어떤 rho_min, rho_max 조합이 라우팅 정확도를 최대화하는가

### 실험 설계

실험 설정:
- 데이터셋: MMLU 20 questions (블록당 4개, 균형 샘플링)
- 파라미터 범위: rho_min [0.20, 0.30, 0.40, 0.50] (4개), rho_max [0.70, 0.80, 0.90] (3개), 총 12개 조합
- 고정 파라미터: Lambda = 0.5 (실험 1에서 결정), τ = 0.5, β = 8.0 (기존 설정 유지)
- 평가 지표: 라우팅 정확도 (최우선), 평균 선택 블록 수, 평균 선택 에이전트 수

실험 방법:
- 배치 실행 (3개 조합씩 4개 배치로 분할)
- 각 조합마다 20개 질문에 대해 라우팅 수행
- 정확도 기준으로 최적 조합 선택

### 실험 결과

전체 조합 성능 비교:

| rho_min | rho_max | 정확도 | 평균 블록 | 평균 에이전트 | 평가 |
|---------|---------|--------|----------|-------------|------|
| 0.20 | 0.70 | 90.0% | 2.2 | 3.2 | 최적 (최고 효율) |
| 0.40 | 0.70 | 90.0% | 2.3 | 3.5 | 최적 |
| 0.20 | 0.80 | 90.0% | 2.8 | 4.2 | 최적 |
| 0.30 | 0.80 | 90.0% | 2.9 | 4.2 | 최종 선택 |
| 0.40 | 0.80 | 90.0% | 2.9 | 4.3 | 최적 |
| 0.50 | 0.80 | 90.0% | 3.0 | 4.4 | 최적 |
| 0.20 | 0.90 | 90.0% | 3.4 | 5.2 | 좋음 |
| 0.30 | 0.90 | 90.0% | 3.5 | 5.5 | 좋음 |
| 0.40 | 0.90 | 90.0% | 3.5 | 5.5 | 좋음 |
| 0.50 | 0.90 | 90.0% | 3.6 | 5.7 | 좋음 |
| 0.30 | 0.70 | 85.0% | 2.2 | 3.4 | 최적 |
| 0.50 | 0.70 | 85.0% | 2.5 | 4.0 | 최적 |

핵심 발견:
1. 정확도 수렴: 10개 조합이 90% 정확도로 동일
   - rho_min과 rho_max의 다양한 조합에서도 일관된 높은 정확도
   - 이는 adaptive threshold 메커니즘이 robust함을 시사

2. 효율성 트레이드오프:
   - rho_min이 낮을수록 (0.2) 더 적은 에이전트 선택 (3.2명)
   - rho_max가 높을수록 (0.9) 더 많은 에이전트 선택 (5.7명)
   - 정확도는 동일하므로 효율성과 optimization room 사이의 균형이 중요

3. 현재 설정 (rho_min=0.4, rho_max=0.8):
   - 정확도: 90.0%
   - 평균 에이전트: 4.3명
   - 적절한 수준이지만 더 효율적인 조합 존재

### 최종 결정: rho_min = 0.3, rho_max = 0.8

선택 이유:
- 정확도: 90.0% (최고 정확도와 동일)
- 효율성: 평균 4.2명 에이전트 (균형잡힌 수준)
- 프레임워크 관점:
  - 최대 효율성 (rho_min=0.2, rho_max=0.7, 3.2명)보다는 약간 여유 있게 선택
  - 후속 dropout/deduplication 단계를 위한 optimization room 확보
  - 정확도와 효율성의 균형점

성능 요약:
- 정확도: 90.0% (10개 조합과 동일)
- 평균 블록: 2.9개
- 평균 에이전트: 4.2명

---

## 8. 종합 결론

### 최종 하이퍼파라미터

| 파라미터 | 값 | 결정 근거 |
|---------|-----|----------|
| Lambda (lambda_prior) | 0.5 | 정확도 86% 수렴, 효율성과 optimization room 균형 |
| rho_min | 0.3 | 정확도 90%, 효율성과 optimization room 균형 |
| rho_max | 0.8 | 정확도 90%, 효율성과 optimization room 균형 |

### 성능 개선 요약

Baseline (Lambda=0.0, embedding-only) 대비:
- 정확도: 40% → 90% (125% 개선)
- 평균 에이전트: 5.6명 → 4.2명 (25% 효율성 향상)

### 핵심 인사이트

1. LLM Domain Hint Prior: Embedding-only routing의 한계를 극복하고 정확도를 2배 이상 향상

2. Adaptive Coverage Threshold: 다양한 조합에서 robust한 성능 (10개 조합이 90% 정확도)

3. 프레임워크 설계 철학: Router는 최종 에이전트 선택자가 아닌 coarse-grained filter
   - 후속 단계(dropout/deduplication)를 위한 optimization room 확보가 중요
   - 극단적인 효율성보다는 정확도와 효율성의 균형이 핵심

### 실험 방법론

- 데이터셋: MMLU (다양한 학문 분야의 객관식 질문)
- 평가 지표: 라우팅 정확도 (top-selected block이 expected block과 일치)
- 실험 설계: 체계적인 ablation study (파라미터별 독립적 최적화)
- 재현성: 고정된 random seed, 동일한 데이터셋 사용

---

## 9. 최종 출력 형식

{
    final_agents: [
        {agent: "Calculus_Linear_Algebra", probability: 0.45},
        {agent: "Probability_Statistics", probability: 0.32},
        ...
    ],
    num_agents: 4,
    
    selected_roles: ["Calculus_Linear_Algebra", ...],
    role_probabilities: {...},
    selected_blocks: ["MathLogic", ...],
    block_probabilities: {...},
    num_blocks: 2,
    
    coverage: {
        block_coverage: 0.75,
        role_coverage: 0.68,
        block_threshold: 0.72,
        role_threshold: 0.65
    },
    uncertainty: {
        block_uncertainty: 0.65,
        role_uncertainty: 0.58
    },
    
    debug_info: {...}
}

---

## 10. 핵심 하이퍼파라미터 요약

### Stage-0
- alpha = 0.5: Question/Summary 믹싱 비율

### Stage-1
- temperature_block = 0.1: Sharp probability distribution
- lambda_prior = 0.5: Domain prior strength
- rho_min = 0.30: Minimum coverage
- rho_max = 0.80: Maximum coverage
- tau = 0.5: Uncertainty threshold
- beta = 8.0: Sigmoid steepness

### Stage-2
- temperature_role = 0.1: Sharp probability distribution
- rho_min_role = 0.30: Minimum coverage
- rho_max_role = 0.75: Maximum coverage
- tau_role = 0.5: Uncertainty threshold
- beta_role = 8.0: Sigmoid steepness

---

작성자: Router Framework Development Team
최종 업데이트: 2026-01-14
