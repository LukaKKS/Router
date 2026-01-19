"""
Coverage Threshold Ablation Study - Batch Runner
12개 조합을 4개 배치로 나눠서 실행
"""
from src.router import Router
import json
import time
import random
import sys

def run_batch(batch_num: int):
    """특정 배치 실행"""
    print("="*100)
    print(f"🔬 Coverage Threshold Ablation Study - Batch {batch_num}/4")
    print("="*100)
    
    # Load samples
    with open('outputs/mmlu_samples.json', 'r') as f:
        all_samples = json.load(f)
    
    # 20개 샘플링 (각 블록당 4개씩)
    random.seed(42)
    sampled = []
    for block in ['MathLogic', 'CS_Eng_Physics', 'Bio_Med', 'Econ_Law_Social', 'Humanities']:
        block_samples = [s for s in all_samples if s['block'] == block]
        sampled.extend(random.sample(block_samples, min(4, len(block_samples))))
    
    print(f"\n📊 Dataset: {len(sampled)} questions (블록당 4개씩)")
    
    # 모든 조합 정의
    rho_min_values = [0.20, 0.30, 0.40, 0.50]
    rho_max_values = [0.70, 0.80, 0.90]
    
    all_combinations = []
    for rho_min in rho_min_values:
        for rho_max in rho_max_values:
            all_combinations.append((rho_min, rho_max))
    
    # 배치 분할 (3개씩)
    batch_size = 3
    batches = []
    for i in range(0, len(all_combinations), batch_size):
        batches.append(all_combinations[i:i+batch_size])
    
    if batch_num < 1 or batch_num > len(batches):
        print(f"❌ 배치 번호는 1-{len(batches)} 사이여야 합니다.")
        return
    
    current_batch = batches[batch_num - 1]
    print(f"\n📦 배치 {batch_num}: {len(current_batch)}개 조합")
    for i, (rho_min, rho_max) in enumerate(current_batch, 1):
        print(f"   {i}. ρ_min={rho_min}, ρ_max={rho_max}")
    
    # Lambda는 0.5로 고정
    lambda_fixed = 0.5
    
    all_results = {}
    
    for idx, (rho_min, rho_max) in enumerate(current_batch, 1):
        print(f"\n{'='*100}")
        print(f"🧪 Testing (ρ_min={rho_min}, ρ_max={rho_max}) [{idx}/{len(current_batch)} in batch {batch_num}]")
        print(f"{'='*100}")
        
        # Router 초기화
        router = Router('config/router_config.yaml')
        router.stage1.lambda_prior = lambda_fixed
        
        # Coverage threshold 수정
        router.stage1.rho_min = rho_min
        router.stage1.rho_max = rho_max
        
        results = []
        correct_count = 0
        
        start_time = time.time()
        
        for i, sample in enumerate(sampled, 1):
            if i % 5 == 0:
                print(f"  Progress: {i}/{len(sampled)}")
            
            question = sample['question']
            expected_block = sample['block']
            
            try:
                result = router.route(question, use_llm_summary=True)
                
                # Extract metrics
                block_unc = result['uncertainty']['block_uncertainty']
                num_blocks = result['num_blocks']
                num_agents = result['num_agents']
                
                # Top block
                sorted_blocks = sorted(result['block_probabilities'].items(), key=lambda x: x[1], reverse=True)
                top_block = sorted_blocks[0][0]
                
                is_correct = (top_block == expected_block)
                if is_correct:
                    correct_count += 1
                
                results.append({
                    "expected_block": expected_block,
                    "top_block": top_block,
                    "is_correct": is_correct,
                    "block_uncertainty": block_unc,
                    "num_blocks": num_blocks,
                    "num_agents": num_agents
                })
                
            except Exception as e:
                print(f"  ⚠️  Error on question {i}: {e}")
                continue
        
        elapsed = time.time() - start_time
        
        # Summary
        avg_unc = sum(r['block_uncertainty'] for r in results) / len(results) if results else 0
        avg_blocks = sum(r['num_blocks'] for r in results) / len(results) if results else 0
        avg_agents = sum(r['num_agents'] for r in results) / len(results) if results else 0
        accuracy = correct_count / len(results) * 100 if results else 0
        
        print(f"\n  ✅ 완료: {len(results)}개")
        print(f"  정확도: {accuracy:.1f}% ({correct_count}/{len(results)})")
        print(f"  평균 블록: {avg_blocks:.1f}개")
        print(f"  평균 에이전트: {avg_agents:.1f}명")
        print(f"  소요 시간: {elapsed/60:.1f}분")
        
        all_results[f"rho_min_{rho_min}_rho_max_{rho_max}"] = {
            "rho_min": rho_min,
            "rho_max": rho_max,
            "results": results,
            "summary": {
                "accuracy": accuracy,
                "correct_count": correct_count,
                "total": len(results),
                "avg_uncertainty": avg_unc,
                "avg_blocks": avg_blocks,
                "avg_agents": avg_agents,
                "elapsed_time": elapsed
            }
        }
    
    # 배치 결과 저장
    batch_file = f'outputs/coverage_batch_{batch_num}.json'
    with open(batch_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"\n💾 배치 {batch_num} 결과 저장: {batch_file}")
    print(f"✅ 배치 {batch_num} 완료!")
    
    return all_results

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("사용법: python run_coverage_batch.py <batch_num>")
        print("예: python run_coverage_batch.py 1")
        sys.exit(1)
    
    batch_num = int(sys.argv[1])
    run_batch(batch_num)
