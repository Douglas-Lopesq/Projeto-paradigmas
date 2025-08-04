from django.contrib import admin
from .models import Curso, Aluno


@admin.register(Curso)
class CursoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'carga_horaria', 'ativo', 'created_at']
    list_filter = ['ativo', 'created_at']
    search_fields = ['nome', 'descricao']
    readonly_fields = ['uuid', 'created_at', 'updated_at', 'created_by', 'updated_by']


@admin.register(Aluno)
class AlunoAdmin(admin.ModelAdmin):
    list_display = ['nome', 'email', 'curso', 'ativo', 'created_at']
    list_filter = ['ativo', 'curso', 'created_at']
    search_fields = ['nome', 'email']
    readonly_fields = ['uuid', 'created_at', 'updated_at', 'created_by', 'updated_by']