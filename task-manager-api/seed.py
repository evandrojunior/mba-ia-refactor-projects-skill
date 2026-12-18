"""Script para popular o banco com dados iniciais (apaga os dados existentes)."""
import logging
import secrets
from datetime import timedelta

from sqlalchemy import delete

from app import create_app
from config.constants import (PASSWORD_MIN_LENGTH, ROLE_ADMIN, ROLE_MANAGER, ROLE_USER,
                              STATUS_CANCELLED, STATUS_DONE, STATUS_IN_PROGRESS, STATUS_PENDING)
from config.settings import load_seed_passwords
from database import db
from models.category import Category
from models.task import Task
from models.user import User
from utils.clock import utc_now

logger = logging.getLogger('seed')


def _create_user(name, email, role, password):
    user = User(name=name, email=email, role=role)
    # Sem variável de ambiente, a senha é aleatória e descartada.
    user.set_password(password or secrets.token_urlsafe(32))
    db.session.add(user)
    return user


def seed_data():
    passwords = load_seed_passwords()
    for password in passwords.values():
        if password and len(password) < PASSWORD_MIN_LENGTH:
            raise SystemExit(f'As senhas do seed precisam de {PASSWORD_MIN_LENGTH} caracteres ou mais')

    application = create_app()
    with application.app_context():
        for model in (Task, User, Category):
            db.session.execute(delete(model))

        admin = None
        if passwords['admin']:
            admin = _create_user('João Silva', 'joao@email.com', ROLE_ADMIN, passwords['admin'])
        else:
            logger.warning('SEED_ADMIN_PASSWORD não definida: nenhum admin foi criado')
        maria = _create_user('Maria Santos', 'maria@email.com', ROLE_USER, passwords['user'])
        pedro = _create_user('Pedro Oliveira', 'pedro@email.com', ROLE_MANAGER, passwords['manager'])

        backend = Category(name='Backend', description='Tarefas de backend', color='#3498db')
        frontend = Category(name='Frontend', description='Tarefas de frontend', color='#2ecc71')
        devops = Category(name='DevOps', description='Tarefas de infraestrutura', color='#e74c3c')
        bug = Category(name='Bug', description='Correção de bugs', color='#e67e22')
        db.session.add_all([backend, frontend, devops, bug])
        db.session.flush()

        now = utc_now()
        # título, descrição, status, prioridade, dono, categoria, prazo (dias), tags
        rows = [
            ('Implementar autenticação JWT', 'Adicionar autenticação real com JWT', STATUS_PENDING, 1, admin, backend, -3, None),
            ('Criar tela de login', 'Tela de login responsiva', STATUS_IN_PROGRESS, 2, maria, frontend, 5, None),
            ('Configurar CI/CD', 'Pipeline com GitHub Actions', STATUS_DONE, 2, pedro, devops, None, 'devops,ci,github'),
            ('Corrigir bug no filtro de busca', 'Filtro não funciona com caracteres especiais', STATUS_PENDING, 1, admin, bug, -1, None),
            ('Adicionar paginação na API', 'Endpoints retornam todos os registros', STATUS_PENDING, 3, admin, backend, 10, None),
            ('Escrever testes unitários', 'Cobertura mínima de 80%', STATUS_PENDING, 2, maria, backend, None, None),
            ('Documentar API com Swagger', 'Gerar documentação automática', STATUS_CANCELLED, 4, pedro, backend, None, None),
            ('Refatorar models', 'Melhorar organização dos models', STATUS_IN_PROGRESS, 3, maria, backend, None, 'refactor,tech-debt'),
            ('Configurar monitoramento', 'Prometheus + Grafana', STATUS_PENDING, 4, pedro, devops, 20, None),
            ('Melhorar validações de input', 'Usar marshmallow ou pydantic', STATUS_PENDING, 3, admin, backend, None, 'improvement,validation'),
        ]
        for title, description, status, priority, owner, category, due_in_days, tags in rows:
            db.session.add(Task(
                title=title, description=description, status=status, priority=priority,
                user_id=owner.id if owner else None, category_id=category.id,
                due_date=None if due_in_days is None else now + timedelta(days=due_in_days),
                tags=tags))

        db.session.commit()
        print('Seed concluído com sucesso!')
        print(f'  {User.count()} usuários')
        print(f'  {Category.count()} categorias')
        print(f'  {Task.count()} tasks')


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')
    seed_data()
