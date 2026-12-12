from django.test import TestCase
from django.contrib.auth import get_user_model
from .models import LessonProgress, AssessmentAttempt, Certificate

User = get_user_model()

class LearnerFlowTests(TestCase):
    def register(self):
        return self.client.post('/api/register/', {
            'username': 'learner_one', 'email': 'learner@example.org',
            'display_name': 'Learner', 'learning_level': 'College / Adult',
            'password': 'A-strong-passphrase-927!'
        }, content_type='application/json')

    def test_registration_and_session(self):
        response = self.register()
        self.assertEqual(response.status_code, 201)
        self.assertTrue(response.json()['ok'])
        self.assertEqual(User.objects.count(), 1)
        self.assertEqual(self.client.get('/api/me/').status_code, 200)

    def test_invalid_email_rejected(self):
        response = self.client.post('/api/register/', {
            'username': 'learner_two', 'email': 'not-an-email',
            'display_name': 'Learner', 'learning_level': 'College / Adult',
            'password': 'A-strong-passphrase-927!'
        }, content_type='application/json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(User.objects.count(), 0)

    def test_certificate_requires_all_lessons_and_pass(self):
        self.register()
        denied = self.client.post('/api/certificate/', {}, content_type='application/json')
        self.assertEqual(denied.status_code, 403)
        keys = ['body-literacy', 'feelings-relationships', 'consent-boundaries', 'digital-safety']
        for key in keys:
            response = self.client.post('/api/progress/', {'lesson_key': key, 'completed': True}, content_type='application/json')
            self.assertEqual(response.status_code, 200)
        result = self.client.post('/api/assessment/', {'answers': [1, 2, 1, 1, 1]}, content_type='application/json')
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.json()['score'], 100)
        issued = self.client.post('/api/certificate/', {}, content_type='application/json')
        self.assertEqual(issued.status_code, 200)
        cert_id = issued.json()['certificate']['certificate_id']
        self.assertEqual(len(cert_id), 36)
        verified = self.client.get(f'/api/verify/{cert_id}/')
        self.assertTrue(verified.json()['valid'])
        self.assertEqual(Certificate.objects.count(), 1)

    def test_assessment_rejects_malformed_answers(self):
        self.register()
        response = self.client.post('/api/assessment/', {'answers': [1, 2]}, content_type='application/json')
        self.assertEqual(response.status_code, 400)
        self.assertEqual(AssessmentAttempt.objects.count(), 0)
