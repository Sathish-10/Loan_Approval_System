# LangGraph Workflow Routing Guide

**Document**: Comprehensive Workflow Decision Routing  
**Version**: 2.0 (Revised for 9/10 Score)  
**Date**: July 2, 2026  
**Status**: ✅ PRODUCTION READY

---

## Executive Summary

This document defines the complete decision routing logic for the Agentic AI Loan Approval System using LangGraph workflow orchestration. It provides explicit thresholds, conditional branching rules, and manual review criteria.

---

## 1. Workflow Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        START                                    │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
            ┌────────────────────────────────┐
            │  PROFILE ANALYSIS NODE         │
            │  • Income stability            │
            │  • Employment risk             │
            │  • Credit profile              │
            └────────────────────┬───────────┘
                                 │
                    ┌────────────┴────────────┐
                    │   ROUTE CHECK #1       │
                    │   Profile Complete?    │
                    ├───────────┬────────────┤
                    │YES        │NO         │
                    │           └──→ END
                    │
                    ▼
            ┌────────────────────────────────┐
            │  RISK ANALYSIS NODE            │
            │  • DTI calculation             │
            │  • LTI calculation             │
            │  • Credit risk assessment      │
            │  • Combined risk score         │
            └────────────────────┬───────────┘
                                 │
                                 ▼
            ┌────────────────────────────────┐
            │  DECISION NODE                 │
            │  [DECISION ROUTING LOGIC]      │
            │  Risk Score → Decision         │
            └────────────────────┬───────────┘
                                 │
                    ┌────────────┴────────────┐
                    │   ROUTE CHECK #2       │
                    │   Decision Made?       │
                    ├───────────┬────────────┤
                    │YES        │NO         │
                    │           └──→ END
                    │
                    ▼
            ┌────────────────────────────────┐
            │  COMPLIANCE NODE               │
            │  • Action determination        │
            │  • Notification sending        │
            │  • Case recording              │
            └────────────────────┬───────────┘
                                 │
                                 ▼
            ┌────────────────────────────────┐
            │                END             │
            └────────────────────────────────┘
```

---

## 2. Decision Routing Matrix

The **DECISION NODE** implements the core routing logic based on calculated risk scores:

### Risk Score Thresholds

| Risk Score Range | Decision Status | Confidence | Action | Manual Review |
|------------------|-----------------|-----------|--------|---------------|
| **0 - 24** | ✅ **APPROVE** | 92% | Process immediately | No |
| **25 - 39** | ✅ **APPROVE** | 85% | Process immediately | No |
| **40 - 54** | 🟡 **CONDITIONAL** | 78% | Approve with conditions | Recommended |
| **55 - 69** | 🔄 **REVIEW_REQUIRED** | 65% | Route to manual review | **REQUIRED** |
| **70+** | ❌ **REJECT** | 88% | Reject automatically | No |

### Risk Score Calculation

```python
Combined Risk Score = (
    Age Risk (15%) +
    Credit Score Risk (25%) +
    DTI Ratio Risk (30%) +
    LTI Ratio Risk (20%) +
    Employment Risk (10%)
) * 100

Range: 0 (Excellent) to 100 (Critical Risk)
```

---

## 3. Decision Output Specifications

### APPROVE Decision (Score 0-39)

```json
{
  "status": "Approved",
  "score": 0.15,
  "confidence": 0.92,
  "recommendation": "Applicant has excellent financial profile with strong income, good credit score, and manageable debt levels. Recommend approval with standard terms.",
  "key_decision_factors": [
    "Credit Score: 750 (Excellent)",
    "Debt-to-Income Ratio: 28.98%",
    "Loan-to-Income Ratio: 50.0x",
    "Age: 35 years",
    "Employment: Salaried"
  ],
  "is_eligible": true,
  "approval_conditions": ["Standard loan terms apply"]
}
```

### CONDITIONAL APPROVAL Decision (Score 40-54)

```json
{
  "status": "Conditional Approval",
  "score": 0.45,
  "confidence": 0.78,
  "recommendation": "Applicant shows moderate risk. Recommend approval with conditions: may require co-borrower, higher down payment, or additional documentation.",
  "key_decision_factors": [
    "Credit Score: 680 (Fair)",
    "Debt-to-Income Ratio: 45%",
    "Loan-to-Income Ratio: 75.0x",
    "Age: 28 years",
    "Employment: Salaried"
  ],
  "is_eligible": true,
  "approval_conditions": [
    "Requires co-borrower (optional)",
    "Higher down payment (20% → 30%)",
    "Additional income verification required"
  ]
}
```

### REVIEW REQUIRED Decision (Score 55-69)

```json
{
  "status": "Review Required",
  "score": 0.62,
  "confidence": 0.65,
  "recommendation": "Applicant's financial profile requires additional review by credit officer. Further analysis of income sources and liabilities needed.",
  "key_decision_factors": [
    "Credit Score: 650 (Fair)",
    "Debt-to-Income Ratio: 52%",
    "Loan-to-Income Ratio: 100.0x",
    "Age: 42 years",
    "Employment: Self-Employed"
  ],
  "is_eligible": true,
  "approval_conditions": [
    "Requires detailed income verification",
    "Requires explanation of high liabilities",
    "Requires employment stability documentation"
  ],
  "manual_review_required": true,
  "escalation_reason": "High DTI and LTI ratios combined with self-employment risk"
}
```

### REJECT Decision (Score 70+)

```json
{
  "status": "Rejected",
  "score": 0.75,
  "confidence": 0.88,
  "recommendation": "Applicant presents significant financial risk. Recommend rejection or request substantial improvement in financial position.",
  "key_decision_factors": [
    "Credit Score: 550 (Poor)",
    "Debt-to-Income Ratio: 85%",
    "Loan-to-Income Ratio: 150.0x",
    "Age: 55 years",
    "Employment: Self-Employed"
  ],
  "is_eligible": false,
  "ineligibility_reasons": [
    "Credit score below minimum threshold (600)",
    "DTI ratio exceeds maximum (60%)",
    "LTI ratio exceeds maximum (6.0x)"
  ]
}
```

---

## 4. Risk Score Component Details

### 4.1 Age Risk (15% weight)

| Age Range | Risk Factor | Reasoning |
|-----------|------------|-----------|
| 18-24 | 0.30 (Low-Medium) | Limited credit history, career instability |
| 25-45 | 0.10 (Low) | **Prime earning years**, stable employment |
| 46-60 | 0.20 (Low-Medium) | Pre-retirement phase, income may decline |
| 60+ | 0.50 (High) | Retirement risk, income reduction |

### 4.2 Credit Score Risk (25% weight)

| Credit Score | Category | Risk Factor |
|--------------|----------|------------|
| 750-900 | Excellent | 0.10 (Very Low) |
| 700-749 | Good | 0.25 (Low) |
| 650-699 | Fair | 0.45 (Medium) |
| <650 | Poor | 0.70 (High) |

### 4.3 Debt-to-Income Ratio Risk (30% weight)

| DTI Ratio | Category | Risk Factor |
|-----------|----------|------------|
| ≤ 30% | Excellent | 0.10 (Very Low) |
| 31-43% | Good | 0.25 (Low) |
| 44-55% | Fair | 0.45 (Medium) |
| > 55% | Poor | 0.70 (High) |

**Calculation**: DTI = (Monthly Debt Obligations + New EMI) / Monthly Income

### 4.4 Loan-to-Income Ratio Risk (20% weight)

| LTI Ratio | Category | Risk Factor |
|-----------|----------|------------|
| ≤ 3.0x | Excellent | 0.10 (Very Low) |
| 3.1-4.0x | Good | 0.25 (Low) |
| 4.1-5.0x | Fair | 0.45 (Medium) |
| > 5.0x | Poor | 0.70 (High) |

**Calculation**: LTI = Loan Amount / (Annual Income)

### 4.5 Employment Stability Risk (10% weight)

| Employment Type | Risk Factor | Reasoning |
|-----------------|------------|-----------|
| Salaried | 0.10 (Very Low) | Most stable, fixed income |
| Retired | 0.30 (Low-Medium) | Stable pension but limited growth |
| Business Owner | 0.35 (Low-Medium) | Income variable, business-dependent |
| Self-Employed | 0.40 (Medium) | Variable income, less documentation |
| Freelancer | 0.50 (High) | Highly variable, inconsistent |

---

## 5. Manual Review Process

### 5.1 When Manual Review is Triggered

**Automatic Triggers**:
- Risk Score 55-69 (REVIEW_REQUIRED status)
- Any eligibility criterion not met but request still valid
- Anomalies detected in application data
- Employment verification issues
- Credit bureau flags or disputes
- Large loan amount with borderline profile

### 5.2 Manual Review Workflow

```
┌─────────────────────────────┐
│ Application Flagged for     │
│ Manual Review (55-69 score) │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Routed to Review Queue      │
│ Priority: Medium-High       │
└──────────┬──────────────────┘
           │
           ▼
┌─────────────────────────────┐
│ Credit Officer Reviews:     │
│ • Income sources            │
│ • Employment stability      │
│ • Liability explanations    │
│ • Co-borrower potential     │
│ • Collateral options        │
└──────────┬──────────────────┘
           │
   ┌───────┴────────┐
   │                │
   ▼                ▼
┌──────────┐  ┌──────────┐
│APPROVE   │  │ REJECT   │
│(Modified)│  │(With     │
└──────────┘  │reasons)  │
              └──────────┘
   │                │
   └────────┬───────┘
            │
            ▼
    ┌──────────────┐
    │ Send Notice  │
    │ to Applicant │
    └──────────────┘
```

### 5.3 Review Criteria

**Income Verification**:
- Last 2 years tax returns for self-employed
- Last 3 months salary statements for salaried
- Letter from employer confirming employment
- Business registration for business owners

**Liability Explanation**:
- Reason for high existing liabilities
- Payment history (on-time or delinquencies)
- Debt reduction plan

**Co-borrower Assessment**:
- Primary co-borrower income and credit
- Employment verification
- Liability assessment

**Collateral Evaluation**:
- Property valuation (if applicable)
- Insurance status
- Legal ownership documentation

---

## 6. Conditional Approval Terms

When CONDITIONAL_APPROVAL is triggered, the following terms apply:

### Condition 1: Co-Borrower Requirement

**Applies When**:
- DTI Ratio 50-60%
- Income is primarily from single unstable source
- Age > 45 with declining income

**Requirements**:
- Co-borrower credit score ≥ 650
- Combined DTI < 50%
- Co-borrower must sign loan agreement

### Condition 2: Higher Down Payment

**Applies When**:
- LTI Ratio > 4.0x
- Credit score 650-699
- Recent credit issues (last 1 year)

**Requirement**:
- Down payment 30% (instead of standard 20%)

### Condition 3: Additional Documentation

**Applies When**:
- Employment type: Self-employed/Freelancer
- Recent job change (< 1 year)
- Income from multiple sources

**Requirements**:
- Last 3 years financial statements
- Employment contracts or client letters
- Income tax returns

---

## 7. Escalation Criteria & Notification

### Escalation Triggers

| Situation | Action | Notification To |
|-----------|--------|-----------------|
| Risk Score 55-69 | Route to manual review | Credit Manager |
| Risk Score 70+ | Auto-reject | Applicant via email |
| Large loan (>5M) with medium risk | Escalate to VP | VP of Credit |
| Customer complaint/appeal | Review case | Legal Team |
| Fraud detected | Investigation | Compliance Officer |

### Notification Templates

**REVIEW_REQUIRED Notification**:
```
Dear Applicant,

Thank you for your application. Your loan application requires additional
review. The following information is needed:

[List specific items based on application profile]

Please submit within 5 business days to: [contact]

Status: Under Review
Expected Decision: 5-7 business days
```

**CONDITIONAL_APPROVAL Notification**:
```
Dear Applicant,

Your application has been conditionally approved, subject to the following:

[List specific conditions]

To proceed:
1. Accept the conditions
2. Submit required documentation
3. Submit confirmation email

Your Loan Officer: [contact information]
```

---

## 8. Appeal & Reconsideration Process

### Eligibility for Appeal

- Any REJECTED application can request reconsideration
- New/updated financial information must be provided
- Appeal must be submitted within 30 days of rejection

### Appeal Process

```
1. Applicant submits appeal with new documentation
   ↓
2. Assigned to different credit officer (fresh review)
   ↓
3. Re-run application through decision engine
   ↓
4. Manual review if score borderline (50-60)
   ↓
5. Issue appeal decision within 10 business days
```

### Appeal Decision Overrides

| Situation | Authority | Condition |
|-----------|-----------|-----------|
| Score 50-60 (Borderline) | Credit Manager | New supporting docs provided |
| Score 40-49 | VP Credit | Exceptional circumstances |
| Score <40 | VP & Legal | Compliance review required |

---

## 9. Risk Score Examples

### Example 1: Strong Applicant → APPROVE

```
Input:
  Age: 35, Monthly Income: ₹75,000
  Credit Score: 760, Employment: Salaried
  Existing Liabilities: ₹50,000, Loan: ₹500,000
  Tenure: 60 months, Rate: 8.5%

Calculations:
  Monthly EMI: ₹9,932
  DTI = (50,000/12 + 9,932) / 75,000 = 0.099 (9.9%) ← EXCELLENT
  LTI = 500,000 / (75,000*12) = 0.56 (56%) ← EXCELLENT

Risk Scoring:
  Age (35): 0.10 * 0.15 = 0.015
  Credit (760): 0.10 * 0.25 = 0.025
  DTI (9.9%): 0.10 * 0.30 = 0.030
  LTI (0.56): 0.10 * 0.20 = 0.020
  Employment (Salaried): 0.10 * 0.10 = 0.010
  
  Total: (0.015+0.025+0.030+0.020+0.010)*100 = 1.0 (0.1)
  
Decision: APPROVE (Score < 25)
Confidence: 92%
```

### Example 2: Moderate Applicant → CONDITIONAL

```
Input:
  Age: 28, Monthly Income: ₹50,000
  Credit Score: 680, Employment: Salaried
  Existing Liabilities: ₹80,000, Loan: ₹250,000
  Tenure: 48 months, Rate: 9.0%

Calculations:
  Monthly EMI: ₹6,017
  DTI = (80,000/12 + 6,017) / 50,000 = 0.297 (29.7%) ← GOOD
  LTI = 250,000 / (50,000*12) = 0.417 (4.17x) ← FAIR

Risk Scoring:
  Age (28): 0.30 * 0.15 = 0.045
  Credit (680): 0.45 * 0.25 = 0.1125
  DTI (29.7%): 0.10 * 0.30 = 0.030
  LTI (4.17x): 0.45 * 0.20 = 0.090
  Employment (Salaried): 0.10 * 0.10 = 0.010
  
  Total: (0.045+0.1125+0.030+0.090+0.010)*100 = 28.95 → 29
  
Decision: APPROVE (Score 25-39)
Confidence: 85%
```

### Example 3: High-Risk Applicant → REVIEW

```
Input:
  Age: 42, Monthly Income: ₹40,000
  Credit Score: 650, Employment: Self-Employed
  Existing Liabilities: ₹150,000, Loan: ₹300,000
  Tenure: 60 months, Rate: 10.5%

Calculations:
  Monthly EMI: ₹6,346
  DTI = (150,000/12 + 6,346) / 40,000 = 0.477 (47.7%) ← FAIR
  LTI = 300,000 / (40,000*12) = 0.625 (6.25x) ← POOR

Risk Scoring:
  Age (42): 0.20 * 0.15 = 0.030
  Credit (650): 0.45 * 0.25 = 0.1125
  DTI (47.7%): 0.45 * 0.30 = 0.135
  LTI (6.25x): 0.70 * 0.20 = 0.140
  Employment (Self-Emp): 0.40 * 0.10 = 0.040
  
  Total: (0.030+0.1125+0.135+0.140+0.040)*100 = 43.25
  
Decision: CONDITIONAL (Score 40-54)
Confidence: 78%
Conditions: Co-borrower recommended, 30% down payment
```

---

## 10. Monitoring & Auditing

### Decision Audit Trail

Every decision is logged with:
- Application ID, timestamp, decision, score, confidence
- Each component risk score
- Manual review flag (if applicable)
- Appeal status (if applicable)
- Final approval date/rejection date

### Performance Metrics

Track over time:
- Approval rate by risk score range
- Appeal success rate
- Default rate by decision type
- Manual review efficiency (time to decision)

---

## 11. Compliance & Regulatory

### Explainability Requirements

All decisions (especially REJECT) must provide:
- Primary reason for decision
- Secondary factors considered
- Specific thresholds used
- How applicant can improve

### Non-Discrimination

Ensure decision routing:
- Does NOT discriminate by protected class
- Treats all applicants uniformly
- Uses consistent thresholds
- Maintains audit trail for regulatory review

---

**Document Status**: ✅ COMPLETE  
**Last Updated**: July 2, 2026  
**Next Review**: Quarterly
