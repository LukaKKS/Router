"""
Test script for Router
"""

import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.router import Router


def test_basic_routing():
    """Test basic routing functionality"""
    
    print("\n" + "="*80)
    print("Testing Router - Basic Routing")
    print("="*80)
    
    # Initialize router
    config_path = "config/router_config.yaml"
    router = Router(config_path)
    
    # Test questions
    test_questions = [
        "What is the derivative of x^2 + 3x + 5?",
        "Explain the process of photosynthesis in plants.",
        "What were the main causes of World War I?",
        "Write a Python function to reverse a string.",
    ]
    
    print("\n" + "="*80)
    print("Running test questions...")
    print("="*80)
    
    for i, question in enumerate(test_questions):
        print(f"\n{'='*80}")
        print(f"Question {i+1}: {question}")
        print('='*80)
        
        # Route question
        result = router.route(
            question,
            use_llm_summary=False,  # Skip LLM for testing
            debug_id=f"test_{i}"
        )
        
        print(f"\n✅ Result:")
        print(f"  Selected Blocks ({len(result['selected_blocks'])}): {result['selected_blocks']}")
        print(f"    └─ Block Uncertainty: {result['debug_info']['stage1']['uncertainty']:.4f}")
        print(f"    └─ Block Coverage: {result['debug_info']['stage1']['coverage_threshold']:.4f}")
        print(f"  Selected Roles (A_0) ({len(result['selected_roles'])}): {result['selected_roles']}")
        print(f"    └─ Role Uncertainty: {result['debug_info']['stage2']['uncertainty']:.4f}")
        print(f"    └─ Role Coverage: {result['debug_info']['stage2']['coverage_threshold']:.4f}")
        
    print("\n" + "="*80)
    print("All tests completed!")
    print("="*80)


def test_uncertainty_variation():
    """Test router behavior under different uncertainty levels"""
    
    print("\n" + "="*80)
    print("Testing Router - Uncertainty Variation")
    print("="*80)
    
    config_path = "config/router_config.yaml"
    router = Router(config_path)
    
    # Questions with different expected uncertainty
    test_cases = [
        {
            "question": "Calculate: 2 + 2 = ?",
            "expected_uncertainty": "low",
            "description": "Simple arithmetic (should be low uncertainty)"
        },
        {
            "question": "Discuss the ethical implications of AI in healthcare considering both medical and philosophical perspectives.",
            "expected_uncertainty": "high",
            "description": "Cross-domain question (should be high uncertainty)"
        },
        {
            "question": "What is the capital of France?",
            "expected_uncertainty": "low",
            "description": "Factual question (should be low uncertainty)"
        }
    ]
    
    print("\n" + "="*80)
    print("Analyzing uncertainty patterns...")
    print("="*80)
    
    for i, case in enumerate(test_cases):
        print(f"\n{'='*80}")
        print(f"Test Case {i+1}: {case['description']}")
        print(f"Question: {case['question']}")
        print('='*80)
        
        result = router.route(
            case['question'],
            use_llm_summary=False,
            debug_id=f"uncertainty_test_{i}"
        )
        
        block_uncertainty = result['debug_info']['stage1']['uncertainty']
        block_threshold = result['debug_info']['stage1']['coverage_threshold']
        role_uncertainty = result['debug_info']['stage2']['uncertainty']
        role_threshold = result['debug_info']['stage2']['coverage_threshold']
        num_blocks = len(result['selected_blocks'])
        num_roles = len(result['selected_roles'])
        
        print(f"\n📊 Analysis:")
        print(f"  Block Uncertainty: {block_uncertainty:.4f} (expected: {case['expected_uncertainty']})")
        print(f"  Block Threshold: {block_threshold:.4f}")
        print(f"  Blocks Selected: {num_blocks} → {result['selected_blocks']}")
        print(f"  Role Uncertainty: {role_uncertainty:.4f}")
        print(f"  Role Threshold: {role_threshold:.4f}")
        print(f"  Roles Selected: {num_roles} → {result['selected_roles']}")
        
        # Check if uncertainty matches expectation
        if case['expected_uncertainty'] == "low" and block_uncertainty < 0.5:
            print(f"  ✅ Block uncertainty matches expectation (low)")
        elif case['expected_uncertainty'] == "high" and block_uncertainty >= 0.5:
            print(f"  ✅ Block uncertainty matches expectation (high)")
        else:
            print(f"  ⚠️ Block uncertainty may not match expectation")
    
    print("\n" + "="*80)
    print("Uncertainty variation test completed!")
    print("="*80)


if __name__ == "__main__":
    print("\n" + "="*80)
    print("Router Testing Suite")
    print("="*80)
    
    # Change to project root
    os.chdir(os.path.join(os.path.dirname(__file__), '..'))
    
    # Run tests
    test_basic_routing()
    print("\n\n")
    test_uncertainty_variation()
    
    print("\n" + "="*80)
    print("All tests completed successfully!")
    print("="*80)
