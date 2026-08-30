from datetime import datetime


def transformar_dim_cliente(clientes: list[dict]) -> list[dict]:
    return [
        {
            "id_cliente": int(c["id_cliente"]),
            "nome": c["nome_cliente"],
            "segmento": c["tipo_cliente"],
        }
        for c in clientes
    ]


def transformar_dim_produto(produtos: list[dict], categorias: list[dict], marcas: list[dict]) -> list[dict]:
    categoria_por_id = {int(c["id_categoria"]): c["nome_categoria"] for c in categorias}
    marca_por_id = {int(m["id_marca"]): m["nome_marca"] for m in marcas}
    return [
        {
            "id_produto": int(p["id_produto"]),
            "nome": p["nome_produto"],
            "categoria": categoria_por_id[int(p["id_categoria"])],
            "marca": marca_por_id[int(p["id_marca"])],
        }
        for p in produtos
    ]


def transformar_dim_loja(lojas: list[dict]) -> list[dict]:
    return [
        {
            "id_loja": int(l["id_loja"]),
            "nome": l["nome_loja"],
            "cidade": l["cidade"],
            "estado": l["estado"],
        }
        for l in lojas
    ]


def transformar_dim_tempo(pedidos: list[dict]) -> list[dict]:
    datas_unicas = {p["data_pedido"][:10] for p in pedidos}
    dim_tempo = []
    for data_str in sorted(datas_unicas):
        data = datetime.fromisoformat(data_str).date()
        dim_tempo.append({
            "id_data": int(data.strftime("%Y%m%d")),
            "data": data.isoformat(),
            "ano": data.year,
            "mes": data.month,
            "trimestre": (data.month - 1) // 3 + 1,
        })
    return dim_tempo


def transformar_fato_vendas(pedidos: list[dict], itens_pedido: list[dict]) -> list[dict]:
    loja_por_pedido = {int(p["id_pedido"]): int(p["id_loja"]) for p in pedidos}
    cliente_por_pedido = {int(p["id_pedido"]): int(p["id_cliente"]) for p in pedidos}
    data_por_pedido = {
        int(p["id_pedido"]): int(datetime.fromisoformat(p["data_pedido"]).strftime("%Y%m%d"))
        for p in pedidos
    }

    fato = []
    for item in itens_pedido:
        id_pedido = int(item["id_pedido"])
        quantidade = int(item["quantidade"])
        preco_unitario = float(item["preco_unitario_praticado"])
        fato.append({
            "id_venda": int(item["id_item_pedido"]),
            "id_cliente": cliente_por_pedido[id_pedido],
            "id_produto": int(item["id_produto"]),
            "id_loja": loja_por_pedido[id_pedido],
            "id_data": data_por_pedido[id_pedido],
            "quantidade": quantidade,
            "preco_unitario": preco_unitario,
            "valor_total": round(quantidade * preco_unitario, 2),
        })
    return fato
