"""
Unit Tests for Decision Engine

Tests the core decision logic and risk scoring:
- Risk factor calculations
- Decision routing
- Score boundaries
- Eligibility checks
"""

import pytest
from backend.core.decision_engine import LoanDecisionEngine, RiskFactors, DecisionResult


class TestDecisionEngine:
    """Test suite for LoanDecisionEngine"""

    def setup_method(self):
        """Setup test fixtures"""
        self.engine = LoanDecisionEngine()

    def test_credit_score_risk_excellent(self):
        """Test excellent credit score"""
        risk, category = self.engine.calculate_credit_score_risk(800)
        assert risk == 0.1
        assert category == "Excellent"

    def test_credit_score_risk_good(self):
        """Test good credit score"""
        risk, category = self.engine.calculate_credit_score_risk(720)
        assert risk == 0.25
        assert category == "Good"

    def test_credit_score_risk_fair(self):
        """Test fair credit score"""
        risk, category = self.engine.calculate_credit_score_risk(670)
        assert risk == 0.45
        assert category == "Fair"

    def test_credit_score_risk_poor(self):
        """Test poor credit score"""
        risk, category = self.engine.calculate_credit_score_risk(550)
        assert risk == 0.7
        assert category == "Poor"

    def test_age_risk_prime_years(self):
        """Test age risk during prime earning years"""
        risk = self.engine.calculate_age_risk(35)
        assert risk == 0.1

    def test_age_risk_young(self):
        """Test age risk for young applicants"""
        risk = self.engine.calculate_age_risk(22)
        assert risk == 0.3

    def test_age_risk_preretirement(self):
        """Test age risk for pre-retirement"""
        risk = self.engine.calculate_age_risk(55)
        assert risk == 0.2

    def test_age_risk_retirement(self):
        """Test age risk for retirement age"""
        risk = self.engine.calculate_age_risk(68)
        assert risk == 0.5

    def test_dti_risk_excellent(self):
        """Test DTI risk excellent"""
        risk = self.engine.calculate_dti_risk(0.20)
        assert risk == 0.1

    def test_dti_risk_good(self):
        """Test DTI risk good"""
        risk = self.engine.calculate_dti_risk(0.35)
        assert risk == 0.25

    def test_dti_risk_fair(self):
        """Test DTI risk fair"""
        risk = self.engine.calculate_dti_risk(0.50)
        assert risk == 0.45

    def test_dti_risk_poor(self):
        """Test DTI risk poor"""
        risk = self.engine.calculate_dti_risk(0.60)
        assert risk == 0.7

    def test_lti_risk_excellent(self):
        """Test LTI risk excellent"""
        risk = self.engine.calculate_lti_risk(2.5)
        assert risk == 0.1

    def test_lti_risk_good(self):
        """Test LTI risk good"""
        risk = self.engine.calculate_lti_risk(3.5)
        assert risk == 0.25

    def test_lti_risk_fair(self):
        """Test LTI risk fair"""
        risk = self.engine.calculate_lti_risk(4.5)
        assert risk == 0.45

    def test_lti_risk_poor(self):
        """Test LTI risk poor"""
        risk = self.engine.calculate_lti_risk(5.5)
        assert risk == 0.7

    def test_employment_risk_salaried(self):
        """Test employment risk for salaried"""
        risk = self.engine.calculate_employment_risk("Salaried")
        assert risk == 0.1

    def test_employment_risk_self_employed(self):
        """Test employment risk for self-employed"""
        risk = self.engine.calculate_employment_risk("Self-Employed")
        assert risk == 0.4

    def test_employment_risk_freelancer(self):
        """Test employment risk for freelancer"""
        risk = self.engine.calculate_employment_risk("Freelancer")
        assert risk == 0.5

    def test_strong_applicant_approve(self):
        """Test strong applicant gets APPROVE decision"""
        applicant_data = {
            "age": 35,
            "credit_score": 750,
            "dti_ratio": 0.25,
            "lti_ratio": 2.5,
            "employment_type": "Salaried",
            "monthly_income": 75000,
            "loan_amount": 500000,
            "interest_rate": 8.5
        }

        result = self.engine.make_decision(applicant_data)
        assert result.decision == "Approved"
        assert result.combined_risk_score < 25
        assert result.confidence_level == 0.92

    def test_moderate_applicant_conditional(self):
        """Test moderate applicant gets CONDITIONAL decision"""
        applicant_data = {
            "age": 28,
            "credit_score": 680,
            "dti_ratio": 0.45,
            "lti_ratio": 4.0,
            "employment_type": "Salaried",
            "monthly_income": 50000,
            "loan_amount": 250000,
            "interest_rate": 9.0
        }

        result = self.engine.make_decision(applicant_data)
        assert result.decision == "Conditional Approval"
        assert 40 <= result.combined_risk_score < 55

    def test_high_risk_applicant_review(self):
        """Test high risk applicant gets REVIEW decision"""
        applicant_data = {
            "age": 45,
            "credit_score": 650,
            "dti_ratio": 0.55,
            "lti_ratio": 5.0,
            "employment_type": "Self-Employed",
            "monthly_income": 40000,
            "loan_amount": 250000,
            "interest_rate": 10.0
        }

        result = self.engine.make_decision(applicant_data)
        assert result.decision == "Review Required"
        assert 55 <= result.combined_risk_score < 70

    def test_critical_risk_applicant_reject(self):
        """Test critical risk applicant gets REJECT decision"""
        applicant_data = {
            "age": 50,
            "credit_score": 550,
            "dti_ratio": 0.70,
            "lti_ratio": 7.0,
            "employment_type": "Freelancer",
            "monthly_income": 25000,
            "loan_amount": 200000,
            "interest_rate": 12.0
        }

        result = self.engine.make_decision(applicant_data)
        assert result.decision == "Rejected"
        assert result.combined_risk_score >= 70

    def test_eligibility_check_pass(self):
        """Test eligibility check passes for good applicant"""
        applicant_data = {
            "age": 35,
            "credit_score": 700,
            "dti_ratio": 0.45,
            "lti_ratio": 4.0,
            "employment_type": "Salaried",
            "monthly_income": 60000
        }

        result = self.engine.check_eligibility(applicant_data)
        assert result is True

    def test_eligibility_check_low_credit(self):
        """Test eligibility check fails for low credit"""
        applicant_data = {
            "age": 35,
            "credit_score": 500,  # Below 600 minimum
            "dti_ratio": 0.45,
            "lti_ratio": 4.0,
            "employment_type": "Salaried",
            "monthly_income": 60000
        }

        result = self.engine.check_eligibility(applicant_data)
        assert result is False

    def test_eligibility_check_high_dti(self):
        """Test eligibility check fails for high DTI"""
        applicant_data = {
            "age": 35,
            "credit_score": 700,
            "dti_ratio": 0.70,  # Exceeds 0.60 max
            "lti_ratio": 4.0,
            "employment_type": "Salaried",
            "monthly_income": 60000
        }

        result = self.engine.check_eligibility(applicant_data)
        assert result is False

    def test_eligibility_check_high_lti(self):
        """Test eligibility check fails for high LTI"""
        applicant_data = {
            "age": 35,
            "credit_score": 700,
            "dti_ratio": 0.45,
            "lti_ratio": 7.0,  # Exceeds 6.0 max
            "employment_type": "Salaried",
            "monthly_income": 60000
        }

        result = self.engine.check_eligibility(applicant_data)
        assert result is False

    def test_decision_includes_key_factors(self):
        """Test decision includes key decision factors"""
        applicant_data = {
            "age": 35,
            "credit_score": 750,
            "dti_ratio": 0.25,
            "lti_ratio": 2.5,
            "employment_type": "Salaried",
            "monthly_income": 75000,
            "loan_amount": 500000,
            "interest_rate": 8.5
        }

        result = self.engine.make_decision(applicant_data)
        assert len(result.key_decision_factors) > 0
        assert any("Credit" in factor for factor in result.key_decision_factors)
        assert any("DTI" in factor for factor in result.key_decision_factors)

    def test_decision_confidence_range(self):
        """Test decision confidence is in valid range"""
        applicant_data = {
            "age": 35,
            "credit_score": 750,
            "dti_ratio": 0.25,
            "lti_ratio": 2.5,
            "employment_type": "Salaried",
            "monthly_income": 75000,
            "loan_amount": 500000,
            "interest_rate": 8.5
        }

        result = self.engine.make_decision(applicant_data)
        assert 0 <= result.confidence_level <= 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
