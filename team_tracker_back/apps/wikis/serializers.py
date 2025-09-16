from rest_framework.serializers import ModelSerializer, Serializer
from . import models as m

class WikiesSerializer(ModelSerializer):

    class Meta:
        model = m.Wikies
        fields = "__all__"


class WikiPageTemplatesSerializer(ModelSerializer):

    class Meta:
        model = m.Wikies
        fields = "__all__"


class WikiPagesSerializer(ModelSerializer):

    class Meta:
        model = m.Wikies
        fields = "__all__"


class WikiPageElementsSerializer(ModelSerializer):

    class Meta:
        model = m.Wikies
        fields = "__all__"
