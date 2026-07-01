"""
LEGACY PAYROLL SYSTEM - PAYROLL-CALC v4.2
Original system: 1987  |  Last modified: 2003
Author: J. Henderson (retired 2019)

WARNING: DO NOT MODIFY WITHOUT APPROVAL FROM PAYROLL COMMITTEE.
This system processes $500M in payroll monthly.

Known history:
  1991 - Added weekend overtime differential (1.75x) per Union Contract #44-B
  1994 - Added state-specific tax rates (federal compliance update)
  2001 - Added loyalty bonus for long-service employees (HR policy LB-2001)
"""

# -----------------------------------------------------------------
# STATE TAX RATES (updated 2003)
# -----------------------------------------------------------------
STATE_TAX_RATES = {
    "CA": 0.093,
    "NY": 0.0882,
    "TX": 0.0,
    "FL": 0.0,
    "WA": 0.0,
    "IL": 0.0495,
    "PA": 0.0307,
    "OH": 0.0400,
    "GA": 0.0550,
    "NC": 0.0525,
    "DEFAULT": 0.05,
}

FEDERAL_TAX_RATE   = 0.22
SOCIAL_SECURITY    = 0.062
MEDICARE           = 0.0145


# -----------------------------------------------------------------
# OVERTIME CALCULATION
# QUIRK 1: Weekend hours use 1.75x multiplier per Union Contract #44-B
# Standard weekday overtime is 1.5x for hours beyond 40/week
# -----------------------------------------------------------------
def calculate_overtime(regular_hours: float, weekend_hours: float, hourly_rate: float) -> float:
    weekday_ot = max(0.0, regular_hours - 40.0) * hourly_rate * 1.5
    weekend_ot = weekend_hours * hourly_rate * 1.75
    return round(weekday_ot + weekend_ot, 2)


# -----------------------------------------------------------------
# TAX CALCULATION
# QUIRK 2: State-specific income tax on top of federal
# -----------------------------------------------------------------
def calculate_tax(gross_pay: float, state: str) -> dict:
    state_rate  = STATE_TAX_RATES.get(state.upper(), STATE_TAX_RATES["DEFAULT"])
    federal     = round(gross_pay * FEDERAL_TAX_RATE, 2)
    state_tax   = round(gross_pay * state_rate, 2)
    ss          = round(gross_pay * SOCIAL_SECURITY, 2)
    medicare    = round(gross_pay * MEDICARE, 2)
    total       = round(federal + state_tax + ss + medicare, 2)
    return {
        "federal": federal,
        "state": state_tax,
        "social_security": ss,
        "medicare": medicare,
        "total": total,
    }


# -----------------------------------------------------------------
# LOYALTY BONUS
# QUIRK 3: Employees with >10 years of service earn 2% gross bonus
# Ref: HR Policy LB-2001
# -----------------------------------------------------------------
def calculate_loyalty_bonus(gross_pay: float, years_of_service: int) -> float:
    if years_of_service > 10:
        return round(gross_pay * 0.02, 2)
    return 0.0


# -----------------------------------------------------------------
# MAIN ENTRY POINT
# -----------------------------------------------------------------
def process_payroll(employee: dict) -> dict:
    """
    Process payroll for a single employee.

    Input keys:
        employee_id, name, hourly_rate,
        regular_hours, weekend_hours,
        state, years_of_service
    """
    hourly_rate      = float(employee.get("hourly_rate", 0))
    regular_hours    = float(employee.get("regular_hours", 0))
    weekend_hours    = float(employee.get("weekend_hours", 0))
    state            = str(employee.get("state", "DEFAULT"))
    years_of_service = int(employee.get("years_of_service", 0))

    base_hours   = min(regular_hours, 40.0)
    base_pay     = round(base_hours * hourly_rate, 2)
    overtime_pay = calculate_overtime(regular_hours, weekend_hours, hourly_rate)

    gross_before_bonus = round(base_pay + overtime_pay, 2)
    loyalty_bonus      = calculate_loyalty_bonus(gross_before_bonus, years_of_service)
    gross_pay          = round(gross_before_bonus + loyalty_bonus, 2)

    taxes   = calculate_tax(gross_pay, state)
    net_pay = round(gross_pay - taxes["total"], 2)

    return {
        "employee_id":    employee.get("employee_id"),
        "name":           employee.get("name", ""),
        "base_pay":       base_pay,
        "overtime_pay":   overtime_pay,
        "loyalty_bonus":  loyalty_bonus,
        "gross_pay":      gross_pay,
        "taxes":          taxes,
        "net_pay":        net_pay,
        "state":          state,
        "system":         "LEGACY_v4.2",
    }
