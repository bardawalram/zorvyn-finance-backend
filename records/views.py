from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from rest_framework.permissions import IsAuthenticated

from .models import FinancialRecord
from .serializers import RecordSerializer, RecordCreateSerializer


class RecordListCreateView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        # admin can see all records, others see only their own
        if user.role == 'admin':
            records = FinancialRecord.objects.filter(is_deleted=False)
        else:
            records = FinancialRecord.objects.filter(user=user, is_deleted=False)

        # filtering based on query params
        record_type = request.query_params.get('type')
        category = request.query_params.get('category')
        date_from = request.query_params.get('date_from')
        date_to = request.query_params.get('date_to')

        if record_type:
            records = records.filter(type=record_type)

        if category:
            records = records.filter(category=category)

        if date_from:
            records = records.filter(record_date__gte=date_from)

        if date_to:
            records = records.filter(record_date__lte=date_to)

        # pagination - manually doing it for now
        page = int(request.query_params.get('page', 1))
        page_size = 10
        start = (page - 1) * page_size
        end = start + page_size

        total = records.count()
        records = records[start:end]

        serializer = RecordSerializer(records, many=True)
        return Response({
            'count': total,
            'page': page,
            'results': serializer.data
        })

    def post(self, request):
        user = request.user

        # viewers cannot create records
        if user.role == 'viewer':
            return Response(
                {'error': 'You do not have permission to create records'},
                status=status.HTTP_403_FORBIDDEN
            )

        serializer = RecordCreateSerializer(data=request.data)
        if serializer.is_valid():
            record = serializer.save(user=user)
            return Response(RecordSerializer(record).data, status=status.HTTP_201_CREATED)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


class RecordDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get_record(self, pk, user):
        try:
            if user.role == 'admin':
                record = FinancialRecord.objects.get(pk=pk, is_deleted=False)
            else:
                record = FinancialRecord.objects.get(pk=pk, user=user, is_deleted=False)
            return record
        except FinancialRecord.DoesNotExist:
            return None

    def get(self, request, pk):
        record = self.get_record(pk, request.user)
        if not record:
            return Response({'error': 'Record not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = RecordSerializer(record)
        return Response(serializer.data)

    def put(self, request, pk):
        user = request.user

        if user.role == 'viewer':
            return Response(
                {'error': 'Viewers cannot update records'},
                status=status.HTTP_403_FORBIDDEN
            )

        record = self.get_record(pk, user)
        if not record:
            return Response({'error': 'Record not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = RecordCreateSerializer(record, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(RecordSerializer(record).data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def patch(self, request, pk):
        user = request.user

        if user.role == 'viewer':
            return Response(
                {'error': 'Viewers cannot update records'},
                status=status.HTTP_403_FORBIDDEN
            )

        record = self.get_record(pk, user)
        if not record:
            return Response({'error': 'Record not found'}, status=status.HTTP_404_NOT_FOUND)

        serializer = RecordCreateSerializer(record, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(RecordSerializer(record).data)

        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def delete(self, request, pk):
        # only admin can delete
        if request.user.role != 'admin':
            return Response(
                {'error': 'Only admins can delete records'},
                status=status.HTTP_403_FORBIDDEN
            )

        record = self.get_record(pk, request.user)
        if not record:
            return Response({'error': 'Record not found'}, status=status.HTTP_404_NOT_FOUND)

        # soft delete so data is not lost
        record.is_deleted = True
        record.save()

        return Response({'message': 'Record deleted'}, status=status.HTTP_200_OK)
