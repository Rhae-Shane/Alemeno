import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Alemeno2.settings')
django.setup()

from rest_framework.test import APIClient
from credit_system.models import Customer, Loan
from django.urls import reverse

def run_verification():
    print("--- Starting Verification ---")
    
    # 1. Check Data Ingestion
    c_count = Customer.objects.count()
    l_count = Loan.objects.count()
    print(f"Customers count: {c_count}")
    print(f"Loans count: {l_count}")
    
    if c_count == 0:
        print("WARNING: No customers found. Ingestion might have failed.")
    
    client = APIClient()
    
    # 2. Test Register
    print("\n--- Testing /register ---")
    reg_data = {
        "first_name": "Test",
        "last_name": "User",
        "age": 25,
        "monthly_income": 50000,
        "phone_number": 9999999999
    }
    response = client.post('/api/register', reg_data, format='json')
    print(f"Register Response: {response.status_code}")
    print(response.json())
    
    if response.status_code == 201:
        customer_id = response.json()['customer_id']
        
        # 3. Test Check Eligibility
        print(f"\n--- Testing /check-eligibility for customer {customer_id} ---")
        elig_data = {
            "customer_id": customer_id,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        response = client.post('/api/check-eligibility', elig_data, format='json')
        print(f"Eligibility Response: {response.status_code}")
        print(response.json())
        
        # 4. Test Create Loan
        print("\n--- Testing /create-loan ---")
        response = client.post('/api/create-loan', elig_data, format='json')
        print(f"Create Loan Response: {response.status_code}")
        print(response.json())
        
        if response.status_code == 201:
            loan_id = response.json()['loan_id']
            
            # 5. Test View Loan
            print(f"\n--- Testing /view-loan/{loan_id} ---")
            response = client.get(f'/api/view-loan/{loan_id}')
            print(f"View Loan Response: {response.status_code}")
            print(response.json())
            
            # 6. Test View Loans for Customer
            print(f"\n--- Testing /view-loans/{customer_id} ---")
            response = client.get(f'/api/view-loans/{customer_id}')
            print(f"View Customer Loans Response: {response.status_code}")
            print(response.json())

if __name__ == "__main__":
    try:
        run_verification()
    except Exception as e:
        print(f"Verification failed with error: {e}")
