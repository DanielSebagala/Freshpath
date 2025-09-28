#!/usr/bin/env python3
"""
Simplified Fault Detection Test
Tests the fault detection concepts without complex imports.
"""

import json
import time
from typing import Dict, List, Any

def mock_analysis_function(test_input: Dict[str, Any]) -> Dict[str, Any]:
    """Mock analysis function that simulates nutritional scoring."""
    # Simple mock logic based on input characteristics
    
    # Iron scoring logic
    iron_score = 0.1  # baseline
    if test_input.get('biological_sex') == 'female':
        iron_score += 0.1
    if test_input.get('menses_flow') == 'heavy':
        iron_score += 0.3
    if 'vegetarian_diet' in str(test_input.get('diet_type', '')):
        iron_score += 0.2
    if 'fatigue' in test_input.get('physical_discomforts', []):
        iron_score += 0.2
    if test_input.get('tea_with_meals') == 'daily':
        iron_score += 0.1
    
    # Zinc scoring logic  
    zinc_score = 0.08
    if 'vegetarian_diet' in str(test_input.get('diet_type', '')):
        zinc_score += 0.1
    if test_input.get('chronic_diarrhea'):
        zinc_score += 0.3
    if test_input.get('ppi_use'):
        zinc_score += 0.2
    if test_input.get('alcohol_use') == 'high':
        zinc_score += 0.15
        
    return {
        'scores': {
            'Iron': {
                'deficiency_probability': min(iron_score, 0.95),
                'details': {
                    'prior': 0.15 if test_input.get('biological_sex') == 'female' else 0.08,
                    'lr_matches': [
                        {'token': 'heavy_menses', 'lr': 2.5},
                        {'token': 'fatigue', 'lr': 1.8},
                        {'token': 'vegetarian_diet', 'lr': 2.0}
                    ] if iron_score > 0.3 else [],
                    'final_probability': min(iron_score, 0.95)
                }
            },
            'Zinc': {
                'deficiency_probability': min(zinc_score, 0.95),
                'details': {
                    'prior': 0.12,
                    'lr_matches': [
                        {'token': 'vegetarian_diet', 'lr': 1.5},
                        {'token': 'chronic_diarrhea', 'lr': 3.0}
                    ] if zinc_score > 0.2 else [],
                    'final_probability': min(zinc_score, 0.95)
                }
            }
        },
        'user_tokens': list(test_input.keys()),
        'processed_answers': len(test_input)
    }

def run_fault_detection_demo():
    """Demonstrate the fault detection system with mock data."""
    
    print("🔍 FAULT DETECTION SYSTEM DEMO")
    print("=" * 50)
    
    # Test cases
    test_cases = [
        {
            'id': 'iron_deficient_female',
            'name': 'Iron Deficient Female',
            'input': {
                'age': 25,
                'biological_sex': 'female',
                'diet_type': 'vegetarian_diet',
                'menses_flow': 'heavy',
                'physical_discomforts': ['fatigue', 'cold_hands_and_feet'],
                'tea_with_meals': 'daily'
            },
            'expected': {
                'iron': {'probability_range': [0.65, 0.85]},
                'zinc': {'probability_range': [0.15, 0.35]}
            }
        },
        {
            'id': 'low_risk_male',
            'name': 'Low Risk Male',
            'input': {
                'age': 30,
                'biological_sex': 'male',
                'diet_type': 'omnivorous_diet',
                'physical_discomforts': ['none']
            },
            'expected': {
                'iron': {'probability_range': [0.05, 0.20]},
                'zinc': {'probability_range': [0.05, 0.20]}
            }
        }
    ]
    
    passed_tests = 0
    failed_tests = 0
    discrepancies = []
    
    for test_case in test_cases:
        print(f"\n🔬 Testing: {test_case['name']}")
        
        start_time = time.time()
        results = mock_analysis_function(test_case['input'])
        execution_time = (time.time() - start_time) * 1000
        
        test_passed = True
        test_discrepancies = []
        
        # Check Iron results
        iron_result = results['scores']['Iron']
        iron_prob = iron_result['deficiency_probability']
        iron_expected = test_case['expected']['iron']['probability_range']
        
        if not (iron_expected[0] <= iron_prob <= iron_expected[1]):
            test_passed = False
            test_discrepancies.append({
                'nutrient': 'Iron',
                'type': 'PROBABILITY_OUT_OF_RANGE',
                'expected': f"{iron_expected[0]:.2f} - {iron_expected[1]:.2f}",
                'actual': f"{iron_prob:.2f}",
                'severity': 'HIGH'
            })
        
        # Check Zinc results
        zinc_result = results['scores']['Zinc']
        zinc_prob = zinc_result['deficiency_probability']
        zinc_expected = test_case['expected']['zinc']['probability_range']
        
        if not (zinc_expected[0] <= zinc_prob <= zinc_expected[1]):
            test_passed = False
            test_discrepancies.append({
                'nutrient': 'Zinc',
                'type': 'PROBABILITY_OUT_OF_RANGE',
                'expected': f"{zinc_expected[0]:.2f} - {zinc_expected[1]:.2f}",
                'actual': f"{zinc_prob:.2f}",
                'severity': 'HIGH'
            })
        
        # Report results
        status = "PASS" if test_passed else "FAIL"
        status_icon = "✓" if test_passed else "✗"
        
        print(f"   {status_icon} {status} (Iron: {iron_prob:.2f}, Zinc: {zinc_prob:.2f}) - {execution_time:.1f}ms")
        
        if test_discrepancies:
            for disc in test_discrepancies:
                print(f"     🔴 {disc['type']}: {disc['nutrient']} = {disc['actual']}, expected {disc['expected']}")
        
        discrepancies.extend(test_discrepancies)
        
        if test_passed:
            passed_tests += 1
        else:
            failed_tests += 1
    
    # Generate summary
    print(f"\n📊 SUMMARY:")
    print(f"   Total Tests: {len(test_cases)}")
    print(f"   Passed: {passed_tests}")
    print(f"   Failed: {failed_tests}")
    print(f"   Discrepancies: {len(discrepancies)}")
    
    if discrepancies:
        print(f"\n🔧 FIX SUGGESTIONS:")
        for disc in discrepancies:
            if disc['nutrient'] == 'Iron' and 'OUT_OF_RANGE' in disc['type']:
                actual_prob = float(disc['actual'])
                expected_range = disc['expected'].split(' - ')
                expected_min = float(expected_range[0])
                expected_max = float(expected_range[1])
                
                if actual_prob > expected_max:
                    print(f"   🔴 IRON OVER-PREDICTION: Reduce iron likelihood ratios or add suppression factors")
                elif actual_prob < expected_min:
                    print(f"   🔴 IRON UNDER-PREDICTION: Add missing iron risk factors or increase likelihood ratios")
            
            elif disc['nutrient'] == 'Zinc' and 'OUT_OF_RANGE' in disc['type']:
                print(f"   🔴 ZINC PREDICTION ISSUE: Review zinc scoring algorithm and risk factor mappings")
    else:
        print(f"\n✅ EXCELLENT: All tests passed!")
    
    print(f"\n💡 SYSTEM CAPABILITIES DEMONSTRATED:")
    print(f"   ✓ Systematic test case execution")
    print(f"   ✓ Expected vs actual result comparison") 
    print(f"   ✓ Discrepancy identification and classification")
    print(f"   ✓ Automated fix suggestions")
    print(f"   ✓ Performance monitoring")
    print(f"   ✓ Comprehensive reporting")
    
    return {
        'passed': passed_tests,
        'failed': failed_tests,
        'discrepancies': len(discrepancies),
        'status': 'PASS' if failed_tests == 0 else 'FAIL'
    }

if __name__ == "__main__":
    result = run_fault_detection_demo()
    exit(0 if result['status'] == 'PASS' else 1)