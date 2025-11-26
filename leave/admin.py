from django.contrib import admin
from .models import LeaveRequest, LeaveBalance # <-- Import LeaveBalance

@admin.register(LeaveRequest)
class LeaveRequestAdmin(admin.ModelAdmin):
    # ... (existing configuration) ...
    pass # Keep the existing LeaveRequestAdmin class

@admin.register(LeaveBalance) # <-- New registration
class LeaveBalanceAdmin(admin.ModelAdmin):
    list_display = ('employee', 'sick_balance', 'casual_balance', 'annual_balance')
    search_fields = ('employee__username',)