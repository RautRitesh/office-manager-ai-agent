from django.core.management.base import BaseCommand
# UPDATED IMPORT PATH to point to your new utils folder:
from utils.agent.graph import app 

class Command(BaseCommand):
    help = 'Wakes up the OfficeOps AI Agent.'

    def handle(self, *args, **kwargs):
        self.stdout.write(self.style.NOTICE('🤖 AGENT: Waking up (from utils/agent)...'))
        
        initial_state = {"orders": [], "logs": []}
        
        try:
            # Invoke LangGraph
            result = app.invoke(initial_state)
            
            # Print the Agent's "Thought Log"
            self.stdout.write(self.style.SUCCESS("\n--- 📝 AGENT REPORT ---"))
            for log in result.get("logs", []):
                if "❌" in log or "⚠️" in log:
                    self.stdout.write(self.style.ERROR(log))
                elif "💰" in log or "✅" in log:
                    self.stdout.write(self.style.SUCCESS(log))
                else:
                    self.stdout.write(log)
                    
            self.stdout.write(self.style.SUCCESS("\n🤖 AGENT: Cycle complete."))
            
        except Exception as e:
            self.stdout.write(self.style.ERROR(f"CRITICAL FAILURE: {e}"))