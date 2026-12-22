"""Verificação descritiva da comparação principal. Requer Python 3 e NumPy."""
from pathlib import Path
import csv
from collections import Counter
import numpy as np

with Path(__file__).with_name('execucoes.csv').open(encoding='utf-8') as arq:
    dados = list(csv.DictReader(arq))
assert len(dados) == len({r['execucao'] for r in dados}) == 716
projetos = list(dict.fromkeys(r['projeto'] for r in dados))
assert len(projetos) == 30
for campo in ('sucesso_original', 'sucesso_auditado'):
    contagem = Counter()
    for linha in dados:
        contagem[linha['projeto']] += int(linha[campo])
    zeros = [p for p in projetos if not contagem[p]]
    print(campo, sum(contagem.values()), 'projetos sem sucesso', len(zeros), ', '.join(zeros))

def taxa(rows):
    return sum(int(r['sucesso_auditado']) for r in rows) / len(rows)

indices = np.random.default_rng(20260921).integers(0,30,(2000,30))
for modelo in ['luna', 'terra', 'conjunto']:
    linhas = [r for r in dados if modelo=='conjunto' or r['modelo']==modelo]
    print(modelo)
    for cond in 'ABCD':
        grupo = [r for r in linhas if r['condicao']==cond]
        print(cond, 'n', len(grupo), 'válidos', round(taxa(grupo)*len(grupo)),
              'tokens', sum(int(r['tokens']) for r in grupo),
              'chamadas', sum(int(r['chamadas']) for r in grupo))
    for fator,tratamento in [('histórico','BD'),('equipe','CD')]:
        difs = []
        for projeto in projetos:
            grupo = [r for r in linhas if r['projeto']==projeto]
            difs.append(taxa([r for r in grupo if r['condicao'] in tratamento])
                       -taxa([r for r in grupo if r['condicao'] not in tratamento]))
        pontos = np.array(difs)*100
        baixo,alto = np.percentile(pontos[indices].mean(axis=1),[2.5,97.5])
        print(f'{fator} (p.p.) {pontos.mean():+.2f} [{baixo:+.2f}, {alto:+.2f}]')

# Tabela 15. Cada execução aparece uma vez dentro de cada agrupamento.
def desfecho(linha):
    if int(linha['sucesso_auditado']):
        return 0
    if int(linha['sucesso_original']):
        return 1
    par = (int(linha['falha_comportamental_v']), int(linha['passa_f']))
    return {(1,0):2, (0,1):3, (0,0):4}[par]

print('Tabela 15 | válidos, cópias, falha em V sem passar em F, demais com aprovação em F, demais sem aprovação em F')
for coluna, valores, esperado in [
 ('modelo',['luna','terra'],[[57,5,277,18,3],[102,0,248,3,3]]),
 ('condicao','ABCD',[[32,0,145,3,0],[50,0,124,3,2],[30,5,138,3,3],[47,0,118,12,1]])]:
    for v, linha in zip(valores,esperado):
        c = Counter(desfecho(x) for x in dados if x[coluna]==v)
        resultado = [c[i] for i in range(5)]
        assert resultado==linha
        print(v, resultado)
