from errors import NotFoundError
from models.produto_model import ProdutoModel


class ProdutoController:
    def __init__(self, get_db):
        self._get_db = get_db

    def _model(self):
        return ProdutoModel(self._get_db())

    def listar(self):
        return self._model().listar()

    def buscar(self, produto_id):
        produto = self._model().buscar_por_id(produto_id)
        if produto is None:
            raise NotFoundError("Produto não encontrado")
        return produto

    def criar(self, dados):
        return self._model().criar(
            dados["nome"], dados["descricao"], dados["preco"], dados["estoque"], dados["categoria"]
        )

    def atualizar(self, produto_id, dados):
        self.buscar(produto_id)
        self._model().atualizar(
            produto_id, dados["nome"], dados["descricao"], dados["preco"], dados["estoque"], dados["categoria"]
        )

    def deletar(self, produto_id):
        self.buscar(produto_id)
        self._model().deletar(produto_id)

    def buscar_produtos(self, termo, categoria, preco_min, preco_max):
        return self._model().buscar(termo, categoria, preco_min, preco_max)
