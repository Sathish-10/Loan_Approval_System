"""
Loan Application Processor Service
Handles loan application processing and decision generation
"""

from datetime import datetime
from typing import Dict, Any, Optional
import asyncio
import logging

from backend.core.decision_engine import LoanDecisionEngine
from backend.core.financial_calculator import FinancialCalculator
from backend.schemas import LoanApplicationRequest

logger = logging.getLogger(__name__)


class LoanProcessorService:
    """Service for processing loan applications and generating decisions"""

    def __init__(self):
        self.decision_engine = LoanDecisionEngine()
        self.financial_calc = FinancialCalculator()

    def calculate_financial_metrics(self, request: LoanApplicationRequest) -> Dict[str, float]:
        """Calculate all financial metrics for applicant"""
        monthly_emi = self.financial_calc.calculate_monthly_emi(
            request.loan_amount,
            request.interest_rate,
            request.tenure_months,
        )

        existing_liabilities_monthly = request.existing_liabilities / 12
        dti_ratio = self.financial_calc.calculate_debt_to_income_ratio(
            request.monthly_income,
            existing_liabilities_monthly,
            monthly_emi,
        )

        lti_ratio = self.financial_calc.calculate_loan_to_income_ratio(
            request.loan_amount,
            request.monthly_income,
        )

        return {
            "monthly_emi": round(monthly_emi, 2),
            "debt_to_income_ratio": round(dti_ratio, 2),
            "loan_to_income_ratio": round(lti_ratio, 2),
            "dti_ratio": dti_ratio,  # Used for decision engine
            "lti_ratio": lti_ratio,  # Used for decision engine
        }

    def get_credit_score_category(self, credit_score: int) -> str:
        """Get credit score category"""
        if credit_score >= 750:
            return "Excellent"
        elif credit_score >= 700:
            return "Good"
        elif credit_score >= 650:
            return "Fair"
        else:
            return "Poor"

    async def process_application(
        self,
        request: LoanApplicationRequest,
    ) -> Dict[str, Any]:
        """
        Process loan application and generate decision.

        Args:
            request: LoanApplicationRequest with applicant data

        Returns:
            Dict with approval decision and metrics
        """
        try:
            # Calculate financial metrics
            metrics = self.calculate_financial_metrics(request)

            # Prepare data for decision engine
            applicant_data = {
                "applicant_id": request.applicant_id,
                "age": request.age,
                "monthly_income": request.monthly_income,
                "employment_type": request.employment_type.value,
                "credit_score": request.credit_score,
                "location": request.location.value,
                "loan_amount": request.loan_amount,
                "tenure_months": request.tenure_months,
                "interest_rate": request.interest_rate,
                "existing_liabilities": request.existing_liabilities,
                "dti_ratio": metrics["dti_ratio"],
                "lti_ratio": metrics["lti_ratio"],
            }

            # Run decision engine in executor to avoid blocking
            loop = asyncio.get_event_loop()
            decision_result = await loop.run_in_executor(
                None, self.decision_engine.make_decision, applicant_data
            )

            # Format response
            response = {
                "applicant_id": request.applicant_id,
                "approval_decision": {
                    "status": decision_result.decision,
                    "score": decision_result.risk_score / 100,
                    "recommendation": decision_result.explanation,
                    "is_eligible": decision_result.is_eligible,
                    "confidence": decision_result.confidence_level,
                    "ineligibility_reasons": [],
                },
                "metrics": {
                    "monthly_emi": metrics["monthly_emi"],
                    "debt_to_income_ratio": metrics["debt_to_income_ratio"],
                    "loan_to_income_ratio": metrics["loan_to_income_ratio"],
                    "credit_score_category": self.get_credit_score_category(
                        request.credit_score
                    ),
                },
                "decision_type": "FAST",
                "processing_time_ms": 0,
                "timestamp": datetime.utcnow().isoformat(),
            }

            logger.info(
                f"Application processed: {request.applicant_id} "
                f"(Decision: {decision_result.decision})"
            )

            return response

        except Exception as e:
            logger.error(f"Error processing application {request.applicant_id}: {str(e)}")
            raise
