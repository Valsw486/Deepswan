from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response
from django.shortcuts import get_object_or_404
import logging
from .models import TelegramUser, UserMessage
from .serializers import TelegramUserSerializer, UserMessageSerializer

logger = logging.getLogger(__name__)


@api_view(['POST'])
def register_user(request):
    logger.info(f"Получен запрос на регистрацию: {request.data}")

    serializer = TelegramUserSerializer(data=request.data)

    if serializer.is_valid():
        try:
            # Проверяем, существует ли пользователь
            telegram_id = serializer.validated_data['telegram_id']
            if TelegramUser.objects.filter(telegram_id=telegram_id).exists():
                logger.warning(f"Пользователь с telegram_id={telegram_id} уже существует")
                return Response(
                    {'error': 'Пользователь уже существует'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            serializer.save()
            logger.info(f"Пользователь успешно зарегистрирован: {serializer.data}")
            return Response(
                {'message': 'Пользователь успешно зарегистрирован', 'data': serializer.data},
                status=status.HTTP_201_CREATED
            )
        except Exception as e:
            logger.error(f"Ошибка при сохранении пользователя: {e}")
            return Response(
                {'error': 'Ошибка при сохранении данных'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    logger.warning(f"Ошибка валидации данных: {serializer.errors}")
    return Response(
        {'error': 'Ошибка регистрации', 'details': serializer.errors},
        status=status.HTTP_400_BAD_REQUEST
    )


@api_view(['POST'])
def process_message(request):
    """Обработка сообщений от пользователя"""
    try:
        # Проверяем существование пользователя
        telegram_id = request.data.get('telegram_id')
        user = TelegramUser.objects.get(telegram_id=telegram_id)

        # Сохраняем сообщение
        message = UserMessage.objects.create(
            user=user,
            text=request.data.get('text')
        )

        # Формируем ответ
        response_data = {
            'status': 'success',
            'message_id': message.id,
            'processed_at': message.created_at,
            'response_text': f'Ваше сообщение "{message.text[:50]}..." сохранено'
        }

        return Response(response_data, status=status.HTTP_200_OK)

    except TelegramUser.DoesNotExist:
        return Response(
            {'error': 'Пользователь не найден'},
            status=status.HTTP_404_NOT_FOUND
        )
    except Exception as e:
        logger.error(f"Ошибка обработки сообщения: {e}")
        return Response(
            {'error': 'Внутренняя ошибка сервера'},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR
        )


@api_view(['GET'])
def user_list(request):
    users = TelegramUser.objects.all()
    serializer = TelegramUserSerializer(users, many=True)
    return Response(serializer.data)


@api_view(['GET'])
def user_detail(request, telegram_id):
    user = get_object_or_404(TelegramUser, telegram_id=telegram_id)
    serializer = TelegramUserSerializer(user)
    return Response(serializer.data)