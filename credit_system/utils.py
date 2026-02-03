import math
from datetime import datetime
from .models import Customer, Loan
from django.db.models import Sum

def calculate_credit_score(customer_id):
    customer = Customer.objects.get(customer_id=customer_id)
    loans = Loan.objects.filter(customer=customer)
    
    if customer.current_debt > customer.approved_limit:
        return 0
    
    if not loans.exists():
        return 50

    total_loans = loans.count()
    completed_loans = 0 
    
    score = 50 
    
    total_tenure = loans.aggregate(Sum('tenure'))['tenure__sum'] or 1
    total_paid = loans.aggregate(Sum('emis_paid_on_time'))['emis_paid_on_time'] or 0
    ratio = total_paid / total_tenure
    calc_score = int(ratio * 100)
    
    return min(calc_score, 100)

def calculate_monthly_installment(principal, rate, tenure_months):
    if rate == 0:
        return principal / tenure_months
        
    r_monthly = rate / 12 / 100
    n = tenure_months
    
    try:
        emi = principal * r_monthly * ((1 + r_monthly)**n) / (((1 + r_monthly)**n) - 1)
        return emi
    except ZeroDivisionError:
        return principal / n
