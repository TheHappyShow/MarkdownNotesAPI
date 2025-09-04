from http.client import responses

from django.core.files.uploadedfile import SimpleUploadedFile
from rest_framework import status
from .models import Note
from rest_framework.test import APITestCase, APIClient
from django.contrib.auth.models import User

class BaseAPITest(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(username="damir", password="1234")
        self.client.force_authenticate(user=self.user)


class NoteAPITest(BaseAPITest):
    def test_create_note(self):
        response = self.client.post("/api/notes/", data={"title": "test", "content": "test"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Note.objects.count(), 1)

    def test_list_notes(self):
        Note.objects.create(title="Test 1", content="Text", user=self.user)
        response = self.client.get("/api/notes/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)

    def test_retrieve_note(self):
        note = Note.objects.create(title="Test 1", content="Text", user=self.user)
        response = self.client.get(f"/api/notes/{note.id}/", format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['title'], "Test 1")

    def test_update_note(self):
        note = Note.objects.create(title="Test 1", content="Text", user=self.user)
        response = self.client.put(f"/api/notes/{note.id}/", {"title": "New Test", "content": "Text2"}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        note.refresh_from_db()
        self.assertEqual(note.title, "New Test")

    def test_delete_note(self):
        note = Note.objects.create(title="Delete Me", content="Text", user=self.user)
        response = self.client.delete(f"/api/notes/{note.id}/")
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Note.objects.count(), 0)

class NoteExtraAPITest(BaseAPITest):

    def test_render_markdown(self):
        note = Note.objects.create(title="Test 1", content="Какой чудесный мир, простов вау", user=self.user)
        response = self.client.get(f"/api/notes/{note.id}/render", format="markdown")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("<p>Какой чудесный мир, простов вау</p>", response.content.decode())

    def test_check_note_grammar(self):
        tool = 'ru'
        note = Note.objects.create(title="Test 1", content="Сегодня хорошая погода", user=self.user)
        response = self.client.post(f"/api/notes/{note.id}/check",data={'tool': tool}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['note_errors'], f'Not a single error in note ({tool.upper()})')

    def test_check_note_grammar_with_error(self):
        tool = 'ru'
        note = Note.objects.create(title="Test 1", content="Сегодняя хорошая погода", user=self.user)
        response = self.client.post(f"/api/notes/{note.id}/check", data={'tool': tool}, format="json")
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['note_errors'], ['Сообщение: Возможно найдена орфографическая ошибка.'])

    def test_note_upload(self):
        # Создаём тестовый .md файл
        md_content = "# Заголовок\n\nЭто тестовый файл.".encode("utf-8")
        upload_file = SimpleUploadedFile(
            "test.md",
            md_content,
            content_type="text/markdown",
        )
        # Отправляем запрос
        response = self.client.post(
            "/api/notes/upload",
            data={"title": "Файл","file": upload_file},
            format="multipart",
        )
        # Сама проверка
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Note.objects.count(), 1)
        self.assertIn('id', response.data)

        note = Note.objects.first()
        self.assertEqual(note.title, 'Файл')
        self.assertIn("# Заголовок", note.content)