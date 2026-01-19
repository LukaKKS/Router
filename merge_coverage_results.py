"""
Coverage Threshold Ablation Study - Results Merger
모든 배치 결과를 합쳐서 최종 분석
"""
import json
import os

def merge_results():
    """모든 배치 결과를 합치고 최종 분석"""
    print("="*100)
    print("🔗 Coverage Threshold Ablation Study - Results Merger")
    print("="*100)
    
    # 배치 파일 찾기
    batch_files = []
    for i in range(1, 5):
        batch_file = f'outputs/coverage_batch_{i}.json'
        if os.path.exists(batch_file):
            batch_files.append(batch_file)
            print(f"✅ 발견: {batch_file}")
        else:
            print(f"⚠️  없음: {batch_file}")
    
    if not batch_files:
        print("\n❌ 배치 결과 파일이 없습니다!")
        return
    
    # 모든 결과 합치기
    all_results = {}
    for batch_file in batch_files:
        with open(batch_file, 'r') as f:
            batch_data = json.load(f)
            all_results.update(batch_data)
            print(f"  📦 {batch_file}: {len(batch_data)}개 조합 추가")
    
    print(f"\n📊 총 {len(all_results)}개 조합 수집됨")
    
    # 최종 결과 저장
    final_file = 'outputs/coverage_threshold_ablation.json'
    with open(final_file, 'w') as f:
        json.dump(all_results, f, indent=2)
    
    print(f"💾 최종 결과 저장: {final_file}")
    
    # 최종 분석
    print(f"\n\n{'='*100}")
    print("📊 최종 종합 결과 (정확도 기준 정렬)")
    print(f"{'='*100}")
    
    # Sort by accuracy (then by efficiency)
    sorted_results = sorted(
        all_results.items(),
        key=lambda x: (x[1]['summary']['accuracy'], -x[1]['summary']['avg_agents']),
        reverse=True
    )
    
    print(f"\n{'ρ_min':>8} | {'ρ_max':>8} | {'정확도':>8} | {'블록':>8} | {'에이전트':>10} | {'평가':>10}")
    print("-" * 75)
    
    for key, data in sorted_results:
        s = data['summary']
        rho_min = data['rho_min']
        rho_max = data['rho_max']
        
        # 평가
        evaluation = ""
        if s['accuracy'] >= 85:
            if s['avg_agents'] >= 3 and s['avg_agents'] <= 5:
                evaluation = "🏆 최적"
            else:
                evaluation = "✅ 좋음"
        elif s['accuracy'] >= 80:
            evaluation = "⚠️ 보통"
        else:
            evaluation = "❌ 낮음"
        
        print(f"{rho_min:>8.2f} | {rho_max:>8.2f} | {s['accuracy']:>7.1f}% | {s['avg_blocks']:>7.1f} | {s['avg_agents']:>9.1f} | {evaluation:>10}")
    
    # Find optimal
    if sorted_results:
        best = sorted_results[0][1]
        print(f"\n🏆 최고 정확도: (ρ_min={best['rho_min']}, ρ_max={best['rho_max']})")
        print(f"   Accuracy: {best['summary']['accuracy']:.1f}%")
        print(f"   Blocks: {best['summary']['avg_blocks']:.1f}, Agents: {best['summary']['avg_agents']:.1f}")
    
    print(f"\n{'='*100}")
    print("✅ 결과 합치기 완료!")
    print(f"{'='*100}")

if __name__ == "__main__":
    merge_results()
