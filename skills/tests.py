from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import LearningRequest, SkillOffer


class SkillSwapFlowTests(TestCase):
    def setUp(self):
        self.owner = User.objects.create_user(username='owner', password='StrongPass123!')
        self.learner = User.objects.create_user(username='learner', password='StrongPass123!')
        self.skill = SkillOffer.objects.create(
            owner=self.owner,
            skill_name='Python',
            description='Beginner Python lessons',
            category='Programming',
        )

    def test_root_redirects_to_skills_home(self):
        response = self.client.get('/')
        self.assertRedirects(response, reverse('skills_home'))

    def test_home_displays_skill(self):
        response = self.client.get(reverse('skills_home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Python')
        self.assertContains(response, 'owner')

    def test_search_by_skill_and_category(self):
        response = self.client.get(reverse('skills_home'), {'search': 'python'})
        self.assertContains(response, 'Python')
        response = self.client.get(reverse('skills_home'), {'category': 'Programming'})
        self.assertContains(response, 'Python')

    def test_login_and_dashboard_access(self):
        response = self.client.get(reverse('dashboard'))
        self.assertRedirects(response, reverse('login'))
        self.client.login(username='owner', password='StrongPass123!')
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.status_code, 200)

    def test_learner_can_send_request(self):
        self.client.login(username='learner', password='StrongPass123!')
        response = self.client.post(reverse('send_request', args=[self.skill.id]), {
            'message': 'I would like to learn Python.'
        })
        self.assertRedirects(response, reverse('my_requests'))
        self.assertTrue(LearningRequest.objects.filter(
            requester=self.learner, skill=self.skill
        ).exists())

    def test_owner_can_accept_request(self):
        learning_request = LearningRequest.objects.create(
            requester=self.learner,
            skill=self.skill,
            message='Please teach me.',
        )
        self.client.login(username='owner', password='StrongPass123!')
        response = self.client.post(reverse('update_request', args=[learning_request.id, 'accept']))
        self.assertRedirects(response, reverse('my_requests'))
        learning_request.refresh_from_db()
        self.assertEqual(learning_request.status, 'Accepted')

    def test_other_user_cannot_edit_or_delete_skill(self):
        self.client.login(username='learner', password='StrongPass123!')
        response = self.client.get(reverse('edit_skill', args=[self.skill.id]))
        self.assertEqual(response.status_code, 404)
        response = self.client.post(reverse('delete_skill', args=[self.skill.id]))
        self.assertEqual(response.status_code, 404)
        self.assertTrue(SkillOffer.objects.filter(id=self.skill.id).exists())

    def test_duplicate_pending_request_is_prevented(self):
        LearningRequest.objects.create(
            requester=self.learner, skill=self.skill, message='First request'
        )
        self.client.login(username='learner', password='StrongPass123!')
        self.client.post(reverse('send_request', args=[self.skill.id]), {
            'message': 'Duplicate request'
        })
        self.assertEqual(LearningRequest.objects.filter(
            requester=self.learner, skill=self.skill, status='Pending'
        ).count(), 1)
