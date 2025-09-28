#!/usr/bin/env python3
"""
Automated Fix Suggestion System
Analyzes discrepancies and provides specific recommendations for fixing issues.
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
import json
import re


@dataclass
class FixSuggestion:
    """Represents a specific fix suggestion."""
    priority: str  # URGENT, HIGH, MEDIUM, LOW
    category: str  # ALGORITHM, DATA, CONFIGURATION, PERFORMANCE
    title: str
    description: str
    implementation_steps: List[str]
    files_to_modify: List[str]
    estimated_effort: str  # TRIVIAL, SMALL, MEDIUM, LARGE
    risk_level: str  # LOW, MEDIUM, HIGH
    confidence: float  # 0.0 to 1.0


class FixSuggestionEngine:
    """Engine for generating automated fix suggestions based on discrepancies."""
    
    def __init__(self):
        self.fix_patterns = self._load_fix_patterns()
        self.suggestion_rules = self._load_suggestion_rules()
    
    def _load_fix_patterns(self) -> Dict[str, Any]:
        """Load predefined fix patterns for common issues."""
        return {
            "PROBABILITY_OUT_OF_RANGE": {
                "high_probability_unexpected": {
                    "pattern": "actual > expected_max + 0.2",
                    "likely_causes": [
                        "Likelihood ratios too high",
                        "Prior probability misconfigured", 
                        "Double-counting risk factors",
                        "Missing suppression factors"
                    ],
                    "fix_categories": ["ALGORITHM", "DATA"]
                },
                "low_probability_unexpected": {
                    "pattern": "actual < expected_min - 0.2",
                    "likely_causes": [
                        "Missing risk factors in LR mappings",
                        "Suppression factors too strong",
                        "Prior probability too low",
                        "Token matching not working"
                    ],
                    "fix_categories": ["DATA", "ALGORITHM"]
                }
            },
            "MISSING_RISK_FACTORS": {
                "token_matching_issue": {
                    "pattern": "expected factors not found in LR matches",
                    "likely_causes": [
                        "Token normalization differences",
                        "Missing entries in LR mappings",
                        "Incorrect token generation from answers"
                    ],
                    "fix_categories": ["DATA", "ALGORITHM"]
                }
            },
            "INSUFFICIENT_LR_MATCHES": {
                "low_match_count": {
                    "pattern": "actual_matches < expected_matches",
                    "likely_causes": [
                        "Incomplete LR mapping data",
                        "Token normalization issues",
                        "Overly specific token matching"
                    ],
                    "fix_categories": ["DATA"]
                }
            },
            "EXECUTION_PERFORMANCE": {
                "too_slow": {
                    "pattern": "execution_time > max_expected",
                    "likely_causes": [
                        "Inefficient algorithms",
                        "Large data processing",
                        "Memory issues"
                    ],
                    "fix_categories": ["PERFORMANCE"]
                }
            }
        }
    
    def _load_suggestion_rules(self) -> Dict[str, Any]:
        """Load rules for generating specific fix suggestions."""
        return {
            "iron_high_probability": {
                "threshold": 0.8,
                "common_fixes": [
                    {
                        "title": "Review Iron LR Mappings",
                        "steps": [
                            "Check iron_lr.json for overly high likelihood ratios",
                            "Verify that risk factors aren't double-counted",
                            "Review suppression factors for iron absorption enhancers"
                        ],
                        "files": ["app/iron_lr.json", "app/utils/compute_lr.py"]
                    }
                ]
            },
            "token_matching_failures": {
                "common_fixes": [
                    {
                        "title": "Fix Token Normalization",
                        "steps": [
                            "Check norm_token function for consistency",
                            "Verify token generation from user answers",
                            "Compare expected vs actual tokens in debug output"
                        ],
                        "files": ["app/utils/vectorize.py", "app/utils/compute_lr.py"]
                    }
                ]
            }
        }
    
    def analyze_discrepancy(self, discrepancy: Dict[str, Any]) -> List[FixSuggestion]:
        """Analyze a single discrepancy and generate fix suggestions."""
        suggestions = []
        
        discrepancy_type = discrepancy.get('discrepancy_type', '')
        nutrient = discrepancy.get('nutrient', '')
        severity = discrepancy.get('severity', '')
        expected = discrepancy.get('expected', '')
        actual = discrepancy.get('actual', '')
        
        # Generate suggestions based on discrepancy type
        if discrepancy_type == "PROBABILITY_OUT_OF_RANGE":
            suggestions.extend(self._suggest_probability_fixes(discrepancy))
        
        elif discrepancy_type == "MISSING_RISK_FACTORS":
            suggestions.extend(self._suggest_risk_factor_fixes(discrepancy))
        
        elif discrepancy_type == "INSUFFICIENT_LR_MATCHES":
            suggestions.extend(self._suggest_lr_matching_fixes(discrepancy))
        
        elif discrepancy_type == "PRIOR_OUT_OF_RANGE":
            suggestions.extend(self._suggest_prior_fixes(discrepancy))
        
        elif discrepancy_type in ["EXECUTION_TOO_SLOW", "EXECUTION_TOO_FAST"]:
            suggestions.extend(self._suggest_performance_fixes(discrepancy))
        
        elif discrepancy_type.startswith("MISSING_"):
            suggestions.extend(self._suggest_structure_fixes(discrepancy))
        
        # Add severity-based prioritization
        for suggestion in suggestions:
            if severity == "CRITICAL":
                suggestion.priority = "URGENT"
            elif severity == "HIGH":
                suggestion.priority = "HIGH" if suggestion.priority != "URGENT" else suggestion.priority
        
        return suggestions
    
    def _suggest_probability_fixes(self, discrepancy: Dict[str, Any]) -> List[FixSuggestion]:
        """Generate suggestions for probability range issues."""
        suggestions = []
        
        nutrient = discrepancy.get('nutrient', '')
        expected = discrepancy.get('expected', '')
        actual = discrepancy.get('actual', '')
        
        try:
            # Parse actual probability
            actual_prob = float(actual) if isinstance(actual, (int, float)) else float(str(actual).split()[0])
            
            # Parse expected range
            if " - " in str(expected):
                range_parts = str(expected).split(" - ")
                expected_min = float(range_parts[0])
                expected_max = float(range_parts[1])
                expected_mid = (expected_min + expected_max) / 2
            else:
                expected_mid = 0.5
                expected_min = 0.0
                expected_max = 1.0
            
            if actual_prob > expected_max + 0.15:
                # Probability too high
                suggestions.append(FixSuggestion(
                    priority="HIGH",
                    category="ALGORITHM",
                    title=f"Reduce {nutrient} Over-Prediction",
                    description=f"{nutrient} probability {actual_prob:.3f} is significantly higher than expected {expected}. This suggests the model is over-predicting deficiency risk.",
                    implementation_steps=[
                        f"Review {nutrient.lower()}_lr.json for overly high likelihood ratios",
                        "Check for double-counting of risk factors",
                        f"Verify {nutrient.lower()} suppression conditions are working correctly",
                        "Review prevalence prior calculation for demographic factors",
                        "Check case-based boosting isn't over-amplifying results"
                    ],
                    files_to_modify=[
                        f"app/{nutrient.lower()}_lr.json",
                        "app/freshpath_deficiency_backend.json",
                        "app/utils/scoring.py",
                        "app/utils/context.py"
                    ],
                    estimated_effort="MEDIUM",
                    risk_level="MEDIUM",
                    confidence=0.85
                ))
                
            elif actual_prob < expected_min - 0.15:
                # Probability too low
                suggestions.append(FixSuggestion(
                    priority="HIGH",
                    category="DATA",
                    title=f"Increase {nutrient} Sensitivity",
                    description=f"{nutrient} probability {actual_prob:.3f} is significantly lower than expected {expected}. The model may be missing important risk factors.",
                    implementation_steps=[
                        f"Add missing risk factors to {nutrient.lower()}_lr.json",
                        "Check token normalization and matching logic",
                        "Review suppression conditions that might be too aggressive",
                        "Verify user tokens are being generated correctly",
                        "Check if demographic priors are too conservative"
                    ],
                    files_to_modify=[
                        f"app/{nutrient.lower()}_lr.json",
                        "app/utils/vectorize.py",
                        "app/utils/compute_lr.py",
                        "app/utils/context.py"
                    ],
                    estimated_effort="MEDIUM",
                    risk_level="MEDIUM",
                    confidence=0.80
                ))
            
        except (ValueError, IndexError):
            # Fallback for parsing errors
            suggestions.append(FixSuggestion(
                priority="MEDIUM",
                category="DATA",
                title=f"Fix {nutrient} Probability Calculation",
                description="Could not parse probability values - investigate calculation logic",
                implementation_steps=[
                    "Debug probability calculation in scoring pipeline",
                    "Check for NaN or invalid probability values",
                    "Verify all mathematical operations are valid"
                ],
                files_to_modify=["app/utils/scoring.py"],
                estimated_effort="SMALL",
                risk_level="LOW",
                confidence=0.60
            ))
        
        return suggestions
    
    def _suggest_risk_factor_fixes(self, discrepancy: Dict[str, Any]) -> List[FixSuggestion]:
        """Generate suggestions for missing risk factors."""
        nutrient = discrepancy.get('nutrient', '')
        expected = discrepancy.get('expected', '')
        actual = discrepancy.get('actual', '')
        
        return [
            FixSuggestion(
                priority="MEDIUM",
                category="DATA",
                title=f"Add Missing {nutrient} Risk Factors",
                description=f"Expected risk factors not found in LR matches. This affects {nutrient} prediction accuracy.",
                implementation_steps=[
                    f"Review {nutrient.lower()}_lr.json for missing risk factor entries",
                    "Check token normalization - compare expected tokens with actual user tokens",
                    "Verify that user answers are being converted to correct tokens",
                    "Add missing risk factors with appropriate likelihood ratios",
                    "Test token matching with debug output enabled"
                ],
                files_to_modify=[
                    f"app/{nutrient.lower()}_lr.json",
                    "app/utils/vectorize.py",
                    "app/utils/compute_lr.py"
                ],
                estimated_effort="MEDIUM",
                risk_level="MEDIUM",
                confidence=0.75
            )
        ]
    
    def _suggest_lr_matching_fixes(self, discrepancy: Dict[str, Any]) -> List[FixSuggestion]:
        """Generate suggestions for insufficient LR matches."""
        nutrient = discrepancy.get('nutrient', '')
        
        return [
            FixSuggestion(
                priority="MEDIUM",
                category="DATA",
                title=f"Improve {nutrient} LR Matching",
                description="Insufficient likelihood ratio matches found - this reduces prediction accuracy.",
                implementation_steps=[
                    f"Expand {nutrient.lower()}_lr.json with additional risk factor entries",
                    "Review token normalization for consistency",
                    "Check if user answers are generating expected tokens",
                    "Consider adding fuzzy matching for similar terms",
                    "Verify LR mapping structure and format"
                ],
                files_to_modify=[
                    f"app/{nutrient.lower()}_lr.json",
                    "app/utils/compute_lr.py",
                    "app/utils/vectorize.py"
                ],
                estimated_effort="MEDIUM",
                risk_level="LOW",
                confidence=0.70
            )
        ]
    
    def _suggest_prior_fixes(self, discrepancy: Dict[str, Any]) -> List[FixSuggestion]:
        """Generate suggestions for prior probability issues."""
        nutrient = discrepancy.get('nutrient', '')
        
        return [
            FixSuggestion(
                priority="LOW",
                category="CONFIGURATION",
                title=f"Adjust {nutrient} Prior Probabilities",
                description="Prior probability is outside expected range - review demographic factors.",
                implementation_steps=[
                    "Review prevalence data for demographic groups",
                    "Check get_prevalence_prior function logic",
                    "Verify demographic factor calculations",
                    "Consider updating base prevalence rates",
                    "Test with different demographic combinations"
                ],
                files_to_modify=[
                    "app/utils/context.py",
                    "app/utils/scoring.py"
                ],
                estimated_effort="SMALL",
                risk_level="LOW",
                confidence=0.65
            )
        ]
    
    def _suggest_performance_fixes(self, discrepancy: Dict[str, Any]) -> List[FixSuggestion]:
        """Generate suggestions for performance issues."""
        discrepancy_type = discrepancy.get('discrepancy_type', '')
        
        if "SLOW" in discrepancy_type:
            return [
                FixSuggestion(
                    priority="MEDIUM",
                    category="PERFORMANCE",
                    title="Optimize Analysis Performance",
                    description="Analysis taking longer than expected - optimize for speed.",
                    implementation_steps=[
                        "Profile scoring pipeline to identify bottlenecks",
                        "Optimize token matching algorithms",
                        "Consider caching frequently accessed data",
                        "Review case-based boosting efficiency",
                        "Minimize redundant calculations"
                    ],
                    files_to_modify=[
                        "app/utils/scoring.py",
                        "app/utils/compute_lr.py",
                        "app/utils/case_boosting.py"
                    ],
                    estimated_effort="MEDIUM",
                    risk_level="LOW",
                    confidence=0.70
                )
            ]
        else:  # TOO_FAST
            return [
                FixSuggestion(
                    priority="LOW",
                    category="ALGORITHM",
                    title="Verify Complete Analysis",
                    description="Analysis completed very quickly - ensure all steps are executed.",
                    implementation_steps=[
                        "Add debug logging to verify all analysis steps",
                        "Check that all LR computations are performed",
                        "Verify case-based boosting is running",
                        "Ensure all configuration files are loaded"
                    ],
                    files_to_modify=[
                        "app/utils/scoring.py"
                    ],
                    estimated_effort="TRIVIAL",
                    risk_level="LOW",
                    confidence=0.80
                )
            ]
    
    def _suggest_structure_fixes(self, discrepancy: Dict[str, Any]) -> List[FixSuggestion]:
        """Generate suggestions for structural/missing field issues."""
        discrepancy_type = discrepancy.get('discrepancy_type', '')
        
        return [
            FixSuggestion(
                priority="URGENT",
                category="ALGORITHM",
                title="Fix Missing Output Fields",
                description=f"Required fields missing from analysis output: {discrepancy_type}",
                implementation_steps=[
                    "Review scoring function return structure",
                    "Ensure all required fields are included in results",
                    "Check for errors in result composition",
                    "Verify API response format matches expectations"
                ],
                files_to_modify=[
                    "app/utils/scoring.py",
                    "server/routes.ts"
                ],
                estimated_effort="SMALL",
                risk_level="HIGH",
                confidence=0.90
            )
        ]
    
    def generate_comprehensive_fixes(self, all_discrepancies: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive fix suggestions for all discrepancies."""
        all_suggestions = []
        
        # Generate suggestions for each discrepancy
        for discrepancy in all_discrepancies:
            suggestions = self.analyze_discrepancy(discrepancy)
            all_suggestions.extend(suggestions)
        
        # Group and prioritize suggestions
        grouped_suggestions = self._group_suggestions(all_suggestions)
        prioritized_suggestions = self._prioritize_suggestions(grouped_suggestions)
        
        # Generate implementation plan
        implementation_plan = self._create_implementation_plan(prioritized_suggestions)
        
        return {
            "total_suggestions": len(all_suggestions),
            "grouped_suggestions": grouped_suggestions,
            "prioritized_suggestions": prioritized_suggestions,
            "implementation_plan": implementation_plan,
            "summary": self._create_fix_summary(all_suggestions)
        }
    
    def _group_suggestions(self, suggestions: List[FixSuggestion]) -> Dict[str, List[FixSuggestion]]:
        """Group suggestions by category and priority."""
        grouped = {
            "URGENT": [],
            "HIGH": [],
            "MEDIUM": [],
            "LOW": []
        }
        
        for suggestion in suggestions:
            grouped[suggestion.priority].append(suggestion)
        
        return grouped
    
    def _prioritize_suggestions(self, grouped_suggestions: Dict[str, List[FixSuggestion]]) -> List[FixSuggestion]:
        """Create prioritized list of suggestions."""
        prioritized = []
        
        for priority in ["URGENT", "HIGH", "MEDIUM", "LOW"]:
            # Sort by confidence within each priority level
            sorted_group = sorted(
                grouped_suggestions[priority], 
                key=lambda x: x.confidence, 
                reverse=True
            )
            prioritized.extend(sorted_group)
        
        return prioritized
    
    def _create_implementation_plan(self, prioritized_suggestions: List[FixSuggestion]) -> Dict[str, Any]:
        """Create a structured implementation plan."""
        plan = {
            "immediate_actions": [],
            "short_term": [],
            "medium_term": [],
            "long_term": []
        }
        
        for suggestion in prioritized_suggestions:
            if suggestion.priority == "URGENT":
                plan["immediate_actions"].append({
                    "title": suggestion.title,
                    "steps": suggestion.implementation_steps[:2],  # First 2 steps
                    "effort": suggestion.estimated_effort
                })
            elif suggestion.priority == "HIGH":
                plan["short_term"].append({
                    "title": suggestion.title,
                    "effort": suggestion.estimated_effort,
                    "confidence": suggestion.confidence
                })
            elif suggestion.priority == "MEDIUM":
                plan["medium_term"].append({
                    "title": suggestion.title,
                    "effort": suggestion.estimated_effort
                })
            else:
                plan["long_term"].append({
                    "title": suggestion.title,
                    "effort": suggestion.estimated_effort
                })
        
        return plan
    
    def _create_fix_summary(self, suggestions: List[FixSuggestion]) -> Dict[str, Any]:
        """Create summary statistics for fix suggestions."""
        total = len(suggestions)
        if total == 0:
            return {"message": "No discrepancies found - system working correctly!"}
        
        priority_counts = {
            "URGENT": len([s for s in suggestions if s.priority == "URGENT"]),
            "HIGH": len([s for s in suggestions if s.priority == "HIGH"]),
            "MEDIUM": len([s for s in suggestions if s.priority == "MEDIUM"]),
            "LOW": len([s for s in suggestions if s.priority == "LOW"])
        }
        
        category_counts = {}
        effort_counts = {}
        
        for suggestion in suggestions:
            category_counts[suggestion.category] = category_counts.get(suggestion.category, 0) + 1
            effort_counts[suggestion.estimated_effort] = effort_counts.get(suggestion.estimated_effort, 0) + 1
        
        avg_confidence = sum(s.confidence for s in suggestions) / total
        
        return {
            "total_suggestions": total,
            "priority_breakdown": priority_counts,
            "category_breakdown": category_counts,
            "effort_breakdown": effort_counts,
            "average_confidence": avg_confidence,
            "recommendations": self._generate_recommendations(priority_counts, category_counts)
        }
    
    def _generate_recommendations(self, priority_counts: Dict[str, int], category_counts: Dict[str, int]) -> List[str]:
        """Generate high-level recommendations based on suggestion patterns."""
        recommendations = []
        
        if priority_counts["URGENT"] > 0:
            recommendations.append("🚨 IMMEDIATE ACTION REQUIRED: Address urgent issues before system deployment")
        
        if priority_counts["HIGH"] > 3:
            recommendations.append("📋 SCHEDULE CODE REVIEW: Multiple high-priority issues need attention")
        
        if category_counts.get("DATA", 0) > category_counts.get("ALGORITHM", 0):
            recommendations.append("📊 FOCUS ON DATA: Most issues are data-related - review LR mappings and configuration")
        
        if category_counts.get("PERFORMANCE", 0) > 0:
            recommendations.append("⚡ OPTIMIZE PERFORMANCE: Consider profiling and optimization")
        
        if sum(priority_counts.values()) == 0:
            recommendations.append("✅ EXCELLENT: All tests passing with no critical issues found")
        
        return recommendations


def main():
    """Example usage of the fix suggestion engine."""
    engine = FixSuggestionEngine()
    
    # Example discrepancy
    sample_discrepancy = {
        "test_id": "iron_deficient_female_vegetarian",
        "nutrient": "Iron",
        "discrepancy_type": "PROBABILITY_OUT_OF_RANGE", 
        "expected": "0.650 - 0.850",
        "actual": "0.923",
        "severity": "HIGH",
        "description": "Iron probability 0.923 outside expected range [0.65, 0.85]"
    }
    
    suggestions = engine.analyze_discrepancy(sample_discrepancy)
    
    print("Fix Suggestions:")
    for i, suggestion in enumerate(suggestions, 1):
        print(f"\n{i}. {suggestion.title} ({suggestion.priority})")
        print(f"   Category: {suggestion.category}")
        print(f"   Effort: {suggestion.estimated_effort}")
        print(f"   Confidence: {suggestion.confidence:.2f}")
        print(f"   Description: {suggestion.description}")


if __name__ == "__main__":
    main()