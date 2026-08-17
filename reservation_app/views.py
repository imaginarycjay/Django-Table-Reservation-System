import json
from django.http import JsonResponse, HttpResponseBadRequest, HttpResponseNotFound
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.shortcuts import get_object_or_404, redirect
from django.forms.models import model_to_dict

from .models import (
    Customer,
    TableCategory,
    Table,
    ReservationStatus,
    Reservation,
    Payment,
    AuditLog,
)
from .forms import (
    CustomerForm,
    TableCategoryForm,
    TableForm,
    ReservationStatusForm,
    ReservationForm,
    PaymentForm,
)


def _parse_request_data(request):
    """Helper to parse data from either JSON or URL-encoded form data."""
    if request.content_type == 'application/json':
        try:
            return json.loads(request.body.decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            return {}
    return request.POST.dict() or request.POST


@require_http_methods(["GET"])
def index(request):
    """Redirect landing page directly to Django Admin."""
    return redirect('admin:index')


@require_http_methods(["GET"])
def api_root(request):
    """API directory endpoint providing links to all available endpoints."""
    return JsonResponse({
        'message': 'Django Table Reservation System API',
        'endpoints': {
            'admin': '/admin/',
            'customers': '/customers/',
            'table_categories': '/table-categories/',
            'tables': '/tables/',
            'reservation_statuses': '/reservation-statuses/',
            'reservations': '/reservations/',
            'payments': '/payments/',
            'audit_logs': '/audit-logs/',
        }
    })


# --------------------------------------------------------------------------
# Customer Views
# --------------------------------------------------------------------------

@require_http_methods(["GET"])
def customer_list(request):
    customers = Customer.objects.all()
    data = [
        {
            'id': c.id,
            'first_name': c.first_name,
            'last_name': c.last_name,
            'email': c.email,
            'phone': c.phone,
            'created_at': c.created_at.isoformat(),
            'updated_at': c.updated_at.isoformat(),
        }
        for c in customers
    ]
    return JsonResponse({'customers': data}, safe=False)


@require_http_methods(["GET"])
def customer_detail(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    return JsonResponse({
        'id': customer.id,
        'first_name': customer.first_name,
        'last_name': customer.last_name,
        'email': customer.email,
        'phone': customer.phone,
        'created_at': customer.created_at.isoformat(),
        'updated_at': customer.updated_at.isoformat(),
    })


@csrf_exempt
@require_http_methods(["POST"])
def customer_create(request):
    data = _parse_request_data(request)
    form = CustomerForm(data)
    if form.is_valid():
        customer = form.save()
        return JsonResponse({
            'message': 'Customer created successfully.',
            'customer': {
                'id': customer.id,
                'first_name': customer.first_name,
                'last_name': customer.last_name,
                'email': customer.email,
                'phone': customer.phone,
            }
        }, status=201)
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "PUT", "PATCH"])
def customer_update(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    data = _parse_request_data(request)
    form = CustomerForm(data, instance=customer)
    if form.is_valid():
        customer = form.save()
        return JsonResponse({
            'message': 'Customer updated successfully.',
            'customer': {
                'id': customer.id,
                'first_name': customer.first_name,
                'last_name': customer.last_name,
                'email': customer.email,
                'phone': customer.phone,
            }
        })
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "DELETE"])
def customer_delete(request, pk):
    customer = get_object_or_404(Customer, pk=pk)
    customer_id = customer.id
    customer.delete()
    return JsonResponse({'message': f'Customer #{customer_id} deleted successfully.'})


# --------------------------------------------------------------------------
# Table Category Views
# --------------------------------------------------------------------------

@require_http_methods(["GET"])
def table_category_list(request):
    categories = TableCategory.objects.all()
    data = [
        {
            'id': cat.id,
            'name': cat.name,
            'description': cat.description,
            'created_at': cat.created_at.isoformat(),
            'updated_at': cat.updated_at.isoformat(),
        }
        for cat in categories
    ]
    return JsonResponse({'table_categories': data}, safe=False)


@require_http_methods(["GET"])
def table_category_detail(request, pk):
    category = get_object_or_404(TableCategory, pk=pk)
    return JsonResponse({
        'id': category.id,
        'name': category.name,
        'description': category.description,
        'created_at': category.created_at.isoformat(),
        'updated_at': category.updated_at.isoformat(),
    })


@csrf_exempt
@require_http_methods(["POST"])
def table_category_create(request):
    data = _parse_request_data(request)
    form = TableCategoryForm(data)
    if form.is_valid():
        category = form.save()
        return JsonResponse({
            'message': 'Table Category created successfully.',
            'table_category': {
                'id': category.id,
                'name': category.name,
                'description': category.description,
            }
        }, status=201)
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "PUT", "PATCH"])
def table_category_update(request, pk):
    category = get_object_or_404(TableCategory, pk=pk)
    data = _parse_request_data(request)
    form = TableCategoryForm(data, instance=category)
    if form.is_valid():
        category = form.save()
        return JsonResponse({
            'message': 'Table Category updated successfully.',
            'table_category': {
                'id': category.id,
                'name': category.name,
                'description': category.description,
            }
        })
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "DELETE"])
def table_category_delete(request, pk):
    category = get_object_or_404(TableCategory, pk=pk)
    cat_id = category.id
    category.delete()
    return JsonResponse({'message': f'Table Category #{cat_id} deleted successfully.'})


# --------------------------------------------------------------------------
# Table Views
# --------------------------------------------------------------------------

@require_http_methods(["GET"])
def table_list(request):
    tables = Table.objects.select_related('category').all()
    data = [
        {
            'id': t.id,
            'category': t.category.name if t.category else None,
            'category_id': t.category_id,
            'table_number': t.table_number,
            'capacity': t.capacity,
            'location': t.location,
            'is_active': t.is_active,
            'created_at': t.created_at.isoformat(),
            'updated_at': t.updated_at.isoformat(),
        }
        for t in tables
    ]
    return JsonResponse({'tables': data}, safe=False)


@require_http_methods(["GET"])
def table_detail(request, pk):
    table = get_object_or_404(Table.objects.select_related('category'), pk=pk)
    return JsonResponse({
        'id': table.id,
        'category': table.category.name if table.category else None,
        'category_id': table.category_id,
        'table_number': table.table_number,
        'capacity': table.capacity,
        'location': table.location,
        'is_active': table.is_active,
        'created_at': table.created_at.isoformat(),
        'updated_at': table.updated_at.isoformat(),
    })


@csrf_exempt
@require_http_methods(["POST"])
def table_create(request):
    data = _parse_request_data(request)
    form = TableForm(data)
    if form.is_valid():
        table = form.save()
        return JsonResponse({
            'message': 'Table created successfully.',
            'table': {
                'id': table.id,
                'table_number': table.table_number,
                'capacity': table.capacity,
                'location': table.location,
                'is_active': table.is_active,
            }
        }, status=201)
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "PUT", "PATCH"])
def table_update(request, pk):
    table = get_object_or_404(Table, pk=pk)
    data = _parse_request_data(request)
    form = TableForm(data, instance=table)
    if form.is_valid():
        table = form.save()
        return JsonResponse({
            'message': 'Table updated successfully.',
            'table': {
                'id': table.id,
                'table_number': table.table_number,
                'capacity': table.capacity,
                'location': table.location,
                'is_active': table.is_active,
            }
        })
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "DELETE"])
def table_delete(request, pk):
    table = get_object_or_404(Table, pk=pk)
    tbl_id = table.id
    table.delete()
    return JsonResponse({'message': f'Table #{tbl_id} deleted successfully.'})


# --------------------------------------------------------------------------
# Reservation Status Views
# --------------------------------------------------------------------------

@require_http_methods(["GET"])
def reservation_status_list(request):
    statuses = ReservationStatus.objects.all()
    data = [
        {
            'id': s.id,
            'name': s.name,
            'description': s.description,
            'is_active': s.is_active,
            'created_at': s.created_at.isoformat(),
            'updated_at': s.updated_at.isoformat(),
        }
        for s in statuses
    ]
    return JsonResponse({'reservation_statuses': data}, safe=False)


@csrf_exempt
@require_http_methods(["POST"])
def reservation_status_create(request):
    data = _parse_request_data(request)
    form = ReservationStatusForm(data)
    if form.is_valid():
        status_obj = form.save()
        return JsonResponse({
            'message': 'Reservation Status created successfully.',
            'reservation_status': {
                'id': status_obj.id,
                'name': status_obj.name,
                'description': status_obj.description,
                'is_active': status_obj.is_active,
            }
        }, status=201)
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "PUT", "PATCH"])
def reservation_status_update(request, pk):
    status_obj = get_object_or_404(ReservationStatus, pk=pk)
    data = _parse_request_data(request)
    form = ReservationStatusForm(data, instance=status_obj)
    if form.is_valid():
        status_obj = form.save()
        return JsonResponse({
            'message': 'Reservation Status updated successfully.',
            'reservation_status': {
                'id': status_obj.id,
                'name': status_obj.name,
                'description': status_obj.description,
                'is_active': status_obj.is_active,
            }
        })
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "DELETE"])
def reservation_status_delete(request, pk):
    status_obj = get_object_or_404(ReservationStatus, pk=pk)
    status_id = status_obj.id
    status_obj.delete()
    return JsonResponse({'message': f'Reservation Status #{status_id} deleted successfully.'})


# --------------------------------------------------------------------------
# Reservation Views
# --------------------------------------------------------------------------

@require_http_methods(["GET"])
def reservation_list(request):
    qs = Reservation.objects.select_related('customer', 'table', 'status').all()

    # Filtering by customer
    customer_id = request.GET.get('customer') or request.GET.get('customer_id')
    if customer_id:
        qs = qs.filter(customer_id=customer_id)

    # Filtering by date
    reservation_date = request.GET.get('date') or request.GET.get('reservation_date')
    if reservation_date:
        qs = qs.filter(reservation_date=reservation_date)

    data = [
        {
            'id': r.id,
            'customer_id': r.customer_id,
            'customer_name': str(r.customer),
            'table_id': r.table_id,
            'table_number': r.table.table_number,
            'reservation_date': r.reservation_date.isoformat(),
            'start_time': r.start_time.strftime('%H:%M:%S'),
            'end_time': r.end_time.strftime('%H:%M:%S'),
            'guests': r.guests,
            'status': r.status.name,
            'notes': r.notes,
            'created_at': r.created_at.isoformat(),
            'updated_at': r.updated_at.isoformat(),
        }
        for r in qs
    ]
    return JsonResponse({'reservations': data}, safe=False)


@require_http_methods(["GET"])
def reservation_detail(request, pk):
    r = get_object_or_404(
        Reservation.objects.select_related('customer', 'table', 'status'),
        pk=pk
    )
    return JsonResponse({
        'id': r.id,
        'customer_id': r.customer_id,
        'customer_name': str(r.customer),
        'table_id': r.table_id,
        'table_number': r.table.table_number,
        'reservation_date': r.reservation_date.isoformat(),
        'start_time': r.start_time.strftime('%H:%M:%S'),
        'end_time': r.end_time.strftime('%H:%M:%S'),
        'guests': r.guests,
        'status': r.status.name,
        'notes': r.notes,
        'created_at': r.created_at.isoformat(),
        'updated_at': r.updated_at.isoformat(),
    })


@csrf_exempt
@require_http_methods(["POST"])
def reservation_create(request):
    data = _parse_request_data(request)
    form = ReservationForm(data)
    if form.is_valid():
        reservation = form.save()
        
        # Programmatic Audit Log record creation
        performed_by = request.user.username if getattr(request, 'user', None) and request.user.is_authenticated else 'System/User'
        AuditLog.objects.create(
            reservation=reservation,
            action='RESERVATION_CREATED',
            performed_by=performed_by,
            details=f"Reservation created for {reservation.customer} on {reservation.reservation_date} for {reservation.guests} guests."
        )

        return JsonResponse({
            'message': 'Reservation created successfully.',
            'reservation': {
                'id': reservation.id,
                'customer': str(reservation.customer),
                'table': reservation.table.table_number,
                'reservation_date': reservation.reservation_date.isoformat(),
                'start_time': reservation.start_time.strftime('%H:%M:%S'),
                'end_time': reservation.end_time.strftime('%H:%M:%S'),
                'guests': reservation.guests,
                'status': reservation.status.name,
            }
        }, status=201)
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "PUT", "PATCH"])
def reservation_update(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    data = _parse_request_data(request)
    form = ReservationForm(data, instance=reservation)
    if form.is_valid():
        reservation = form.save()

        # Programmatic Audit Log record creation
        performed_by = request.user.username if getattr(request, 'user', None) and request.user.is_authenticated else 'System/User'
        AuditLog.objects.create(
            reservation=reservation,
            action='RESERVATION_UPDATED',
            performed_by=performed_by,
            details=f"Reservation #{reservation.id} updated. Current status: {reservation.status.name}, Guests: {reservation.guests}."
        )

        return JsonResponse({
            'message': 'Reservation updated successfully.',
            'reservation': {
                'id': reservation.id,
                'customer': str(reservation.customer),
                'table': reservation.table.table_number,
                'reservation_date': reservation.reservation_date.isoformat(),
                'start_time': reservation.start_time.strftime('%H:%M:%S'),
                'end_time': reservation.end_time.strftime('%H:%M:%S'),
                'guests': reservation.guests,
                'status': reservation.status.name,
            }
        })
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "DELETE"])
def reservation_cancel(request, pk):
    reservation = get_object_or_404(Reservation, pk=pk)
    
    # Try to set status to CANCELLED if exists in lookup table
    cancelled_status = ReservationStatus.objects.filter(name__iexact='CANCELLED').first()
    if cancelled_status:
        reservation.status = cancelled_status
        reservation.save()
        action = 'RESERVATION_CANCELLED'
        details = f"Reservation #{reservation.id} status changed to CANCELLED."
    else:
        action = 'RESERVATION_DELETED'
        details = f"Reservation #{reservation.id} cancelled/deleted."
        reservation.delete()

    performed_by = request.user.username if getattr(request, 'user', None) and request.user.is_authenticated else 'System/User'
    if action == 'RESERVATION_CANCELLED':
        AuditLog.objects.create(
            reservation=reservation,
            action=action,
            performed_by=performed_by,
            details=details
        )
    return JsonResponse({'message': f'Reservation #{pk} has been cancelled/deleted.'})


# --------------------------------------------------------------------------
# Payment Views
# --------------------------------------------------------------------------

@require_http_methods(["GET"])
def payment_list(request):
    qs = Payment.objects.select_related('reservation').all()
    
    # Support retrieving payments associated with a reservation
    reservation_id = request.GET.get('reservation') or request.GET.get('reservation_id')
    if reservation_id:
        qs = qs.filter(reservation_id=reservation_id)

    data = [
        {
            'id': p.id,
            'reservation_id': p.reservation_id,
            'amount': str(p.amount),
            'payment_method': p.payment_method,
            'payment_status': p.payment_status,
            'paid_at': p.paid_at.isoformat() if p.paid_at else None,
            'transaction_ref': p.transaction_ref,
            'created_at': p.created_at.isoformat(),
            'updated_at': p.updated_at.isoformat(),
        }
        for p in qs
    ]
    return JsonResponse({'payments': data}, safe=False)


@require_http_methods(["GET"])
def payment_detail(request, pk):
    p = get_object_or_404(Payment.objects.select_related('reservation'), pk=pk)
    return JsonResponse({
        'id': p.id,
        'reservation_id': p.reservation_id,
        'amount': str(p.amount),
        'payment_method': p.payment_method,
        'payment_status': p.payment_status,
        'paid_at': p.paid_at.isoformat() if p.paid_at else None,
        'transaction_ref': p.transaction_ref,
        'created_at': p.created_at.isoformat(),
        'updated_at': p.updated_at.isoformat(),
    })


@csrf_exempt
@require_http_methods(["POST"])
def payment_create(request):
    data = _parse_request_data(request)
    form = PaymentForm(data)
    if form.is_valid():
        payment = form.save()
        return JsonResponse({
            'message': 'Payment created successfully.',
            'payment': {
                'id': payment.id,
                'reservation_id': payment.reservation_id,
                'amount': str(payment.amount),
                'payment_status': payment.payment_status,
            }
        }, status=201)
    return JsonResponse({'errors': form.errors}, status=400)


@csrf_exempt
@require_http_methods(["POST", "PUT", "PATCH"])
def payment_update(request, pk):
    payment = get_object_or_404(Payment, pk=pk)
    data = _parse_request_data(request)
    form = PaymentForm(data, instance=payment)
    if form.is_valid():
        payment = form.save()
        return JsonResponse({
            'message': 'Payment updated successfully.',
            'payment': {
                'id': payment.id,
                'reservation_id': payment.reservation_id,
                'amount': str(payment.amount),
                'payment_status': payment.payment_status,
            }
        })
    return JsonResponse({'errors': form.errors}, status=400)


# --------------------------------------------------------------------------
# Audit Log Views
# --------------------------------------------------------------------------

@require_http_methods(["GET"])
def audit_log_list(request):
    qs = AuditLog.objects.select_related('reservation').all()
    
    # Allow audit logs to be filtered by reservation
    reservation_id = request.GET.get('reservation') or request.GET.get('reservation_id')
    if reservation_id:
        qs = qs.filter(reservation_id=reservation_id)

    data = [
        {
            'id': log.id,
            'reservation_id': log.reservation_id,
            'action': log.action,
            'performed_by': log.performed_by,
            'action_time': log.action_time.isoformat(),
            'details': log.details,
        }
        for log in qs
    ]
    return JsonResponse({'audit_logs': data}, safe=False)


@require_http_methods(["GET"])
def audit_log_detail(request, pk):
    log = get_object_or_404(AuditLog.objects.select_related('reservation'), pk=pk)
    return JsonResponse({
        'id': log.id,
        'reservation_id': log.reservation_id,
        'action': log.action,
        'performed_by': log.performed_by,
        'action_time': log.action_time.isoformat(),
        'details': log.details,
    })
