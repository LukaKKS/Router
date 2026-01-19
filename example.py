"""
Simple example script for Router usage
"""

import sys
from src.router import Router


def main():
    print("\n" + "="*80)
    print("Router Example - Quick Start")
    print("="*80)
    
    # Initialize router
    print("\n📦 Initializing Router...")
    router = Router(config_path="config/router_config.yaml")
    print("✅ Router initialized!\n")
    
    # Example questions
    examples = [
        {
            "question": "What is the derivative of x^2 + 3x + 5?",
            "description": "Mathematics problem"
        },
        {
            "question": "Explain how photosynthesis works in plant cells.",
            "description": "Biology question"
        },
        {
            "question": "Write a Python function to sort a list using quicksort algorithm.",
            "description": "Programming task"
        },
        {
            "question": "What were the economic and political causes of the French Revolution?",
            "description": "History question (potentially cross-domain)"
        },
        {
            "question": "Analyze the ethical implications of AI in healthcare from both medical and philosophical perspectives.",
            "description": "Cross-domain question"
        }
    ]
    
    # Process each example
    for i, example in enumerate(examples, 1):
        print("="*80)
        print(f"Example {i}/{len(examples)}: {example['description']}")
        print("="*80)
        print(f"Question: {example['question']}\n")
        
        # Route the question
        # Note: Set use_llm_summary=True to use real OpenAI API (requires API key)
        use_llm = True  # Change to False to skip LLM for faster routing
        
        result = router.route(
            example['question'],
            use_llm_summary=use_llm,
            debug_id=f"example_{i}"
        )
        
        # Display results
        print(f"\n{'─'*80}")
        print("📊 Routing Results (Cumulative Coverage-Based Selection):")
        print(f"{'─'*80}")
        
        # Stage-1 info (Block level)
        block_uncertainty = result['uncertainty']['block_uncertainty']
        block_threshold = result['coverage']['block_threshold']
        block_coverage = result['coverage']['block_coverage']
        
        # Stage-2 info (Role level)
        role_uncertainty = result['uncertainty']['role_uncertainty']
        role_threshold = result['coverage']['role_threshold']
        role_coverage = result['coverage']['role_coverage']
        
        print(f"\n🎯 Stage-1: Block Selection")
        print(f"  • Block Uncertainty (ũ_B): {block_uncertainty:.4f}")
        print(f"  • Adaptive Coverage Threshold (ρ_B): {block_threshold:.4f}")
        print(f"  • Actual Coverage: {block_coverage:.4f}")
        
        if block_uncertainty < 0.3:
            print(f"  • Interpretation: Low uncertainty → Single-domain problem")
        elif block_uncertainty > 0.7:
            print(f"  • Interpretation: High uncertainty → Cross-domain problem")
        else:
            print(f"  • Interpretation: Moderate uncertainty")
        
        print(f"\n🎯 Stage-2: Role Selection")
        print(f"  • Role Uncertainty (ũ): {role_uncertainty:.4f}")
        print(f"  • Adaptive Coverage Threshold (ρ): {role_threshold:.4f}")
        print(f"  • Actual Coverage: {role_coverage:.4f}")
        
        if role_uncertainty < 0.3:
            print(f"  • Interpretation: Low uncertainty → Fewer agents needed")
        elif role_uncertainty > 0.7:
            print(f"  • Interpretation: High uncertainty → More agents needed")
        else:
            print(f"  • Interpretation: Moderate uncertainty")
        
        # Block selection with probabilities
        print(f"\n📦 Selected Blocks ({result['num_blocks']} blocks):")
        for block_id, prob in result['block_probabilities'].items():
            print(f"  • {block_id:20s} → p_B = {prob:.4f}")
        
        # Role selection with probabilities (top 5 + count)
        print(f"\n👥 Selected Agents (A_0): {result['num_agents']} agents")
        print(f"  Top 5 agents by relevance:")
        sorted_roles = sorted(result['role_probabilities'].items(), key=lambda x: x[1], reverse=True)
        for i, (role_id, prob) in enumerate(sorted_roles[:5], 1):
            print(f"    {i}. {role_id:20s} → p_r = {prob:.4f}")
        if result['num_agents'] > 5:
            print(f"    ... and {result['num_agents'] - 5} more agents")
        
        print(f"\n  💡 Key insight: Each p_r represents the agent's relevance/contribution weight")
        
        print(f"\n{'─'*80}\n")
    
    print("="*80)
    print("✅ All examples completed!")
    print("="*80)
    
    # Show debug file locations
    print(f"\n💾 Debug files saved to: {router.debug_dir}/")
    print("   View detailed results in JSON files.")
    
    print("\n" + "="*80)
    print("Tips:")
    print("  • Set use_llm_summary=True to use LLM-generated summaries")
    print("  • Adjust hyperparameters in config/router_config.yaml")
    print("  • Check outputs/router_debug/ for detailed logs")
    print("="*80 + "\n")


if __name__ == "__main__":
    main()
