from django.test import TestCase
from rest_framework.test import APIClient
from rest_framework import status
from .models import Customer, Loan
from .utils import calculate_credit_score

class CreditSystemTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.customer_data = {
            "first_name": "Unit",
            "last_name": "Test",
            "age": 30,
            "monthly_income": 50000,
            "phone_number": "1234567890"
        }
        self.response = self.client.post('/api/register', self.customer_data, format='json')
        self.customer_id = self.response.data['customer_id']

    def test_register_customer(self):
        self.assertEqual(self.response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(self.response.data['approved_limit'], 1800000)

    def test_register_invalid_data(self):
        data = {"first_name": "Incomplete"}
        response = self.client.post('/api/register', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    def test_check_eligibility(self):
        data = {
            "customer_id": self.customer_id,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        response = self.client.post('/api/check-eligibility', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertTrue(response.data['approval'])

    def test_create_loan(self):
        data = {
            "customer_id": self.customer_id,
            "loan_amount": 100000,
            "interest_rate": 12,
            "tenure": 12
        }
        response = self.client.post('/api/create-loan', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(response.data['loan_approved'])
        self.assertIsNotNone(response.data['loan_id'])

    def test_create_loan_rejection_high_emi(self):
        data = {
            "customer_id": self.customer_id,
            "loan_amount": 1000000,
            "interest_rate": 10,
            "tenure": 2
        }
        response = self.client.post('/api/create-loan', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertFalse(response.data['loan_approved'])
        self.assertIn("exceeds", response.data['message'])

    def test_view_loan(self):
        loan = Loan.objects.create(
            customer_id=self.customer_id,
            loan_amount=50000,
            tenure=12,
            interest_rate=10,
            monthly_repayment=4500,
            start_date='2023-01-01',
            end_date='2024-01-01'
        )
        response = self.client.get(f'/api/view-loan/{loan.loan_id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['loan_id'], loan.loan_id)

    def test_view_loan_not_found(self):
        response = self.client.get('/api/view-loan/999999')
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_view_customer_loans(self):
        Loan.objects.create(
            customer_id=self.customer_id,
            loan_amount=50000,
            tenure=12,
            interest_rate=10,
            monthly_repayment=4500,
            start_date='2023-01-01',
            end_date='2024-01-01'
        )
        response = self.client.get(f'/api/view-loans/{self.customer_id}')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
