from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from datetime import timedelta
from django.db.models import Count
from .models import LeaveRequest, LeaveBalance  # Ensure LeaveBalance is imported
from .forms import LeaveApplyForm
# Import the custom decorator for strict role enforcement
from .decorators import group_required


# Utility function to calculate business days (excluding weekends)
def calculate_business_days(start_date, end_date):
    """Calculates the number of days excluding weekends."""
    if start_date > end_date:
        return 0

    day_count = 0
    current_date = start_date
    while current_date <= end_date:
        # Check if the day is not a Saturday (5) or Sunday (6)
        if current_date.weekday() < 5:
            day_count += 1
        current_date += timedelta(days=1)
    return day_count


# 1. Centralized Post-Login Redirect (used by LOGIN_REDIRECT_URL)
@login_required
def role_redirect(request):
    """Redirects user to the correct dashboard based on Group membership."""
    # Note: Superuser access is handled within the group_required decorator logic as well
    if request.user.groups.filter(name='Admins').exists() or request.user.is_superuser:
        return redirect('manage-leaves')
    elif request.user.groups.filter(name='Employees').exists():
        return redirect('my-leaves')
    # Fallback to login if user has no assigned role
    return redirect('login')


# 2. Base Home Page (optional, but good for simple base URL routing)
# NOTE: This view is only needed if you point the root URL (path('', views.home)) to it.
@login_required
def home(request):
    """Redirects based on standard Django is_staff flag for quick routing."""
    if request.user.is_staff:
        return redirect('manage-leaves')
    return redirect('my-leaves')


# ------------------------------ EMPLOYEE FUNCTIONALITY ------------------------------

# @group_required ensures only members of 'Employees' or 'Admins' can access
@login_required
@group_required(['Employees', 'Admins'])
def apply_leave(request):
    form = LeaveApplyForm(request.POST or None)
    if form.is_valid():
        leave = form.save(commit=False)
        leave.employee = request.user
        leave.save()
        return redirect('my-leaves')
    return render(request, 'employee/apply_leave.html', {'form': form})


@login_required
@group_required(['Employees', 'Admins'])
def my_leaves(request):
    leaves = LeaveRequest.objects.filter(employee=request.user).order_by('-applied_at')

    # Fetch/Create the employee's leave balance
    balance, created = LeaveBalance.objects.get_or_create(employee=request.user)

    context = {
        'leaves': leaves,
        'balance': balance
    }
    return render(request, 'employee/my_leaves.html', context)


# ------------------------------ ADMIN FUNCTIONALITY ------------------------------

@login_required
@group_required('Admins')  # STRICTLY Admin access enforced by the decorator
def manage_leaves(request):
    # The 'if not request.user.is_staff' check is now removed/handled by the decorator

    leaves = LeaveRequest.objects.filter(status='Pending').select_related('employee')

    # Fetch all employee balances needed for the table display
    balance_map = {b.employee_id: b for b in LeaveBalance.objects.all()}

    context = {
        'leaves': leaves,
        'balance_map': balance_map
    }
    return render(request, 'admin/manage_leaves.html', context)


@login_required
@group_required('Admins')  # STRICTLY Admin access enforced by the decorator
def update_leave_status(request, leave_id, action):
    # The 'if not request.user.is_staff' check is now removed/handled by the decorator

    leave = get_object_or_404(LeaveRequest, id=leave_id)

    # Deduction Logic: Only run if approving a pending request
    if action == "approve" and leave.status == "Pending":

        days_taken = calculate_business_days(leave.start_date, leave.end_date)

        # Get the employee's balance
        try:
            balance = LeaveBalance.objects.get(employee=leave.employee)
        except LeaveBalance.DoesNotExist:
            return redirect('manage-leaves')

        balance_field = f"{leave.leave_type.lower()}_balance"
        current_balance = getattr(balance, balance_field)

        # Check if balance is sufficient before final approval
        if current_balance >= days_taken:
            setattr(balance, balance_field, current_balance - days_taken)
            balance.save()
            leave.status = "Approved"
        else:
            # Auto-reject due to insufficient balance
            leave.status = "Rejected"
            leave.reason += f"\n[AUTO-REJECTED]: Insufficient balance ({current_balance} days remain) for {leave.leave_type}."

    elif action == "reject":
        leave.status = "Rejected"

    leave.save()
    return redirect('manage-leaves')


# 6. Admin: Leave Reporting
@login_required
@group_required('Admins')
def leave_report(request):
    # Total Leave Requests by status: Counts how many leaves are Pending, Approved, Rejected
    status_counts = LeaveRequest.objects.values('status').annotate(total=Count('status')).order_by('status')

    # Total Leave Requests by type: Counts how many leaves are Annual, Casual, Sick
    type_counts = LeaveRequest.objects.values('leave_type').annotate(total=Count('leave_type')).order_by('leave_type')

    # Total Approved Requests count (for a quick overall metric)
    total_approved_requests = LeaveRequest.objects.filter(status='Approved').count()

    # Count the number of users in the 'Employees' group (for employee headcount)
    total_employees = request.user.groups.filter(
        name='Employees').first().user_set.count() if request.user.groups.filter(name='Employees').exists() else 0

    context = {
        'status_counts': status_counts,
        'type_counts': type_counts,
        'total_approved_requests': total_approved_requests,
        'total_employees': total_employees,
    }
    return render(request, 'admin/leave_report.html', context)