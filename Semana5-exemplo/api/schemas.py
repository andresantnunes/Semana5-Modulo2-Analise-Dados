from pydantic import BaseModel


class Cliente(BaseModel):
    id_cliente: int
    nome_cliente: str
    documento: str
    tipo_cliente: str
    email: str


class Categoria(BaseModel):
    id_categoria: int
    nome_categoria: str


class Marca(BaseModel):
    id_marca: int
    nome_marca: str


class Produto(BaseModel):
    id_produto: int
    nome_produto: str
    id_categoria: int
    id_marca: int
    preco_unitario_tabela: float


class Loja(BaseModel):
    id_loja: int
    nome_loja: str
    cidade: str
    estado: str


class Pedido(BaseModel):
    id_pedido: int
    id_cliente: int
    id_loja: int
    data_pedido: str
    status_pedido: str


class ItemPedido(BaseModel):
    id_item_pedido: int
    id_pedido: int
    id_produto: int
    quantidade: int
    preco_unitario_praticado: float


class BancoCompleto(BaseModel):
    clientes: list[Cliente]
    categorias: list[Categoria]
    marcas: list[Marca]
    produtos: list[Produto]
    lojas: list[Loja]
    pedidos: list[Pedido]
    itens_pedido: list[ItemPedido]
