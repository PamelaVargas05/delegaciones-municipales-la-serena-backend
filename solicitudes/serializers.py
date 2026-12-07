from rest_framework import serializers

from config.api_serializers import StrictModelSerializer
from .models import AtencionSolicitud, SolicitudVecinal, TipoSolicitud
from .services import registrar_atencion


class TipoSolicitudSerializer(StrictModelSerializer):
    class Meta:
        model = TipoSolicitud
        fields = ('id', 'nombre', 'descripcion', 'activo')
        read_only_fields = ('id',)


class SolicitudVecinalAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = SolicitudVecinal
        fields = (
            'id',
            'folio',
            'nombre_ciudadano',
            'rut',
            'direccion',
            'descripcion_problema',
            'fecha_ingreso',
            'estado',
            'delegacion',
            'tipo_solicitud',
        )
        read_only_fields = fields


class SolicitudVecinalUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = SolicitudVecinal
        fields = (
            'id',
            'folio',
            'fecha_ingreso',
            'estado',
            'delegacion',
            'tipo_solicitud',
        )
        read_only_fields = fields


class SolicitudVecinalWriteSerializer(StrictModelSerializer):
    nombre_ciudadano = serializers.CharField(max_length=150, write_only=True)
    rut = serializers.CharField(max_length=20, write_only=True)
    direccion = serializers.CharField(max_length=255, write_only=True)
    descripcion_problema = serializers.CharField(write_only=True)

    class Meta:
        model = SolicitudVecinal
        fields = (
            'id',
            'folio',
            'nombre_ciudadano',
            'rut',
            'direccion',
            'descripcion_problema',
            'fecha_ingreso',
            'estado',
            'delegacion',
            'tipo_solicitud',
        )
        read_only_fields = ('id', 'fecha_ingreso')


class AtencionSolicitudAdminSerializer(serializers.ModelSerializer):
    class Meta:
        model = AtencionSolicitud
        fields = (
            'id',
            'solicitud',
            'usuario',
            'descripcion',
            'estado',
            'fecha',
        )
        read_only_fields = fields


class AtencionSolicitudUserSerializer(serializers.ModelSerializer):
    class Meta:
        model = AtencionSolicitud
        fields = ('id', 'solicitud', 'estado', 'fecha')
        read_only_fields = fields


class AtencionSolicitudWriteSerializer(StrictModelSerializer):
    descripcion = serializers.CharField(write_only=True)

    class Meta:
        model = AtencionSolicitud
        fields = ('id', 'solicitud', 'descripcion', 'estado', 'fecha')
        read_only_fields = ('id', 'solicitud', 'fecha')

    def create(self, validated_data):
        solicitud = validated_data.pop('solicitud')
        usuario = validated_data.pop('usuario')
        atencion = AtencionSolicitud(**validated_data)
        return registrar_atencion(
            atencion=atencion,
            solicitud=solicitud,
            usuario=usuario,
        )
