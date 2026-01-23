import time
from django.core.management import call_command
from django.core.management.base import BaseCommand
from django.utils import timezone
from core.models import FinancialConfig # Import the model

class Command(BaseCommand):
    help = 'Runs the OfficeOps Agent in an infinite loop (Daemon Mode)'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE(f"🔄 Daemon started at {timezone.now()}"))
        
        while True:
            try:
                self.stdout.write("---------------------------------")
                
                # CHECK THE SWITCH
                config = FinancialConfig.objects.first()
                if not config or not config.agent_active:
                    self.stdout.write(self.style.WARNING("😴 AGENT IS OFF: Sleeping..."))
                else:
                    # Run the agent only if Active
                    call_command('run_agent')
                
                self.stdout.write("zzZ Agent sleeping for 60 seconds...")
                time.sleep(60) 
                
            except KeyboardInterrupt:
                self.stdout.write(self.style.WARNING("🛑 Daemon stopped by user"))
                break
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"🔥 Critical Daemon Error: {e}"))
                time.sleep(10)