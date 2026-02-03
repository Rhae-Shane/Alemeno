from django.core.management.base import BaseCommand
from credit_system.tasks import ingest_customer_data, ingest_loan_data

class Command(BaseCommand):
    help = 'Trigger ingestion tasks'

    def handle(self, *args, **kwargs):
        self.stdout.write("Triggering customer ingestion...")
        ingest_customer_data.delay()
        self.stdout.write("Triggering loan ingestion...")
        ingest_loan_data.delay()
        self.stdout.write(self.style.SUCCESS("Tasks triggered successfully."))
