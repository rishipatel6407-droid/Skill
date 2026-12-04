from django.db import models
from django.contrib.auth.models import User

class Skill(models.Model):
    skill_name = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=100)

    def __str__(self):
        return self.skill_name
    
class UserSkill(models.Model):
    user_name = models.CharField(max_length=100)
    email = models.EmailField()
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE)
    skill_type = models.CharField(max_length=20)

    def __str__(self):
        return self.user_name
    
    

class SkillOffer(models.Model):
    owner = models.ForeignKey(User, on_delete=models.CASCADE)
    skill_name = models.CharField(max_length=100)
    description = models.TextField()
    category = models.CharField(max_length=100)

    def __str__(self):
        return self.skill_name
class LearningRequest(models.Model):
    requester = models.ForeignKey(
        User, on_delete=models.CASCADE,
        related_name='sent_requests'
    )
    skill = models.ForeignKey(
        SkillOffer, on_delete=models.CASCADE
    )
    message = models.TextField()
    status = models.CharField(
        max_length=20, default='Pending'
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.requester.username} - {self.skill.skill_name}"