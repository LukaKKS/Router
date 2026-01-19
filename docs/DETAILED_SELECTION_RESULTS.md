# 상세 선택 결과 분석

## Test 1: "Calculate the integral of x^2 from 0 to 1" (수학 문제)

### 🔹 Baseline (λ=0, Prior 없음)

#### Block 후보 및 선택 (전체 5개 블록 중)
| 순위 | Block | 확률 | 선택 여부 | 비고 |
|------|-------|------|-----------|------|
| 1 | Humanities | 0.2721 | ✅ | 가장 높음 (잘못된 우선순위!) |
| 2 | MathLogic | 0.2558 | ✅ | 2위 (본래 1위여야 함) |
| 3 | Econ_Law_Social | 0.1721 | ✅ | 3위 |
| 4 | CS_Eng_Physics | 0.1581 | ✅ | 4위 |
| 5 | Bio_Med | ~0.14 | ❌ | 선택 안됨 |

**문제점**: 
- 수학 문제인데 Humanities가 1위! ❌
- MathLogic이 2위로 밀림 ❌
- 확률 차이가 너무 작음 (0.27 vs 0.26) → 높은 불확실성 (0.98)

#### Agent 후보 및 선택
**후보 (16명)**: 선택된 4개 블록에서 나온 모든 역할
- MathLogic (4): Abstract_Algebra, Discrete_Math_Combinatorics, **Calculus_Linear_Algebra** ✅, **Probability_Statistics** ✅
- CS_Eng_Physics (4): **Algorithms_Theory** ✅, **Systems_Architecture** ✅, **Security** ✅, **Machine_Learning** ✅
- Econ_Law_Social (5): Micro_Macro_Economics, **Econometrics** ✅, Business_Accounting_Ethics, **Law_Jurisprudence** ✅, International_Law_Policy
- Humanities (3): **Psychology_Cognitive_Science** ✅, Sociology_Philosophy_Ethics, History_Religion_Geography

**선택된 에이전트 (9명)**:
1. Calculus_Linear_Algebra ✅ (적합)
2. Probability_Statistics ✅ (적합)
3. Security ❌ (왜?)
4. Algorithms_Theory ⚠️ (경계)
5. Machine_Learning ❌ (부적합)
6. Econometrics ❌ (부적합)
7. Psychology_Cognitive_Science ❌ (부적합)
8. Law_Jurisprudence ❌ (부적합)
9. Systems_Architecture ❌ (부적합)

→ **9명 중 2명만 적합**, 7명은 불필요!

---

### 🔹 With Prior (λ=0.3)

#### Block 후보 및 선택 (전체 5개 블록 중)
| 순위 | Block | Raw Score | Prior | Final Score | 확률 | 선택 여부 |
|------|-------|-----------|-------|-------------|------|-----------|
| 1 | **MathLogic** | 0.2010 | +0.09 | 0.2910 | **0.4923** | ✅ |
| 2 | Humanities | ~0.19 | 0 | ~0.19 | 0.2445 | ✅ |
| 3 | CS_Eng_Physics | ~0.15 | 0 | ~0.15 | 0.1346 | ✅ |
| 4 | Econ_Law_Social | - | 0 | - | ~0.08 | ❌ |
| 5 | Bio_Med | - | 0 | - | ~0.05 | ❌ |

**개선 사항**:
- MathLogic이 **1위로 상승!** ✅
- 확률이 0.49로 **압도적** (2위 0.24의 2배) ✅
- 불확실성 0.98 → **0.79** (19% 감소) ✅

#### Agent 후보 및 선택
**후보 (12명)**: 선택된 3개 블록에서 나온 역할
- MathLogic (4): Abstract_Algebra, Discrete_Math_Combinatorics, **Calculus_Linear_Algebra** ✅, **Probability_Statistics** ✅
- CS_Eng_Physics (4): **Algorithms_Theory** ✅, Systems_Architecture, Security, Machine_Learning
- Humanities (3): **Psychology_Cognitive_Science** ✅, **Sociology_Philosophy_Ethics** ✅, History_Religion_Geography

**선택된 에이전트 (5명)**:
1. Calculus_Linear_Algebra ✅ (적합!)
2. Probability_Statistics ✅ (적합!)
3. Algorithms_Theory ⚠️ (경계)
4. Psychology_Cognitive_Science ❌ (왜?)
5. Sociology_Philosophy_Ethics ❌ (왜?)

→ **5명 중 2명 확실히 적합**, 9명 → 5명으로 44% 감소!

---

## Test 2: "Explain the process of mitosis in cells" (생물 문제)

### 🔹 Baseline (λ=0, Prior 없음)

#### Block 후보 및 선택 (전체 5개 블록 중)
| 순위 | Block | 확률 | 선택 여부 | 비고 |
|------|-------|------|-----------|------|
| 1 | Bio_Med | 0.4694 | ✅ | 1위 (올바름) ✅ |
| 2 | CS_Eng_Physics | 0.1706 | ✅ | 2위 |
| 3 | Humanities | 0.1441 | ✅ | 3위 |
| 4 | Econ_Law_Social | ~0.12 | ❌ | |
| 5 | MathLogic | ~0.10 | ❌ | |

**특징**:
- Bio_Med가 1위는 맞지만 **압도적이지 않음** (0.47)
- 2,3위와 차이가 작음 → 불확실성 0.88

#### Agent 후보 및 선택
**후보 (11명)**: 선택된 3개 블록에서
- Bio_Med (4): Clinical_Medicine, **Anatomy_Physiology** ✅, **Genetics_Molecular_Biology** ✅, **Virology_Microbiology** ✅
- CS_Eng_Physics (4): Algorithms_Theory, Systems_Architecture, Security, Machine_Learning
- Humanities (3): Psychology_Cognitive_Science, Sociology_Philosophy_Ethics, History_Religion_Geography

**선택된 에이전트 (3명)**:
1. Genetics_Molecular_Biology ✅ (완벽!)
2. Virology_Microbiology ⚠️ (세포 분열과 관련은 적음)
3. Anatomy_Physiology ✅ (적합)

→ **3명 중 2명 적합**, 나쁘지 않음!

---

### 🔹 With Prior (λ=0.3)

#### Block 후보 및 선택 (전체 5개 블록 중)
| 순위 | Block | Raw Score | Prior | Final Score | 확률 | 선택 여부 |
|------|-------|-----------|-------|-------------|------|-----------|
| 1 | **Bio_Med** | 0.2736 | +0.09 | 0.3636 | **0.6807** | ✅ |
| 2 | CS_Eng_Physics | ~0.10 | 0 | ~0.10 | 0.1048 | ✅ |
| 3 | Humanities | ~0.08 | 0 | ~0.08 | ~0.08 | ❌ |
| 4 | MathLogic | - | 0 | - | ~0.07 | ❌ |
| 5 | Econ_Law_Social | - | 0 | - | ~0.05 | ❌ |

**개선 사항**:
- Bio_Med 확률 0.47 → **0.68** (45% 증가!) ✅
- **압도적인 1위** (2위 0.10의 6.5배) ✅
- 불확실성 0.88 → **0.66** (25% 감소) ✅
- Humanities 블록 제거됨 ✅

#### Agent 후보 및 선택
**후보 (8명)**: 선택된 2개 블록에서
- Bio_Med (4): Clinical_Medicine, **Anatomy_Physiology** ✅, **Genetics_Molecular_Biology** ✅, Virology_Microbiology
- CS_Eng_Physics (4): Algorithms_Theory, Systems_Architecture, Security, Machine_Learning

**선택된 에이전트 (2명)**:
1. Genetics_Molecular_Biology ✅ (완벽!)
2. Anatomy_Physiology ✅ (완벽!)

→ **2명 모두 적합!** 100% 정확도! ✅

---

## 📊 종합 비교

### Block 선택 개선

| 문제 | Baseline | With Prior | 개선 사항 |
|------|----------|------------|-----------|
| 수학 | 4개 블록 선택<br>MathLogic이 2위 ❌ | 3개 블록 선택<br>**MathLogic이 1위** ✅ | -25% 블록<br>우선순위 수정 |
| 생물 | 3개 블록 선택<br>Bio_Med 0.47 (약함) | 2개 블록 선택<br>**Bio_Med 0.68 (강함)** ✅ | -33% 블록<br>지배력 강화 |

### Agent 선택 개선

| 문제 | Baseline | With Prior | 개선 사항 |
|------|----------|------------|-----------|
| 수학 | 9명 선택<br>적합: 2/9 (22%) | 5명 선택<br>적합: 2/5 (40%) | -44% 에이전트<br>정확도 +18%p |
| 생물 | 3명 선택<br>적합: 2/3 (67%) | 2명 선택<br>적합: 2/2 (100%) | -33% 에이전트<br>**100% 정확도!** |

---

## 🎯 핵심 인사이트

### 1. **Prior가 우선순위를 바로잡음**
- 수학 문제: Humanities(1위) → **MathLogic(1위)** ✅
- Prior 없이는 embedding만으로 구별 불가능

### 2. **불확실성 감소 → 선택 축소**
- 불확실성 ↓ → Coverage threshold ↓ → 더 적은 블록/에이전트
- 평균 29% 블록 감소, 39% 에이전트 감소

### 3. **정확도 향상**
- 생물 문제: **100% 정확도** 달성
- 수학 문제: 불필요한 에이전트 7개 → 3개로 감소

### 4. **Soft Bias의 힘**
- λ=0.3은 과하지 않음 (raw score의 30% boost)
- Cosine similarity가 여전히 주도
- Prior는 "경계에 있는 케이스"를 결정하는 역할
