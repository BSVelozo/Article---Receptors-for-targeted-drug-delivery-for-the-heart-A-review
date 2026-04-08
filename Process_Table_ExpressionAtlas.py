import pandas as pd
import numpy as np
import re

# ----------------------------------------------------------------------
# 1. Carregar os dados
# ----------------------------------------------------------------------
df = pd.read_csv(
    "PECAM1_EA_homo_sapiens.tsv",
    sep="\t",
    index_col=0,
    keep_default_na=False,
    na_values=["NA"]
)

# ----------------------------------------------------------------------
# 2. Limpeza dos nomes das colunas (tecidos)
# ----------------------------------------------------------------------
df.columns = df.columns.str.strip()
df.columns = df.columns.str.replace(r'\s+', ' ', regex=True)

# ----------------------------------------------------------------------
# 3. Lista de tecidos a excluir (atualizada)
# ----------------------------------------------------------------------
excluir = [
    "salivary gland", "minor salivary gland", "esophagus mucosa", "animal ovary",
    "suprapubic skin", "lower leg skin", "esophagogastric junction", "heart left ventricle",
    "atrium auricular region", "caudate nucleus", "cerebellum", "ectocervix", "endocervix",
    "hippocampus", "hypothalamus", "pituitary gland", "saliva-secreting gland", "renal medulla",
    "substantia nigra", "tibial artery", "tibial nerve", "tonsil", "transverse colon",
    "omental fat pad", "coronary artery", "amygdala", "aorta", "ileum", "cerebral cortex",
    "mammary gland", "duodenum", "blood", "leukocyte", "bone marrow",
    "B cell", "CD4-positive T cell", "CD8-positive T cell", "natural killer cell", "monocyte", "platelet",
    # Novos tecidos adicionados
    "anterior cingulate cortex", "cerebellar hemisphere", "cervical vertebra",
    "nucleus accumbens", "putamen", "frontal cortex"
]

# Remover as colunas
antes = df.shape[1]
df = df.loc[:, ~df.columns.isin(excluir)]
depois = df.shape[1]
print(f"Tecidos removidos (exclusão): {antes - depois}")

# ----------------------------------------------------------------------
# 4. Limpeza dos nomes das linhas (projetos)
# ----------------------------------------------------------------------
df.index = df.index.str.strip()
df.index = df.index.str.replace(r'\s+', ' ', regex=True)

# ----------------------------------------------------------------------
# 5. Selecionar apenas os cinco projetos desejados
# ----------------------------------------------------------------------
# Padrões para identificar cada projeto (case insensitive)
padroes = {
    "GTEX": r"GTEX.*organism part",
    "Uhlen": r"Uhlen",
    "Hallstrom": r"Hallstrom",
    "Illumina": r"Illumina",
    "Zhu": r"Zhu"
}

nomes_encontrados = []
for chave, padrao in padroes.items():
    matches = [nome for nome in df.index if re.search(padrao, nome, re.IGNORECASE)]
    if not matches:
        print("\nNomes disponíveis nas linhas:")
        print(df.index.tolist())
        raise ValueError(f"Padrão '{padrao}' não encontrado. Ajuste os padrões ou verifique os nomes.")
    if len(matches) > 1:
        print(f"Padrão '{padrao}' múltiplo: {matches} – usando o primeiro.")
    nomes_encontrados.append(matches[0])

# Manter apenas esses projetos, na ordem dos padrões
df = df.loc[nomes_encontrados]

# Renomear as linhas para os nomes padronizados (opcional, para consistência)
nomes_padrao = [
    "GTEX - organism part",
    "32 Uhlen's Lab",
    "Hallstrom et al., 2014 - Organism part",
    "Illumina Body Map",
    "Zhu et al., 2018 - Organism part"
]
df.index = nomes_padrao

print("Projetos mantidos:", list(df.index))

# ----------------------------------------------------------------------
# 6. Mapeamento de tecidos para nomes padronizados (atualizado)
# ----------------------------------------------------------------------
mapeamento = {
    "adipose gland": "adipose",
    "adipose tissue": "adipose",
    "subcutaneous adipose tissue": "adipose",      # <-- NOVO
    "adrenal gland": "adrenal",
    "vermiform appendix": "appendix",
    "gall bladder": "bladder",
    "urinary bladder": "bladder",
    "venous blood": "blood",
    "leukocyte": "blood",
    "brain fragment": "brain",
    "diencephalon and midbrain": "diencephalon",
    "midbrain": "diencephalon",
    "forebrain and midbrain": "forebrain",
    "forebrain fragment": "forebrain",
    "prefrontal cortex": "frontal lobe",
    "hindbrain fragment": "hindbrain",
    "hindbrain without cerebellum": "hindbrain",
    "small intestine": "intestine",
    "duodenum": "intestine",
    "medulla oblongata": "brain stem",
    "spinal cord": "brain stem",
    "prostate gland": "prostate",
    "saliva-secreting gland": "salivary gland",
    "skeletal muscle tissue": "skeletal muscle",
    "zone of skin": "skin",
    "thyroid gland": "thyroid",
    "umbilical cord blood": "umbilical cord",
    "umbilical vein": "umbilical cord",
    "esophagus mucosa": "esophagus",
    "heart left ventricle": "heart",
    "cortex of kidney": "kidney",
    "muscle layer of esophagus": "esophagus"
}

# Aplicar o mapeamento
colunas_originais = df.columns.tolist()
novas_colunas = [mapeamento.get(col, col) for col in colunas_originais]

# ----------------------------------------------------------------------
# 7. Agrupar tecidos com o mesmo nome padronizado (média ignorando NA e zero)
# ----------------------------------------------------------------------
def media_ignorando_na_zero(serie):
    """Recebe uma série de valores (provenientes de várias colunas de um mesmo tecido)
       e retorna a média arredondada dos valores não‑NA e diferentes de zero."""
    valores = serie[~serie.isna() & (serie != 0)]
    if len(valores) == 0:
        return np.nan
    return int(round(valores.mean()))

# Criar dicionário: novo_nome -> lista de colunas originais
grupos = {}
for novo, original in zip(novas_colunas, colunas_originais):
    grupos.setdefault(novo, []).append(original)

# Construir novo DataFrame com as médias
dados_agrup = pd.DataFrame(index=df.index)
for novo_nome, col_list in grupos.items():
    if len(col_list) == 1:
        dados_agrup[novo_nome] = df[col_list[0]]
    else:
        # Aplicar a função linha a linha
        dados_agrup[novo_nome] = df[col_list].apply(media_ignorando_na_zero, axis=1)

# ----------------------------------------------------------------------
# 8. Remover tecidos que ficaram apenas com NA ou zero
# ----------------------------------------------------------------------
# Condição: todas as células são NA ou zero
mascara_remover = (dados_agrup.isna() | (dados_agrup == 0)).all(axis=0)
colunas_remover = mascara_remover[mascara_remover].index.tolist()
if colunas_remover:
    print(f"Tecidos removidos por não terem valores positivos: {', '.join(colunas_remover)}")
dados_agrup = dados_agrup.loc[:, ~mascara_remover]

# ----------------------------------------------------------------------
# 9. Substituir NA por zero
# ----------------------------------------------------------------------
dados_agrup = dados_agrup.fillna(0)

# ----------------------------------------------------------------------
# 10. Salvar o resultado
# ----------------------------------------------------------------------
dados_agrup.to_csv("PECAM1_processed.tsv", sep="\t", float_format="%.0f")

print(f"Arquivo salvo com {dados_agrup.shape[0]} projetos e {dados_agrup.shape[1]} tecidos.")