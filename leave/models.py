import uuid
from django.db import models
from django.contrib.auth.models import User


# --- LeaveRequest Model (Must be present and spelled correctly) ---
class LeaveRequest(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    employee = models.ForeignKey(User, on_delete=models.CASCADE)

    LEAVE_TYPES = (
        ('Sick', 'Sick Leave'),
        ('Casual', 'Casual Leave'),
        ('Annual', 'Annual Leave'),
    )
    leave_type = models.CharField(max_length=20, choices=LEAVE_TYPES)
    start_date = models.DateField()
    end_date = models.DateField()
    reason = models.TextField()

    STATUS = (
        ('Pending', 'Pending'),
        ('Approved', 'Approved'),
        ('Rejected', 'Rejected'),
    )
    status = models.CharField(max_length=20, choices=STATUS, default='Pending')
    applied_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employee.username} - {self.id}"


# --- LeaveBalance Model (Also needed for the admin.py import) ---
class LeaveBalance(models.Model):
    employee = models.OneToOneField(User, on_delete=models.CASCADE, primary_key=True)

    sick_balance = models.DecimalField(max_digits=5, decimal_places=1, default=10.0, verbose_name="Sick Leave Balance")
    casual_balance = models.DecimalField(max_digits=5, decimal_places=1, default=12.0,
                                         verbose_name="Casual Leave Balance")
    annual_balance = models.DecimalField(max_digits=5, decimal_places=1, default=15.0,
                                         verbose_name="Annual Leave Balance")

    def __str__(self):
        return f"Balance for {self.employee.username}"

    class Meta:
        verbose_name_plural = "Leave Balances"