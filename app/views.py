from django.shortcuts import render
from django.views import View
from psutil import users
from rest_framework.parsers import MultiPartParser, FormParser
from rest_framework.response import Response
from rest_framework import status
import markdown
from rest_framework.views import APIView
from rest_framework.viewsets import ModelViewSet
from .utils import check_note
from .models import Note
from .serializers import NoteCheckSerializer, NoteCRUDSerializer, NoteUploadSerializer


# Create your views here.

# CRUD функционал модели для API
class NoteViewSet(ModelViewSet):
    queryset = Note.objects.all()
    serializer_class = NoteCRUDSerializer

    def get_queryset(self):
        user = self.request.user
        return Note.objects.filter(user=user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)




# Отрисовка  HTML страницы ( Markdown )
class NoteDetailView(View):
    template_name = "app/note-detail.html"

    def get(self, request, pk):
        note = Note.objects.get(pk=pk)
        html_content = markdown.markdown(note.content or "")
        return render(request, self.template_name, {"note": note, "html_content": html_content})



class NoteCheckView(APIView):
    serializer_class = NoteCheckSerializer

    def post(self, request, pk):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid(raise_exception=True):
            tool = serializer.validated_data['tool'] # Язык проверки
            note = Note.objects.get(pk=pk)
            try:
                note_errors = check_note(tool, note.content) # Процесс проверки
                if note_errors:
                    return Response({'content': note.content,'note_errors': note_errors})
                else:
                    return Response({'content': note.content, 'note_errors': f'Not a single error in note ({tool.upper()})'})
            except AssertionError as e:
                return Response({'error': e})
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

# Представление по загрузке файлов
class NoteUploadView(APIView):
    serializer_class = NoteUploadSerializer
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if serializer.is_valid(raise_exception=True):
            upload_file = serializer.validated_data['file'] # Получаем наш файл в байтах
            title = serializer.validated_data['title']
            content = upload_file.read().decode('utf-8') # Декодируем файл по UTF-8 формату
            try:
                instance = Note.objects.create(title=title, file=upload_file, user=request.user, content=content) # Созадём
                instance.save() # Сохраняем
                return Response(
                    {
                        "id": instance.id,
                        "title": instance.title,
                        "message": "Файл успешно загружен и сохранён"
                    },
                    status=status.HTTP_201_CREATED
                )
            except Exception as e:
                return Response({'error': str(e)}, status=status.HTTP_400_BAD_REQUEST)
        else:
            return Response({'error': serializer.errors}, status=status.HTTP_400_BAD_REQUEST)
