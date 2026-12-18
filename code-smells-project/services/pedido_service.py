from constantes import STATUS_PENDENTE
from erros import DadosInvalidos, NaoEncontrado


class PedidoService:
    def __init__(self, db, pedidos, produtos, usuarios, notificacoes):
        self._db = db
        self._pedidos = pedidos
        self._produtos = produtos
        self._usuarios = usuarios
        self._notificacoes = notificacoes

    def criar(self, usuario_id, itens):
        """itens: lista já validada de (produto_id, quantidade). Tudo ou nada."""
        with self._db.transaction():
            if not self._usuarios.buscar_por_id(usuario_id):
                raise NaoEncontrado("Usuário não encontrado")

            total = 0
            linhas = []
            for produto_id, quantidade in itens:
                produto = self._produtos.buscar_por_id(produto_id)
                if produto is None:
                    raise DadosInvalidos(f"Produto {produto_id} não encontrado")
                if not self._produtos.baixar_estoque(produto_id, quantidade):
                    raise DadosInvalidos(f"Estoque insuficiente para {produto['nome']}")
                total += produto["preco"] * quantidade
                linhas.append((produto_id, quantidade, produto["preco"]))

            pedido_id = self._pedidos.criar(usuario_id, STATUS_PENDENTE, total)
            for linha in linhas:
                self._pedidos.adicionar_item(pedido_id, *linha)

        self._notificacoes.pedido_criado(pedido_id, usuario_id)
        return {"pedido_id": pedido_id, "total": total}

    def atualizar_status(self, pedido_id, status):
        if not self._pedidos.atualizar_status(pedido_id, status):
            raise NaoEncontrado("Pedido não encontrado")
        self._notificacoes.status_alterado(pedido_id, status)
