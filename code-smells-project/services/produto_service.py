from erros import Conflito, NaoEncontrado

NAO_ENCONTRADO = "Produto não encontrado"


class ProdutoService:
    def __init__(self, db, produtos):
        self._db = db
        self._produtos = produtos

    def obter(self, produto_id):
        produto = self._produtos.buscar_por_id(produto_id)
        if not produto:
            raise NaoEncontrado(NAO_ENCONTRADO)
        return produto

    def atualizar(self, produto_id, campos):
        if not self._produtos.atualizar(produto_id, **campos):
            raise NaoEncontrado(NAO_ENCONTRADO)

    def excluir(self, produto_id):
        """Produto com histórico de vendas não é apagado."""
        with self._db.transaction():
            self.obter(produto_id)
            if self._produtos.tem_pedidos(produto_id):
                raise Conflito("Produto possui pedidos e não pode ser excluído")
            self._produtos.deletar(produto_id)
