"""Validated, all-or-nothing CSV ingestion for an individual account."""
import csv
import io

from django.db import transaction
from .models import Expense
from .serializers import ExpenseSerializer

MAX_CSV_BYTES = 1_000_000
MAX_CSV_ROWS = 5000


class ImportValidationError(ValueError):
    pass


def import_expenses(uploaded, user):
    if uploaded.size > MAX_CSV_BYTES:
        raise ImportValidationError('The file must be no larger than 1 MB.')
    try:
        decoded = uploaded.read(MAX_CSV_BYTES + 1).decode('utf-8-sig')
    except UnicodeDecodeError as exc:
        raise ImportValidationError('The file must be UTF-8 encoded.') from exc
    if len(decoded.encode('utf-8')) > MAX_CSV_BYTES:
        raise ImportValidationError('The file must be no larger than 1 MB.')
    reader = csv.DictReader(io.StringIO(decoded, newline=''), strict=True)
    required = {'date', 'description', 'amount', 'category'}
    try:
        headers = reader.fieldnames or []
        if len(headers) != len(set(headers)) or set(headers) != required:
            raise ImportValidationError('CSV headers must be date, description, amount, category (exactly once each).')
        items = []
        for line, row in enumerate(reader, start=2):
            if line > MAX_CSV_ROWS + 1:
                raise ImportValidationError('The file may contain at most 5,000 rows.')
            if None in row or any(value is None for value in row.values()):
                raise ImportValidationError(f'Row {line} has the wrong number of columns.')
            serializer = ExpenseSerializer(data=row)
            if not serializer.is_valid():
                detail = '; '.join(f'{field}: {", ".join(str(message) for message in messages)}'
                                   for field, messages in serializer.errors.items())
                raise ImportValidationError(f'Row {line}: {detail}')
            items.append(Expense(user=user, **serializer.validated_data))
    except csv.Error as exc:
        raise ImportValidationError(f'Invalid CSV: {exc}') from exc
    if not items:
        raise ImportValidationError('The file contains no expense rows.')
    with transaction.atomic():
        Expense.objects.bulk_create(items)
    return len(items)
