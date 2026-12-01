"""Pacote `controllers`: orquestração de use-cases.

Cada controller delega a validação a `services.validation_service`, a regra de
negócio/persistência a `models`, e eleva exceções de domínio (`AppError`) para o
handler de erro centralizado. NENHUM SQL nem regra de HTTP fica aqui.
"""
