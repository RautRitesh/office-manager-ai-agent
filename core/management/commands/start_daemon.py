import time
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone

class Command(BaseCommand):
    help = 'Runs the OfficeOps Agent in an infinite loop (Daemon Mode)'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE(f"🔄 Daemon started at {timezone.now()}"))
        
        while True:
            try:
                self.stdout.write("---------------------------------")
                # Run the agent
                call_command('run_agent')
                
                # Sleep for 60 seconds (or 1 hour in production)
                self.stdout.write("zzZ Agent sleeping for 60 seconds...")
                time.sleep(60) 
                
            except KeyboardInterrupt:
                self.stdout.write(self.style.WARNING("🛑 Daemon stopped by user"))
                break
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"🔥 Critical Daemon Error: {e}"))
                time.sleep(10) # Wait a bit before retrying so we don't spam errors