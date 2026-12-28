import argparse
import json
from datetime import date
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP, localcontext
from pathlib import Path
from tempfile import NamedTemporaryFile

MAXIMO_POR_ITEM = Decimal('9999999999.99')

def data(valor):
    if not isinstance(valor, str) or date.fromisoformat(valor).isoformat() != valor:
        raise ValueError('Use data no formato AAAA-MM-DD')
    return valor

def decimal_valido(valor):
    try:
        n = Decimal(str(valor))
    except InvalidOperation:
        raise ValueError('Valor inválido')
    if not n.is_finite() or n < 0:
        raise ValueError('Valor deve ser finito e não negativo')
    return n

def criar(valores):
    v = [x.strip() for x in valores]
    if any((not x for x in v)):
        raise ValueError('Os campos não podem estar vazios')
    if len(v) != 3:
        raise ValueError('Informe objeto, valor e data da garantia')
    valor = decimal_valido(v[1])
    if valor > MAXIMO_POR_ITEM:
        raise ValueError(f'Valor excede {MAXIMO_POR_ITEM} por item novo')
    if valor.as_tuple().exponent < -2:
        raise ValueError('Use até duas casas decimais no valor')
    return dict(objeto=v[0], valor=float(valor), garantia=data(v[2]))

def carregar(caminho):
    if not caminho.exists():
        return []
    dados = json.loads(caminho.read_text(encoding='utf-8'))
    if not isinstance(dados, list):
        raise ValueError('Arquivo deve conter uma lista JSON')
    for item in dados:
        if (not isinstance(item, dict) or not isinstance(item.get('objeto'), str)
                or not item['objeto'].strip() or type(item.get('valor')) not in (int, float)):
            raise ValueError('Arquivo deve conter objetos de inventário válidos')
        decimal_valido(item['valor'])
        data(item.get('garantia'))
    return dados

def valor_total(dados):
    valores = [decimal_valido(item['valor']) for item in dados]
    if not valores:
        return Decimal('0.00')
    inteiros = max(1, max(n.adjusted() + 1 for n in valores))
    fracao = max(2, max(-n.as_tuple().exponent for n in valores))
    with localcontext() as contexto:
        contexto.prec = inteiros + fracao + len(str(len(valores)))
        return sum(valores, Decimal(0)).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)

def salvar(caminho, dados):
    caminho.parent.mkdir(parents=True, exist_ok=True)
    temporario = None
    try:
        with NamedTemporaryFile(mode='w', encoding='utf-8', dir=caminho.parent, delete=False) as arquivo:
            temporario = Path(arquivo.name)
            json.dump(dados, arquivo, ensure_ascii=False, indent=2, allow_nan=False)
        temporario.replace(caminho)
    finally:
        if temporario is not None:
            temporario.unlink(missing_ok=True)

def main():
    p = argparse.ArgumentParser(description='Inventário doméstico')
    p.add_argument('--arquivo', default='dados.json')
    p.add_argument('acao', choices=['adicionar', 'listar', 'excluir'])
    p.add_argument('valores', nargs='*')
    a = p.parse_args()
    caminho = Path(a.arquivo)
    try:
        dados = carregar(caminho)
        if a.acao == 'adicionar':
            dados.append(criar(a.valores))
            salvar(caminho, dados)
        elif a.acao == 'listar':
            if a.valores:
                raise ValueError('Listar não recebe argumentos')
        else:
            if len(a.valores) != 1:
                raise ValueError('Informe o número do registro, começando em 1')
            i = int(a.valores[0]) - 1
            if i < 0 or i >= len(dados):
                raise ValueError('Registro inexistente')
            if a.acao == 'excluir':
                dados.pop(i)
            else:
                raise ValueError('Ação não disponível neste projeto')
            salvar(caminho, dados)
        for i, item in sorted(enumerate(dados, 1), key=lambda p: p[1]['garantia']):
            print(f'{i}: {json.dumps(item, ensure_ascii=False)}')
        print(f"Valor total: {valor_total(dados):.2f}")
    except (ValueError, OSError, json.JSONDecodeError, IndexError, KeyError) as e:
        p.exit(2, f'Erro: {e}\n')
if __name__ == '__main__':
    main()
