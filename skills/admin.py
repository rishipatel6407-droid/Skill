from django.contrib import admin
from .models import Skill, UserSkill, SkillOffer, LearningRequest

admin.site.register(Skill)
admin.site.register(UserSkill)
admin.site.register(SkillOffer)
admin.site.register(LearningRequest)