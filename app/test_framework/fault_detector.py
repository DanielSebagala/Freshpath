#!/usr/bin/env python3
"""
FreshPath Fault Detection System
Systematically runs test cases and identifies discrepancies between expected and actual results.
"""

import json
import os
import sys
import time
from datetime import datetime
from typing import Dict, Any, List, Tuple, Optional
from dataclasses import dataclass, asdict
from pathlib import Path

# Add app directory to path for imports
current_dir = Path(__file__).parent.parent
sys.path.insert(0, str(current_dir))

try:
    from utils.scoring import score_all_nutrients
    from utils.context import build_context
    from utils.data_cleaning import clean_answers
    from test_framework.fix_suggestions import FixSuggestionEngine
except ImportError as e:
    print(f"Import error: {e}")
    print("Make sure all utility modules are in the utils/ directory")
    sys.exit(1)


@dataclass
class TestDiscrepancy:
    """Represents a discrepancy found during testing."""
    test_id: str
    nutrient: str
    discrepancy_type: str
    expected: Any
    actual: Any
    severity: str
    description: str
    suggested_fix: str


@dataclass
class TestResult:
    """Results from running a single test case."""
    test_id: str
    test_name: str
    status: str  # PASS, FAIL, ERROR
    execution_time_ms: float
    discrepancies: List[TestDiscrepancy]
    actual_results: Dict[str, Any]
    expected_results: Dict[str, Any]
    error_message: Optional[str] = None


@dataclass
class FaultDetectionReport:
    """Complete fault detection report."""
    timestamp: str
    total_tests: int
    passed_tests: int
    failed_tests: int
    error_tests: int
    total_discrepancies: int
    critical_discrepancies: int
    test_results: List[TestResult]
    summary: Dict[str, Any]
    fix_suggestions: Dict[str, Any]


class FaultDetector:
    """Main fault detection engine."""
    
    def __init__(self, test_cases_file: str = "test_framework/test_cases.json"):
        self.test_cases_file = test_cases_file
        self.context = None
        self.test_cases = None
        self.tolerance_settings = None
        self.validation_rules = None
        self.fix_engine = FixSuggestionEngine()
        
    def load_test_configuration(self):
        """Load test cases and configuration."""
        try:
            config_path = current_dir / self.test_cases_file
            with open(config_path, 'r') as f:
                config = json.load(f)
            
            self.test_cases = config['test_cases']
            self.tolerance_settings = config['tolerance_settings']
            self.validation_rules = config['validation_rules']
            
            print(f"✓ Loaded {len(self.test_cases)} test cases")
            return True
            
        except Exception as e:
            print(f"✗ Failed to load test configuration: {e}")
            return False
    
    def initialize_analysis_context(self):
        """Initialize the analysis context."""
        try:
            app_root = str(current_dir)
            self.context = build_context(
                app_root=app_root,
                nutrients=["Iron", "Zinc"]
            )
            print("✓ Analysis context initialized")
            return True
            
        except Exception as e:
            print(f"✗ Failed to initialize context: {e}")
            return False
    
    def run_single_test(self, test_case: Dict[str, Any]) -> TestResult:
        """Run a single test case and detect discrepancies."""
        test_id = test_case['id']
        test_name = test_case['name']
        
        print(f"\n🔬 Running test: {test_name}")
        
        start_time = time.time()
        discrepancies = []
        actual_results = {}
        error_message = None
        
        try:
            # Clean input data
            cleaned_answers = clean_answers(test_case['input'])
            
            # Ensure context is available
            if self.context is None:
                raise Exception("Analysis context not initialized")
            
            # Run analysis
            results = score_all_nutrients(
                cleaned_answers,
                self.context,
                nutrients=["Iron", "Zinc"]
            )
            
            actual_results = results
            execution_time_ms = (time.time() - start_time) * 1000
            
            # Validate basic structure
            structure_discrepancies = self._validate_result_structure(test_id, results)
            discrepancies.extend(structure_discrepancies)
            
            # Compare against expected results
            comparison_discrepancies = self._compare_results(
                test_id, 
                test_case['expected_results'],
                results.get('scores', {})
            )
            discrepancies.extend(comparison_discrepancies)
            
            # Validate performance
            performance_discrepancies = self._validate_performance(test_id, execution_time_ms)
            discrepancies.extend(performance_discrepancies)
            
            status = "FAIL" if discrepancies else "PASS"
            
        except Exception as e:
            execution_time_ms = (time.time() - start_time) * 1000
            error_message = str(e)
            status = "ERROR"
            discrepancies.append(TestDiscrepancy(
                test_id=test_id,
                nutrient="SYSTEM",
                discrepancy_type="EXECUTION_ERROR",
                expected="Successful execution",
                actual=f"Error: {error_message}",
                severity="CRITICAL",
                description=f"Test execution failed: {error_message}",
                suggested_fix="Check input data format and system dependencies"
            ))
        
        return TestResult(
            test_id=test_id,
            test_name=test_name,
            status=status,
            execution_time_ms=execution_time_ms,
            discrepancies=discrepancies,
            actual_results=actual_results,
            expected_results=test_case['expected_results'],
            error_message=error_message
        )
    
    def _validate_result_structure(self, test_id: str, results: Dict[str, Any]) -> List[TestDiscrepancy]:
        """Validate that results have the expected structure."""
        discrepancies = []
        
        # Check required top-level fields
        required_fields = ['scores', 'user_tokens', 'processed_answers']
        for field in required_fields:
            if field not in results:
                discrepancies.append(TestDiscrepancy(
                    test_id=test_id,
                    nutrient="SYSTEM",
                    discrepancy_type="MISSING_FIELD",
                    expected=f"Field '{field}' present",
                    actual=f"Field '{field}' missing",
                    severity="CRITICAL",
                    description=f"Required field '{field}' is missing from results",
                    suggested_fix=f"Ensure the scoring function returns the '{field}' field"
                ))
        
        # Check scores structure
        scores = results.get('scores', {})
        for nutrient in ['Iron', 'Zinc']:
            if nutrient not in scores:
                discrepancies.append(TestDiscrepancy(
                    test_id=test_id,
                    nutrient=nutrient,
                    discrepancy_type="MISSING_NUTRIENT_SCORE",
                    expected=f"Score for {nutrient}",
                    actual="Missing",
                    severity="CRITICAL",
                    description=f"No score found for nutrient {nutrient}",
                    suggested_fix=f"Check that {nutrient} is included in the nutrients list"
                ))
                continue
            
            nutrient_result = scores[nutrient]
            required_detail_fields = self.validation_rules['required_detail_fields'] if self.validation_rules else []
            
            for field in required_detail_fields:
                if field not in nutrient_result.get('details', {}):
                    discrepancies.append(TestDiscrepancy(
                        test_id=test_id,
                        nutrient=nutrient,
                        discrepancy_type="MISSING_DETAIL_FIELD",
                        expected=f"Detail field '{field}' present",
                        actual=f"Detail field '{field}' missing",
                        severity="HIGH",
                        description=f"Required detail field '{field}' missing for {nutrient}",
                        suggested_fix=f"Ensure the scoring function includes '{field}' in details"
                    ))
        
        return discrepancies
    
    def _compare_results(self, test_id: str, expected: Dict[str, Any], actual: Dict[str, Any]) -> List[TestDiscrepancy]:
        """Compare expected vs actual results and identify discrepancies."""
        discrepancies = []
        
        for nutrient, expected_nutrient in expected.items():
            nutrient_key = nutrient.capitalize()  # Iron, Zinc
            
            if nutrient_key not in actual:
                discrepancies.append(TestDiscrepancy(
                    test_id=test_id,
                    nutrient=nutrient_key,
                    discrepancy_type="MISSING_NUTRIENT_RESULT",
                    expected=f"Results for {nutrient_key}",
                    actual="Missing",
                    severity="CRITICAL",
                    description=f"No results found for {nutrient_key}",
                    suggested_fix=f"Ensure {nutrient_key} is processed by the scoring system"
                ))
                continue
            
            actual_nutrient = actual[nutrient_key]
            
            # Check probability range
            actual_prob = actual_nutrient.get('deficiency_probability', 0)
            expected_range = expected_nutrient['deficiency_probability_range']
            
            if not (expected_range[0] <= actual_prob <= expected_range[1]):
                tolerance = self.tolerance_settings['probability_tolerance'] if self.tolerance_settings else 0.1
                adjusted_min = max(0, expected_range[0] - tolerance)
                adjusted_max = min(1, expected_range[1] + tolerance)
                
                if not (adjusted_min <= actual_prob <= adjusted_max):
                    max_deviation = self.tolerance_settings['max_acceptable_deviation'] if self.tolerance_settings else 0.15
                    severity = "CRITICAL" if abs(actual_prob - sum(expected_range)/2) > max_deviation else "HIGH"
                    discrepancies.append(TestDiscrepancy(
                        test_id=test_id,
                        nutrient=nutrient_key,
                        discrepancy_type="PROBABILITY_OUT_OF_RANGE",
                        expected=f"{expected_range[0]:.3f} - {expected_range[1]:.3f}",
                        actual=f"{actual_prob:.3f}",
                        severity=severity,
                        description=f"{nutrient_key} probability {actual_prob:.3f} outside expected range {expected_range}",
                        suggested_fix="Review scoring algorithm, likelihood ratios, or prior probabilities"
                    ))
            
            # Check prior range
            details = actual_nutrient.get('details', {})
            actual_prior = details.get('prior', 0)
            expected_prior_range = expected_nutrient['prior_range']
            
            if not (expected_prior_range[0] <= actual_prior <= expected_prior_range[1]):
                tolerance = self.tolerance_settings['prior_tolerance'] if self.tolerance_settings else 0.05
                adjusted_min = max(0, expected_prior_range[0] - tolerance)
                adjusted_max = min(1, expected_prior_range[1] + tolerance)
                
                if not (adjusted_min <= actual_prior <= adjusted_max):
                    discrepancies.append(TestDiscrepancy(
                        test_id=test_id,
                        nutrient=nutrient_key,
                        discrepancy_type="PRIOR_OUT_OF_RANGE",
                        expected=f"{expected_prior_range[0]:.3f} - {expected_prior_range[1]:.3f}",
                        actual=f"{actual_prior:.3f}",
                        severity="MEDIUM",
                        description=f"{nutrient_key} prior {actual_prior:.3f} outside expected range {expected_prior_range}",
                        suggested_fix="Review prevalence prior calculation or demographic factors"
                    ))
            
            # Check minimum LR matches
            lr_matches = details.get('lr_matches', [])
            actual_match_count = len(lr_matches)
            expected_min_matches = expected_nutrient['min_lr_matches']
            
            if actual_match_count < expected_min_matches:
                tolerance = self.tolerance_settings['lr_match_tolerance'] if self.tolerance_settings else 1
                if actual_match_count < expected_min_matches - tolerance:
                    discrepancies.append(TestDiscrepancy(
                        test_id=test_id,
                        nutrient=nutrient_key,
                        discrepancy_type="INSUFFICIENT_LR_MATCHES",
                        expected=f"At least {expected_min_matches} matches",
                        actual=f"{actual_match_count} matches",
                        severity="MEDIUM",
                        description=f"{nutrient_key} has {actual_match_count} LR matches, expected at least {expected_min_matches}",
                        suggested_fix="Review likelihood ratio mappings or token matching logic"
                    ))
            
            # Check for expected risk factors
            expected_risk_factors = expected_nutrient.get('key_risk_factors', [])
            if expected_risk_factors:
                matched_factors = []
                for match in lr_matches:
                    token = match.get('token', '').lower()
                    for risk_factor in expected_risk_factors:
                        if risk_factor.lower() in token or token in risk_factor.lower():
                            matched_factors.append(risk_factor)
                
                missing_factors = set(expected_risk_factors) - set(matched_factors)
                if missing_factors:
                    discrepancies.append(TestDiscrepancy(
                        test_id=test_id,
                        nutrient=nutrient_key,
                        discrepancy_type="MISSING_RISK_FACTORS",
                        expected=f"Risk factors: {expected_risk_factors}",
                        actual=f"Found: {matched_factors}",
                        severity="MEDIUM",
                        description=f"{nutrient_key} missing expected risk factors: {list(missing_factors)}",
                        suggested_fix="Review token matching or add missing risk factors to LR mappings"
                    ))
        
        return discrepancies
    
    def _validate_performance(self, test_id: str, execution_time_ms: float) -> List[TestDiscrepancy]:
        """Validate performance metrics."""
        discrepancies = []
        
        min_time = self.validation_rules['min_processing_time_ms'] if self.validation_rules else 10
        max_time = self.validation_rules['max_processing_time_ms'] if self.validation_rules else 5000
        
        if execution_time_ms < min_time:
            discrepancies.append(TestDiscrepancy(
                test_id=test_id,
                nutrient="SYSTEM",
                discrepancy_type="EXECUTION_TOO_FAST",
                expected=f"At least {min_time}ms",
                actual=f"{execution_time_ms:.1f}ms",
                severity="LOW",
                description="Execution completed suspiciously quickly - may indicate incomplete processing",
                suggested_fix="Verify all analysis steps are being executed"
            ))
        
        if execution_time_ms > max_time:
            discrepancies.append(TestDiscrepancy(
                test_id=test_id,
                nutrient="SYSTEM",
                discrepancy_type="EXECUTION_TOO_SLOW",
                expected=f"Less than {max_time}ms",
                actual=f"{execution_time_ms:.1f}ms",
                severity="MEDIUM",
                description="Execution took longer than expected - performance issue",
                suggested_fix="Review algorithm efficiency or system resources"
            ))
        
        return discrepancies
    
    def run_all_tests(self) -> FaultDetectionReport:
        """Run all test cases and generate comprehensive report."""
        print("\n🚀 Starting Fault Detection System")
        print("=" * 60)
        
        if not self.load_test_configuration():
            raise Exception("Failed to load test configuration")
        
        if not self.initialize_analysis_context():
            raise Exception("Failed to initialize analysis context")
        
        test_results = []
        
        test_cases = self.test_cases or []
        for i, test_case in enumerate(test_cases, 1):
            print(f"\n[{i}/{len(test_cases)}]", end=" ")
            result = self.run_single_test(test_case)
            test_results.append(result)
            
            status_icon = "✓" if result.status == "PASS" else "✗" if result.status == "FAIL" else "⚠"
            print(f"{status_icon} {result.test_name} ({result.status})")
            
            if result.discrepancies:
                for disc in result.discrepancies:
                    severity_icon = "🔴" if disc.severity == "CRITICAL" else "🟡" if disc.severity == "HIGH" else "🔵"
                    print(f"    {severity_icon} {disc.discrepancy_type}: {disc.description}")
        
        # Generate summary
        passed_tests = sum(1 for r in test_results if r.status == "PASS")
        failed_tests = sum(1 for r in test_results if r.status == "FAIL")
        error_tests = sum(1 for r in test_results if r.status == "ERROR")
        
        all_discrepancies = [disc for result in test_results for disc in result.discrepancies]
        critical_discrepancies = sum(1 for disc in all_discrepancies if disc.severity == "CRITICAL")
        
        # Generate detailed summary
        summary = self._generate_summary(test_results, all_discrepancies)
        
        # Generate fix suggestions
        discrepancy_dicts = [asdict(disc) for result in test_results for disc in result.discrepancies]
        fix_suggestions = self.fix_engine.generate_comprehensive_fixes(discrepancy_dicts)
        
        report = FaultDetectionReport(
            timestamp=datetime.now().isoformat(),
            total_tests=len(test_results),
            passed_tests=passed_tests,
            failed_tests=failed_tests,
            error_tests=error_tests,
            total_discrepancies=len(all_discrepancies),
            critical_discrepancies=critical_discrepancies,
            test_results=test_results,
            summary=summary,
            fix_suggestions=fix_suggestions
        )
        
        return report
    
    def _generate_summary(self, test_results: List[TestResult], all_discrepancies: List[TestDiscrepancy]) -> Dict[str, Any]:
        """Generate detailed summary of findings."""
        discrepancy_types = {}
        nutrient_issues = {}
        severity_counts = {"CRITICAL": 0, "HIGH": 0, "MEDIUM": 0, "LOW": 0}
        
        for disc in all_discrepancies:
            # Count discrepancy types
            discrepancy_types[disc.discrepancy_type] = discrepancy_types.get(disc.discrepancy_type, 0) + 1
            
            # Count nutrient-specific issues
            nutrient_issues[disc.nutrient] = nutrient_issues.get(disc.nutrient, 0) + 1
            
            # Count severity levels
            severity_counts[disc.severity] += 1
        
        # Most common issues
        most_common_issues = sorted(discrepancy_types.items(), key=lambda x: x[1], reverse=True)[:5]
        
        # Performance metrics
        execution_times = [r.execution_time_ms for r in test_results if r.status != "ERROR"]
        avg_execution_time = sum(execution_times) / len(execution_times) if execution_times else 0
        
        return {
            "discrepancy_types": discrepancy_types,
            "nutrient_issues": nutrient_issues,
            "severity_counts": severity_counts,
            "most_common_issues": most_common_issues,
            "average_execution_time_ms": avg_execution_time,
            "performance_issues": len([r for r in test_results if any(
                d.discrepancy_type in ["EXECUTION_TOO_FAST", "EXECUTION_TOO_SLOW"] 
                for d in r.discrepancies
            )])
        }
    
    def generate_report(self, report: FaultDetectionReport, output_file: str = "fault_detection_report.json"):
        """Generate and save detailed fault detection report."""
        report_data = asdict(report)
        
        # Save JSON report
        report_path = current_dir / "test_framework" / output_file
        with open(report_path, 'w') as f:
            json.dump(report_data, f, indent=2, default=str)
        
        # Generate human-readable summary
        self._print_report_summary(report)
        
        print(f"\n📄 Detailed report saved to: {report_path}")
        
        return report_path
    
    def _print_report_summary(self, report: FaultDetectionReport):
        """Print human-readable summary of the fault detection report."""
        print("\n" + "=" * 60)
        print("🔍 FAULT DETECTION REPORT SUMMARY")
        print("=" * 60)
        
        # Overall statistics
        print(f"\n📊 OVERALL RESULTS:")
        print(f"   Total Tests:     {report.total_tests}")
        print(f"   Passed:          {report.passed_tests} ({report.passed_tests/report.total_tests*100:.1f}%)")
        print(f"   Failed:          {report.failed_tests} ({report.failed_tests/report.total_tests*100:.1f}%)")
        print(f"   Errors:          {report.error_tests} ({report.error_tests/report.total_tests*100:.1f}%)")
        
        # Discrepancy summary
        print(f"\n🚨 DISCREPANCIES FOUND:")
        print(f"   Total:           {report.total_discrepancies}")
        print(f"   Critical:        {report.critical_discrepancies}")
        print(f"   By Severity:")
        for severity, count in report.summary['severity_counts'].items():
            if count > 0:
                print(f"     {severity}: {count}")
        
        # Most common issues
        print(f"\n🔥 MOST COMMON ISSUES:")
        for issue_type, count in report.summary['most_common_issues']:
            print(f"   {issue_type}: {count} occurrences")
        
        # Performance
        avg_time = report.summary['average_execution_time_ms']
        print(f"\n⚡ PERFORMANCE:")
        print(f"   Average execution time: {avg_time:.1f}ms")
        print(f"   Performance issues: {report.summary['performance_issues']}")
        
        # Recommendations
        print(f"\n💡 RECOMMENDATIONS:")
        fix_recommendations = report.fix_suggestions.get('summary', {}).get('recommendations', [])
        if fix_recommendations:
            for rec in fix_recommendations:
                print(f"   {rec}")
        else:
            if report.critical_discrepancies > 0:
                print("   🔴 URGENT: Address critical discrepancies immediately")
            if report.summary['severity_counts']['HIGH'] > 0:
                print("   🟡 HIGH: Review high-severity issues affecting accuracy")
            if report.summary['performance_issues'] > 0:
                print("   ⚡ PERFORMANCE: Optimize slow-running components")
            if report.failed_tests == 0 and report.error_tests == 0:
                print("   ✅ EXCELLENT: All tests passing!")
        
        # Fix suggestions summary
        if report.fix_suggestions.get('total_suggestions', 0) > 0:
            print(f"\n🔧 FIX SUGGESTIONS:")
            total_fixes = report.fix_suggestions['total_suggestions']
            print(f"   Total suggestions: {total_fixes}")
            
            implementation_plan = report.fix_suggestions.get('implementation_plan', {})
            if implementation_plan.get('immediate_actions'):
                print(f"   Immediate actions: {len(implementation_plan['immediate_actions'])}")
            if implementation_plan.get('short_term'):
                print(f"   Short-term fixes: {len(implementation_plan['short_term'])}")
            
            print("   📋 Detailed fix suggestions saved to report file")


def main():
    """Main function to run fault detection."""
    detector = FaultDetector()
    
    try:
        report = detector.run_all_tests()
        detector.generate_report(report)
        
        # Return exit code based on results
        if report.critical_discrepancies > 0 or report.error_tests > 0:
            return 1  # Critical issues found
        elif report.failed_tests > 0:
            return 2  # Non-critical failures found
        else:
            return 0  # All tests passed
            
    except Exception as e:
        print(f"\n❌ Fault detection system failed: {e}")
        import traceback
        traceback.print_exc()
        return 3


if __name__ == "__main__":
    sys.exit(main())