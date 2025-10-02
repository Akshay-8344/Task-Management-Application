from rest_framework import serializers
from .models import Task, User

#user serializer
class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role']
        read_only_fields = ['id']


class UserCreateSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'password', 'role']

    def create(self, validated_data):
        password = validated_data.pop('password')
        user = User(**validated_data)
        user.set_password(password)  # hash the password
        user.save()
        return user

    def update(self, instance, validated_data):
        password = validated_data.pop('password', None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


#task serializer
class TaskSerializer(serializers.ModelSerializer):
    assigned_to_username = serializers.ReadOnlyField(source='assigned_to.username')

    class Meta:
        model = Task
        fields = [
            'id', 'title', 'description', 'assigned_to', 'assigned_to_username',
            'due_date', 'status', 'completion_report', 'worked_hours'
        ]
        read_only_fields = ['assigned_to_username']

    def update(self, instance, validated_data):
        if validated_data.get('status') == 'Completed':
            if not validated_data.get('completion_report') or not validated_data.get('worked_hours'):
                raise serializers.ValidationError(
                    "Completion report and worked hours are required for completed tasks."
                )
        return super().update(instance, validated_data)
