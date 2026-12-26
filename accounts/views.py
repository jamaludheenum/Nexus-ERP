from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import IsAdmin
from .serializers import UserSerializer

from drf_spectacular.utils import extend_schema
from rest_framework.response import Response
from rest_framework.views import APIView

from .permissions import IsAdmin
from .serializers import UserSerializer


class CurrentUserView(APIView):
    """Returns the profile of the currently logged-in staff member."""

    @extend_schema(responses=UserSerializer)
    def get(self, request):
        serializer = UserSerializer(request.user)
        return Response(serializer.data)


class AdminOnlyCheckView(APIView):
    """Test endpoint accessible only to Admins / Owners."""
    permission_classes = [IsAdmin]

    def get(self, request):
        return Response({
            "message": f"Welcome, {request.user.email}. You have Admin access."
        })