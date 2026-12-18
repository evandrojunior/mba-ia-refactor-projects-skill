"""Erros de domínio. O middleware de erros traduz cada um para o status HTTP."""


class ErroAplicacao(Exception):
    status = 400


class DadosInvalidos(ErroAplicacao):
    status = 400


class NaoAutenticado(ErroAplicacao):
    status = 401


class AcessoNegado(ErroAplicacao):
    status = 403


class NaoEncontrado(ErroAplicacao):
    status = 404


class Conflito(ErroAplicacao):
    status = 409


class Removido(ErroAplicacao):
    status = 410
