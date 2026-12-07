from collections.abc import Mapping

from rest_framework import serializers


class StrictModelSerializer(serializers.ModelSerializer):
    def to_internal_value(self, data):
        if isinstance(data, Mapping):
            errors = {}
            for name in data:
                if name not in self.fields:
                    errors[name] = ['Campo no permitido.']
                elif self.fields[name].read_only:
                    errors[name] = ['El campo es de solo lectura.']
            if errors:
                raise serializers.ValidationError(errors)

        return super().to_internal_value(data)
