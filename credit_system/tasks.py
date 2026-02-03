from celery import shared_task
import pandas as pd
from .models import Customer, Loan
from datetime import datetime
import os

@shared_task
def ingest_customer_data():
    file_path = 'customer_data.xlsx'
    if not os.path.exists(file_path):
        return f"File {file_path} not found."
    
    df = pd.read_excel(file_path)
    
    count = 0
    for _, row in df.iterrows():
        try:
            Customer.objects.update_or_create(
                customer_id=row.get('Customer ID', row.get('customer_id')),
                defaults={
                    'first_name': row.get('First Name', row.get('first_name')),
                    'last_name': row.get('Last Name', row.get('last_name')),
                    'phone_number': str(row.get('Phone Number', row.get('phone_number'))),
                    'age': row.get('Age', row.get('age', 0)), 
                    'monthly_salary': row.get('Monthly Salary', row.get('monthly_salary')),
                    'approved_limit': row.get('Approved Limit', row.get('approved_limit')),
                    'current_debt': row.get('Current Debt', row.get('current_debt', 0)),
                }
            )
            count += 1
        except Exception as e:
            print(f"Error processing customer row {row}: {e}")
            
    return f"Ingested {count} customers."

@shared_task
def ingest_loan_data():
    file_path = 'loan_data.xlsx'
    if not os.path.exists(file_path):
        return f"File {file_path} not found."
        
    df = pd.read_excel(file_path)
    
    count = 0
    for _, row in df.iterrows():
        try:
            loan_id = row.get('Loan ID', row.get('loan_id'))
            customer_id = row.get('Customer ID', row.get('customer_id'))
            
            try:
                customer = Customer.objects.get(customer_id=customer_id)
            except Customer.DoesNotExist:
                print(f"Customer {customer_id} not found for loan {loan_id}")
                continue

            Loan.objects.update_or_create(
                loan_id=loan_id,
                defaults={
                    'customer': customer,
                    'loan_amount': row.get('Loan Amount', row.get('loan_amount')),
                    'tenure': row.get('Tenure', row.get('tenure')),
                    'interest_rate': row.get('Interest Rate', row.get('interest_rate')),
                    'monthly_repayment': row.get('Monthly payment', row.get('monthly_repayment', row.get('Monthly Repayment'))),
                    'emis_paid_on_time': row.get('EMIs paid on Time', row.get('emis_paid_on_time')),
                    'start_date': row.get('Date of Approval', row.get('start_date', row.get('Start Date'))),
                    'end_date': row.get('End Date', row.get('end_date')),
                }
            )
            count += 1
        except Exception as e:
            print(f"Error processing loan row {row}: {e}")
            
    return f"Ingested {count} loans."
