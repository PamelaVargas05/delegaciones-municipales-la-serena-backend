from rest_framework import serializers

from config.api_serializers import StrictModelSerializer
from .models import Delegacion


class DelegacionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Delegacion
        fields = ('id', 'nombre', 'direccion')
        read_only_fields = fields


class DelegacionWriteSerializer(StrictModelSerializer):
    telefono = serializers.CharField(
        max_length=30,
        required=False,
        allow_blank=True,
        write_only=True,
    )
    encargado = serializers.CharField(max_length=150, write_only=True)

    class Meta:
        model = Delegacion
        fields = ('id', 'nombre', 'direccion', 'telefono', 'encargado')
        read_only_fields = ('id',)
