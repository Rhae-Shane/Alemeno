import os
import django
import pandas as pd

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'Alemeno2.settings')
django.setup()

from credit_system.models import Customer, Loan

def ingest():
    print("Ingesting customers...")
    try:
        df = pd.read_excel('customer_data.xlsx')
        print(f"Read {len(df)} customers.")
        print(f"Columns: {df.columns.tolist()}")
        
        count = 0
        for i, row in df.iterrows():
            try:
                # Map columns flexibly
                c_id = row.get('Customer ID')
                f_name = row.get('First Name')
                l_name = row.get('Last Name')
                phone = row.get('Phone Number')
                salary = row.get('Monthly Salary')
                limit = row.get('Approved Limit')
                debt = row.get('Current Debt', 0)
                age = row.get('Age', 0) # Handle missing Age
                
                Customer.objects.update_or_create(
                    customer_id=c_id,
                    defaults={
                        'first_name': f_name,
                        'last_name': l_name,
                        'phone_number': str(phone),
                        'monthly_salary': salary,
                        'approved_limit': limit,
                        'current_debt': debt,
                        'age': age
                    }
                )
                count += 1
                if count % 100 == 0:
                    print(f"Processed {count} customers...")
            except Exception as e:
                print(f"Error row {i}: {e}")
        print(f"Done. Ingested {count} customers.")
    except Exception as e:
        print(f"Failed to read customer file: {e}")

    print("Ingesting loans...")
    try:
        df = pd.read_excel('loan_data.xlsx')
        print(f"Read {len(df)} loans.")
        count = 0
        for i, row in df.iterrows():
            try:
                l_id = row.get('Loan ID')
                c_id = row.get('Customer ID')
                amount = row.get('Loan Amount')
                tenure = row.get('Tenure')
                rate = row.get('Interest Rate')
                monthly = row.get('Monthly payment')
                paid_ontime = row.get('EMIs paid on Time')
                start = row.get('Date of Approval')
                end = row.get('End Date')
                
                # Validation
                if pd.isna(c_id): continue
                
                try:
                    customer = Customer.objects.get(customer_id=c_id)
                except Customer.DoesNotExist:
                    print(f"Customer {c_id} not found.")
                    continue
                    
                Loan.objects.update_or_create(
                    loan_id=l_id,
                    defaults={
                        'customer': customer,
                        'loan_amount': amount,
                        'tenure': tenure,
                        'interest_rate': rate,
                        'monthly_repayment': monthly,
                        'emis_paid_on_time': paid_ontime,
                        'start_date': start,
                        'end_date': end
                    }
                )
                count += 1
            except Exception as e:
                print(f"Error loan row {i}: {e}")
        print(f"Done. Ingested {count} loans.")
    except Exception as e:
        print(f"Failed to read loan file: {e}")

if __name__ == "__main__":
    ingest()
