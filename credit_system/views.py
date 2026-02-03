from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from .models import Customer, Loan
from .serializers import CustomerSerializer, LoanSerializer
from .utils import calculate_credit_score, calculate_monthly_installment
from django.db.models import Sum
from datetime import datetime, timedelta

class RegisterView(APIView):
    def post(self, request):
        data = request.data
        monthly_salary = data.get('monthly_income')
        if not monthly_salary:
            return Response({'error': 'monthly_income is required'}, status=status.HTTP_400_BAD_REQUEST)
        
        raw_limit = 36 * int(monthly_salary)
        approved_limit = round(raw_limit / 100000) * 100000
        
        customer_data = {
            'first_name': data.get('first_name'),
            'last_name': data.get('last_name'),
            'age': data.get('age'),
            'monthly_salary': int(monthly_salary),
            'phone_number': str(data.get('phone_number')),
            'approved_limit': approved_limit,
            'current_debt': 0
        }
        
        serializer = CustomerSerializer(data=customer_data)
        if serializer.is_valid():
            customer = serializer.save()
            response_data = serializer.data
            response_data['name'] = f"{customer.first_name} {customer.last_name}"
            response_data['monthly_income'] = customer.monthly_salary
            response_data.pop('monthly_salary', None)
            response_data.pop('first_name', None)
            response_data.pop('last_name', None)
            response_data.pop('current_debt', None)
            response_data['monthly_income'] = int(monthly_salary)
            return Response(response_data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

class CheckEligibilityView(APIView):
    def post(self, request):
        customer_id = request.data.get('customer_id')
        loan_amount = float(request.data.get('loan_amount', 0))
        interest_rate = float(request.data.get('interest_rate', 0))
        tenure = int(request.data.get('tenure', 0))
        
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
            
        credit_score = calculate_credit_score(customer_id)
        
        approved = False
        corrected_interest_rate = interest_rate
        
        if credit_score > 50:
            approved = True
        elif 50 >= credit_score > 30:
            if interest_rate < 12:
                corrected_interest_rate = 12.0
            approved = True
        elif 30 >= credit_score > 10:
            if interest_rate < 16:
                corrected_interest_rate = 16.0
            approved = True
        else:
            approved = False
            
        current_loans = Loan.objects.filter(customer=customer, end_date__gt=datetime.now().date())
        total_current_emis = current_loans.aggregate(Sum('monthly_repayment'))['monthly_repayment__sum'] or 0
        
        if total_current_emis > (customer.monthly_salary * 0.5):
            approved = False
            
        monthly_installment = calculate_monthly_installment(loan_amount, corrected_interest_rate, tenure)
        
        return Response({
            'customer_id': customer_id,
            'approval': approved,
            'interest_rate': interest_rate,
            'corrected_interest_rate': corrected_interest_rate,
            'tenure': tenure,
            'monthly_installment': monthly_installment
        })

class CreateLoanView(APIView):
    def post(self, request):
        customer_id = request.data.get('customer_id')
        loan_amount = float(request.data.get('loan_amount', 0))
        interest_rate = float(request.data.get('interest_rate', 0))
        tenure = int(request.data.get('tenure', 0))
        
        try:
            customer = Customer.objects.get(customer_id=customer_id)
        except Customer.DoesNotExist:
            return Response({'error': 'Customer not found'}, status=status.HTTP_404_NOT_FOUND)
            
        credit_score = calculate_credit_score(customer_id)
        
        message = "Loan approved"
        outcome = True
        corrected_interest_rate = interest_rate
        
        if credit_score > 50:
            pass
        elif 50 >= credit_score > 30:
            if interest_rate < 12:
                corrected_interest_rate = 12.0
        elif 30 >= credit_score > 10:
            if interest_rate < 16:
                corrected_interest_rate = 16.0
        else:
            outcome = False
            message = "Credit score too low"
            
        if outcome:
            temp_monthly_installment = calculate_monthly_installment(loan_amount, corrected_interest_rate, tenure)
            
            current_loans = Loan.objects.filter(customer=customer, end_date__gt=datetime.now().date())
            total_current_emis = current_loans.aggregate(Sum('monthly_repayment'))['monthly_repayment__sum'] or 0
            
            if (total_current_emis + temp_monthly_installment) > (customer.monthly_salary * 0.5):
                outcome = False
                message = "New total EMI exceeds 50% of monthly income"
            
        if outcome:
            monthly_installment = temp_monthly_installment
            loan = Loan.objects.create(
                customer=customer,
                loan_amount=loan_amount,
                tenure=tenure,
                interest_rate=corrected_interest_rate,
                monthly_repayment=monthly_installment,
                start_date=datetime.now().date(),
                end_date=datetime.now().date() + timedelta(days=tenure*30),
                emis_paid_on_time=0
            )
            return Response({
                'loan_id': loan.loan_id,
                'customer_id': customer_id,
                'loan_approved': True,
                'message': message,
                'monthly_installment': monthly_installment
            }, status=status.HTTP_201_CREATED)
        else:
            return Response({
                'loan_id': None,
                'customer_id': customer_id,
                'loan_approved': False,
                'message': message,
                'monthly_installment': 0.0
            }, status=status.HTTP_200_OK)

class LoanDetailView(generics.RetrieveAPIView):
    queryset = Loan.objects.all()
    serializer_class = LoanSerializer
    lookup_field = 'loan_id'
    
    def retrieve(self, request, *args, **kwargs):
        try:
            instance = self.get_object()
        except:
             return Response({'error': 'Loan not found'}, status=status.HTTP_404_NOT_FOUND)
        customer = instance.customer
        return Response({
            'loan_id': instance.loan_id,
            'customer': {
                'id': customer.customer_id,
                'first_name': customer.first_name,
                'last_name': customer.last_name,
                'phone_number': customer.phone_number,
                'age': customer.age 
            },
            'loan_amount': instance.loan_amount,
            'interest_rate': instance.interest_rate,
            'monthly_installment': instance.monthly_repayment,
            'tenure': instance.tenure
        })

class CustomerLoansView(generics.ListAPIView):
    serializer_class = LoanSerializer
    
    def get_queryset(self):
        customer_id = self.kwargs['customer_id']
        return Loan.objects.filter(customer__customer_id=customer_id)
        
    def list(self, request, *args, **kwargs):
        queryset = self.get_queryset()
        data = []
        for loan in queryset:
            months_passed = (datetime.now().date() - loan.start_date).days // 30
            repayments_left = max(0, loan.tenure - months_passed)
            
            data.append({
                'loan_id': loan.loan_id,
                'loan_amount': loan.loan_amount,
                'interest_rate': loan.interest_rate,
                'monthly_installment': loan.monthly_repayment,
                'repayments_left': repayments_left
            })
        return Response(data)
