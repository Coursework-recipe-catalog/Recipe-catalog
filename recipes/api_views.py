from rest_framework import viewsets

from .models import Favorite, Rating, Review
from .serializers import FavoriteSerializer, RatingSerializer, ReviewSerializer
from .models import Message
from .serializers import MessageSerializer


class FavoriteViewSet(viewsets.ModelViewSet):
    serializer_class = FavoriteSerializer

    def get_queryset(self):
        return Favorite.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class RatingViewSet(viewsets.ModelViewSet):
    serializer_class = RatingSerializer

    def get_queryset(self):
        return Rating.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        recipe = serializer.validated_data['recipe']
        old_ratings = Rating.objects.filter(recipe=recipe, user=self.request.user)
        for old in old_ratings:
            old.delete()
        serializer.save(user=self.request.user)


class ReviewViewSet(viewsets.ModelViewSet):
    serializer_class = ReviewSerializer

    def get_queryset(self):
        if self.request.user.is_staff:
            return Review.objects.all()
        return Review.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
      serializer.save(user=self.request.user)

class MessageViewSet(viewsets.ModelViewSet):
    serializer_class = MessageSerializer
    http_method_names = ['get', 'post']

    def get_queryset(self):
        me = self.request.user
        other_id = self.request.GET.get('with', '')

        if self.request.GET.get('unread') == '1':
            return Message.objects.filter(recipient=me, is_read=False).order_by('id')

        if other_id.isdigit():
            mine = Message.objects.filter(sender=me, recipient_id=int(other_id))
            theirs = Message.objects.filter(sender_id=int(other_id), recipient=me)
            return (mine | theirs).order_by('id')

        all_mine = Message.objects.filter(sender=me) | Message.objects.filter(recipient=me)
        return all_mine.order_by('id')

    def list(self, request, *args, **kwargs):
        other_id = request.GET.get('with', '')
        if other_id.isdigit():
            unread = Message.objects.filter(sender_id=int(other_id), recipient=request.user, is_read=False)
            for message in unread:
                message.is_read = True
                message.save()
        return super().list(request, *args, **kwargs)

    def perform_create(self, serializer):
        serializer.save(sender=self.request.user)
        serializer.save(user=self.request.user)

