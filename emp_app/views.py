from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.shortcuts import render, redirect, get_object_or_404
import os
from django.utils import timezone
from .models import Employee, Department, Role, Attendance, EmployeeRequest

# Create your views here.
@login_required(login_url='login')
def index(request):
    employee_count = Employee.objects.count()
    department_count = Department.objects.count()
    employees = Employee.objects.select_related('department', 'role').order_by('-id')[:5]
    today = timezone.localdate()
    attendance_today = Attendance.objects.filter(date=today)
    present_count = attendance_today.filter(status=Attendance.STATUS_PRESENT).count()
    attendance_rate = int((present_count / employee_count) * 100) if employee_count else 0

    return render(request, 'index.html', {
        'employee_count': employee_count,
        'department_count': department_count,
        'attendance_rate': attendance_rate,
        'employees': employees,
        'today': today,
    })

def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    message = ''
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            return redirect('home')
        message = 'Invalid username or password.'

    return render(request, 'login.html', {
        'message': message,
    })

def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    errors = {}
    form_data = {}
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        confirm_password = request.POST.get('confirm_password', '')

        form_data = {
            'username': username,
        }

        if not username:
            errors['username'] = 'Username is required.'
        elif User.objects.filter(username=username).exists():
            errors['username'] = 'This username is already taken.'

        if not password:
            errors['password'] = 'Password is required.'
        elif password != confirm_password:
            errors['password'] = 'Passwords do not match.'

        if not errors:
            user = User.objects.create_user(username=username, password=password)
            login(request, user)
            return redirect('home')

    return render(request, 'register.html', {
        'errors': errors,
        'form_data': form_data,
    })

def user_logout(request):
    logout(request)
    return redirect('login')


@login_required(login_url='login')
def all_employees(request):
    employees = Employee.objects.select_related('department', 'role').all()
    return render(request, 'all_employees.html', {
        'employees': employees,
    })


@login_required(login_url='login')
def add_employee(request):
    departments = Department.objects.all()
    roles = Role.objects.all()
    context = {
        'departments': departments,
        'roles': roles,
        'form_data': {},
        'errors': {},
        'message': '',
        'message_type': '',
    }

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        department_id = request.POST.get('department', '').strip()
        role_id = request.POST.get('role', '').strip()
        salary = request.POST.get('salary', '').strip()
        bonus = request.POST.get('bonus', '').strip()
        phone = request.POST.get('phone', '').strip()

        errors = {}

        if not first_name:
            errors['first_name'] = 'First name is required.'
        if not last_name:
            errors['last_name'] = 'Last name is required.'
        if not department_id:
            errors['department'] = 'Department is required.'
        if not role_id:
            errors['role'] = 'Role is required.'
        if not salary:
            errors['salary'] = 'Salary is required.'
        if not bonus:
            errors['bonus'] = 'Bonus is required.'
        if not phone:
            errors['phone'] = 'Phone is required.'

        department = None
        role = None
        if department_id:
            try:
                department = Department.objects.get(id=int(department_id))
            except (ValueError, Department.DoesNotExist):
                errors['department'] = 'Please select a valid department.'

        if role_id:
            try:
                role = Role.objects.get(id=int(role_id))
            except (ValueError, Role.DoesNotExist):
                errors['role'] = 'Please select a valid role.'

        salary_value = None
        bonus_value = None
        if salary:
            try:
                salary_value = float(salary)
            except ValueError:
                errors['salary'] = 'Salary must be a valid number.'
        if bonus:
            try:
                bonus_value = float(bonus)
            except ValueError:
                errors['bonus'] = 'Bonus must be a valid number.'

        context['form_data'] = {
            'first_name': first_name,
            'last_name': last_name,
            'department_id': department_id,
            'role_id': role_id,
            'salary': salary,
            'bonus': bonus,
            'phone': phone,
        }

        if errors:
            context['errors'] = errors
            context['message'] = 'Some fields are missing or invalid. Please fix the fields highlighted in red.'
            context['message_type'] = 'error'
        else:
            Employee.objects.create(
                first_name=first_name,
                last_name=last_name,
                department=department,
                role=role,
                salary=salary_value,
                bonus=bonus_value,
                phone=phone,
            )
            context['message'] = 'Added successfully.'
            context['message_type'] = 'success'
            context['form_data'] = {}

    return render(request, 'add_employee.html', context)


@login_required(login_url='login')
def view_employees(request):
    employees = Employee.objects.select_related('department', 'role').all()
    return render(request, 'view_employees.html', {
        'employees': employees,
    })


@login_required(login_url='login')
def dashboard(request):
    employee_count = Employee.objects.count()
    department_count = Department.objects.count()
    today = timezone.localdate()
    attendance_today = Attendance.objects.filter(date=today)
    present_count = attendance_today.filter(status=Attendance.STATUS_PRESENT).count()
    attendance_rate = int((present_count / employee_count) * 100) if employee_count else 0
    return render(request, 'dashboard.html', {
        'employee_count': employee_count,
        'department_count': department_count,
        'attendance_rate': attendance_rate,
        'today': today,
    })


@login_required(login_url='login')
def edit_employee(request, id):
    employee = get_object_or_404(Employee, id=id)
    departments = Department.objects.all()
    roles = Role.objects.all()
    errors = {}
    form_data = {
        'first_name': employee.first_name,
        'last_name': employee.last_name,
        'department_id': str(employee.department.id) if employee.department else '',
        'role_id': str(employee.role.id) if employee.role else '',
        'salary': str(employee.salary) if employee.salary is not None else '',
        'bonus': str(employee.bonus) if employee.bonus is not None else '',
        'phone': employee.phone,
    }
    message = ''
    message_type = ''

    if request.method == 'POST':
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        department_id = request.POST.get('department', '').strip()
        role_id = request.POST.get('role', '').strip()
        salary = request.POST.get('salary', '').strip()
        bonus = request.POST.get('bonus', '').strip()
        phone = request.POST.get('phone', '').strip()

        errors = {}
        if not first_name:
            errors['first_name'] = 'First name is required.'
        if not last_name:
            errors['last_name'] = 'Last name is required.'
        if not department_id:
            errors['department'] = 'Department is required.'
        if not role_id:
            errors['role'] = 'Role is required.'
        if not salary:
            errors['salary'] = 'Salary is required.'
        if not bonus:
            errors['bonus'] = 'Bonus is required.'
        if not phone:
            errors['phone'] = 'Phone is required.'

        department = None
        role = None
        if department_id:
            try:
                department = Department.objects.get(id=int(department_id))
            except (ValueError, Department.DoesNotExist):
                errors['department'] = 'Please select a valid department.'
        if role_id:
            try:
                role = Role.objects.get(id=int(role_id))
            except (ValueError, Role.DoesNotExist):
                errors['role'] = 'Please select a valid role.'

        salary_value = None
        bonus_value = None
        if salary:
            try:
                salary_value = float(salary)
            except ValueError:
                errors['salary'] = 'Salary must be a valid number.'
        if bonus:
            try:
                bonus_value = float(bonus)
            except ValueError:
                errors['bonus'] = 'Bonus must be a valid number.'

        form_data = {
            'first_name': first_name,
            'last_name': last_name,
            'department_id': department_id,
            'role_id': role_id,
            'salary': salary,
            'bonus': bonus,
            'phone': phone,
        }

        if not errors:
            employee.first_name = first_name
            employee.last_name = last_name
            employee.department = department
            employee.role = role
            employee.salary = salary_value
            employee.bonus = bonus_value
            employee.phone = phone
            employee.save()
            message = 'Employee updated successfully.'
            message_type = 'success'

    return render(request, 'edit_employee.html', {
        'employee': employee,
        'departments': departments,
        'roles': roles,
        'errors': errors,
        'form_data': form_data,
        'message': message,
        'message_type': message_type,
    })

@login_required(login_url='login')
def delete_employee(request, id):
    emp = Employee.objects.get(id=id)
    context = {'employee': emp}
    return render(request, 'delete_employee.html', context)

@login_required(login_url='login')
def departments(request):
    depts = Department.objects.all()
    context = {'departments': depts}
    return render(request, 'departments.html', context)

@login_required(login_url='login')
def reports(request):
    employees = Employee.objects.all()
    departments = Department.objects.all()
    roles = Role.objects.all()
    errors = {}
    form_data = {}
    report_result = None

    if request.method == 'POST':
        employee_name = request.POST.get('employee_name', '').strip()
        department_id = request.POST.get('department', '').strip()
        role_id = request.POST.get('role', '').strip()
        duration = request.POST.get('duration', 'weekly').strip()
        report_file = request.FILES.get('report_file')

        form_data = {
            'employee_name': employee_name,
            'department_id': department_id,
            'role_id': role_id,
            'duration': duration,
        }

        if department_id and not Department.objects.filter(id=department_id).exists():
            errors['department'] = 'Please select a valid department.'
        if role_id and not Role.objects.filter(id=role_id).exists():
            errors['role'] = 'Please select a valid role.'
        if duration not in ['weekly', 'monthly', 'quarterly']:
            errors['duration'] = 'Please select a valid duration.'
        if not report_file:
            errors['report_file'] = 'Please upload a report file.'
        else:
            ext = os.path.splitext(report_file.name)[1].lower()
            if ext not in ['.docx', '.pdf', '.ppt']:
                errors['report_file'] = 'Only .docx, .pdf, and .ppt files are allowed.'

        if not errors:
            selected_department = Department.objects.filter(id=department_id).first() if department_id else None
            selected_role = Role.objects.filter(id=role_id).first() if role_id else None
            report_result = {
                'employee_name': employee_name or 'All employees',
                'department': selected_department.name if selected_department else 'All departments',
                'role': selected_role.name if selected_role else 'All roles',
                'duration': duration.capitalize(),
                'file_name': report_file.name,
            }

    return render(request, 'reports.html', {
        'employees': employees,
        'departments': departments,
        'roles': roles,
        'errors': errors,
        'form_data': form_data,
        'report_result': report_result,
    })

@login_required(login_url='login')
def attendance(request):
    employees = Employee.objects.select_related('department', 'role').all()
    today = timezone.localdate()
    attendance_records = Attendance.objects.filter(date=today).select_related('employee')
    if request.method == 'POST':
        for employee in employees:
            status = request.POST.get(f'status_{employee.id}', Attendance.STATUS_ABSENT)
            Attendance.objects.update_or_create(
                employee=employee,
                date=today,
                defaults={'status': status},
            )
        return redirect('attendance')

    present_count = sum(1 for record in attendance_records if record.status == Attendance.STATUS_PRESENT)
    attendance_rate = int((present_count / employees.count()) * 100) if employees.count() else 0

    return render(request, 'attendance.html', {
        'employees': employees,
        'today': today,
        'attendance_records': attendance_records,
        'attendance_rate': attendance_rate,
    })


@login_required(login_url='login')
def requests(request):
    employees = Employee.objects.all()
    open_requests = EmployeeRequest.objects.filter(status=EmployeeRequest.STATUS_OPEN).order_by('-created_at')
    closed_requests = EmployeeRequest.objects.filter(status=EmployeeRequest.STATUS_CLOSED).order_by('-created_at')[:5]
    errors = {}
    form_data = {}

    if request.method == 'POST':
        employee_id = request.POST.get('employee', '').strip()
        title = request.POST.get('title', '').strip()
        description = request.POST.get('description', '').strip()
        status = request.POST.get('status', EmployeeRequest.STATUS_OPEN)

        form_data = {
            'employee_id': employee_id,
            'title': title,
            'description': description,
            'status': status,
        }

        if not employee_id:
            errors['employee'] = 'Select an employee.'
        if not title:
            errors['title'] = 'Request title is required.'

        employee_obj = None
        if employee_id:
            try:
                employee_obj = Employee.objects.get(id=int(employee_id))
            except (ValueError, Employee.DoesNotExist):
                errors['employee'] = 'Please select a valid employee.'

        if not errors:
            EmployeeRequest.objects.create(
                employee=employee_obj,
                title=title,
                description=description,
                status=status,
            )
            return redirect('requests')

    return render(request, 'requests.html', {
        'employees': employees,
        'open_requests': open_requests,
        'closed_requests': closed_requests,
        'errors': errors,
        'form_data': form_data,
    })
