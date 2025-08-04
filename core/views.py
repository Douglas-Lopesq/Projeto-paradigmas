from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.db.models import Q
from people.models import Curso, Aluno


def home(request):
    """View da página inicial"""
    total_cursos = Curso.objects.filter(ativo=True).count()
    total_alunos = Aluno.objects.filter(ativo=True).count()
    
    context = {
        'total_cursos': total_cursos,
        'total_alunos': total_alunos,
    }
    return render(request, 'core/home.html', context)


# Views para Curso
def curso_list(request):
    """Lista todos os cursos"""
    search = request.GET.get('search', '')
    cursos = Curso.objects.filter(ativo=True)
    
    if search:
        cursos = cursos.filter(
            Q(nome__icontains=search) | Q(descricao__icontains=search)
        )
    
    context = {
        'cursos': cursos,
        'search': search,
    }
    return render(request, 'core/curso_list.html', context)


def curso_detail(request, pk):
    """Detalhes de um curso"""
    curso = get_object_or_404(Curso, pk=pk, ativo=True)
    alunos = curso.alunos.filter(ativo=True)
    
    context = {
        'curso': curso,
        'alunos': alunos,
    }
    return render(request, 'core/curso_detail.html', context)


def curso_create(request):
    """Criar novo curso"""
    if request.method == 'POST':
        nome = request.POST.get('nome')
        descricao = request.POST.get('descricao', '')
        carga_horaria = request.POST.get('carga_horaria')
        
        if nome and carga_horaria:
            Curso.objects.create(
                nome=nome,
                descricao=descricao,
                carga_horaria=int(carga_horaria),
                created_by=request.user if request.user.is_authenticated else None
            )
            messages.success(request, 'Curso criado com sucesso!')
            return redirect('curso_list')
        else:
            messages.error(request, 'Preencha todos os campos obrigatórios.')
    
    return render(request, 'core/curso_form.html', {'title': 'Criar Curso'})


def curso_edit(request, pk):
    """Editar curso"""
    curso = get_object_or_404(Curso, pk=pk, ativo=True)
    
    if request.method == 'POST':
        curso.nome = request.POST.get('nome', curso.nome)
        curso.descricao = request.POST.get('descricao', curso.descricao)
        curso.carga_horaria = int(request.POST.get('carga_horaria', curso.carga_horaria))
        curso.updated_by = request.user if request.user.is_authenticated else None
        curso.save()
        
        messages.success(request, 'Curso atualizado com sucesso!')
        return redirect('curso_detail', pk=curso.pk)
    
    context = {
        'curso': curso,
        'title': 'Editar Curso'
    }
    return render(request, 'core/curso_form.html', context)


def curso_delete(request, pk):
    """Deletar curso (soft delete)"""
    curso = get_object_or_404(Curso, pk=pk, ativo=True)
    
    if request.method == 'POST':
        curso.ativo = False
        curso.updated_by = request.user if request.user.is_authenticated else None
        curso.save()
        
        messages.success(request, 'Curso removido com sucesso!')
        return redirect('curso_list')
    
    context = {'curso': curso}
    return render(request, 'core/curso_confirm_delete.html', context)


# Views para Aluno
def aluno_list(request):
    """Lista todos os alunos"""
    search = request.GET.get('search', '')
    curso_id = request.GET.get('curso', '')
    
    alunos = Aluno.objects.filter(ativo=True).select_related('curso')
    
    if search:
        alunos = alunos.filter(
            Q(nome__icontains=search) | Q(email__icontains=search)
        )
    
    if curso_id:
        alunos = alunos.filter(curso_id=curso_id)
    
    cursos = Curso.objects.filter(ativo=True).order_by('nome')
    
    context = {
        'alunos': alunos,
        'cursos': cursos,
        'search': search,
        'selected_curso': curso_id,
    }
    return render(request, 'core/aluno_list.html', context)


def aluno_detail(request, pk):
    """Detalhes de um aluno"""
    aluno = get_object_or_404(Aluno, pk=pk, ativo=True)
    
    context = {'aluno': aluno}
    return render(request, 'core/aluno_detail.html', context)


def aluno_create(request):
    """Criar novo aluno"""
    if request.method == 'POST':
        nome = request.POST.get('nome')
        email = request.POST.get('email')
        telefone = request.POST.get('telefone', '')
        data_nascimento = request.POST.get('data_nascimento')
        curso_id = request.POST.get('curso')
        
        if nome and email and data_nascimento and curso_id:
            try:
                Aluno.objects.create(
                    nome=nome,
                    email=email,
                    telefone=telefone,
                    data_nascimento=data_nascimento,
                    curso_id=curso_id,
                    created_by=request.user if request.user.is_authenticated else None
                )
                messages.success(request, 'Aluno criado com sucesso!')
                return redirect('aluno_list')
            except Exception as e:
                messages.error(request, f'Erro ao criar aluno: {str(e)}')
        else:
            messages.error(request, 'Preencha todos os campos obrigatórios.')
    
    cursos = Curso.objects.filter(ativo=True).order_by('nome')
    context = {
        'cursos': cursos,
        'title': 'Criar Aluno'
    }
    return render(request, 'core/aluno_form.html', context)


def aluno_edit(request, pk):
    """Editar aluno"""
    aluno = get_object_or_404(Aluno, pk=pk, ativo=True)
    
    if request.method == 'POST':
        aluno.nome = request.POST.get('nome', aluno.nome)
        aluno.email = request.POST.get('email', aluno.email)
        aluno.telefone = request.POST.get('telefone', aluno.telefone)
        aluno.data_nascimento = request.POST.get('data_nascimento', aluno.data_nascimento)
        aluno.curso_id = request.POST.get('curso', aluno.curso_id)
        aluno.updated_by = request.user if request.user.is_authenticated else None
        
        try:
            aluno.save()
            messages.success(request, 'Aluno atualizado com sucesso!')
            return redirect('aluno_detail', pk=aluno.pk)
        except Exception as e:
            messages.error(request, f'Erro ao atualizar aluno: {str(e)}')
    
    cursos = Curso.objects.filter(ativo=True).order_by('nome')
    context = {
        'aluno': aluno,
        'cursos': cursos,
        'title': 'Editar Aluno'
    }
    return render(request, 'core/aluno_form.html', context)


def aluno_delete(request, pk):
    """Deletar aluno (soft delete)"""
    aluno = get_object_or_404(Aluno, pk=pk, ativo=True)
    
    if request.method == 'POST':
        aluno.ativo = False
        aluno.updated_by = request.user if request.user.is_authenticated else None
        aluno.save()
        
        messages.success(request, 'Aluno removido com sucesso!')
        return redirect('aluno_list')
    
    context = {'aluno': aluno}
    return render(request, 'core/aluno_confirm_delete.html', context)