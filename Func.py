import os
import re
import shutil

# ===================== CONFIGURAÇÕES =====================
# Pasta onde estão os arquivos misturados (Simples Nacional, DAS, Declaração...)
PASTA_ORIGEM = r"H:\F - Gestao Fiscal\DOMINIO\DAS\2026\07\ADRIANO"

# Base onde ficam as pastas dos clientes
BASE_CLIENTES = r"H:\A - Documentos Virtuais de Clientes"

# Subcaminho fixo dentro da pasta do cliente
SUBCAMINHO = os.path.join("GESTAO FISCAL", "FEDERAL")
# ===========================================================


def extrair_info(nome_arquivo: str):
    """
    Extrai (codigo_empresa, mes, ano) do nome do arquivo.
    Espera que o nome termine com 6 dígitos juntos: MMAAAA (ex: 052026 -> mes=05, ano=2026)
    e que exista um código de empresa (3 a 5 dígitos) em algum ponto antes disso.
    """
    nome, _ext = os.path.splitext(nome_arquivo)

    # Pega os 6 dígitos finais (mês + ano), permitindo espaço/traço antes da extensão
    m = re.search(r'(\d{2})(\d{4})\s*$', nome.strip())
    if not m:
        return None

    mes, ano = m.group(1), m.group(2)
    resto = nome[:m.start()]

    # Pega o(s) código(s) de empresa no restante do nome (2 a 5 dígitos isolados)
    codigos = re.findall(r'(?<!\d)\d{2,5}(?!\d)', resto)
    if not codigos:
        return None

    codigo = codigos[-1]  # assume o último código encontrado antes do mês/ano
    return codigo, mes, ano


def encontrar_pasta_cliente(codigo: str):
    """
    Procura em BASE_CLIENTES uma pasta cujo nome comece com o código informado,
    permitindo zeros à esquerda na pasta (ex: código '589' bate com pasta '0589 - Nome').
    """
    if not os.path.isdir(BASE_CLIENTES):
        return None

    padrao = re.compile(r'^0*' + re.escape(codigo) + r'(?!\d)')

    for nome_pasta in os.listdir(BASE_CLIENTES):
        caminho = os.path.join(BASE_CLIENTES, nome_pasta)
        if os.path.isdir(caminho) and padrao.match(nome_pasta):
            return caminho
    return None


def mover_arquivos():
    if not os.path.isdir(PASTA_ORIGEM):
        print(f"[ERRO] Pasta de origem não encontrada: {PASTA_ORIGEM}")
        return

    for arquivo in os.listdir(PASTA_ORIGEM):
        caminho_arquivo = os.path.join(PASTA_ORIGEM, arquivo)
        if not os.path.isfile(caminho_arquivo):
            continue

        info = extrair_info(arquivo)
        if not info:
            print(f"[IGNORADO] Não consegui identificar código/mês/ano: {arquivo}")
            continue

        codigo, mes, ano = info

        pasta_cliente = encontrar_pasta_cliente(codigo)
        if not pasta_cliente:
            print(f"[ERRO] Pasta do cliente com código {codigo} não encontrada. Arquivo: {arquivo}")
            continue

        pasta_federal = os.path.join(pasta_cliente, SUBCAMINHO)
        os.makedirs(pasta_federal, exist_ok=True)

        # Pasta do ano (cria se não existir, entra se já existir)
        pasta_ano = os.path.join(pasta_federal, ano)
        os.makedirs(pasta_ano, exist_ok=True)

        # Pasta mes.ano (ex: 05.2026)
        pasta_mes_ano = os.path.join(pasta_ano, f"{mes}.{ano}")
        os.makedirs(pasta_mes_ano, exist_ok=True)

        destino = os.path.join(pasta_mes_ano, arquivo)

        try:
            shutil.move(caminho_arquivo, destino)
            print(f"[OK] {arquivo}  ->  {destino}")
        except Exception as e:
            print(f"[ERRO] Falha ao mover {arquivo}: {e}")


if __name__ == "__main__":
    mover_arquivos()