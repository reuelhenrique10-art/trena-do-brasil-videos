"""Dados comuns. PASTA = pasta do projeto (variavel TRENA_PASTA ou pasta atual)."""
import csv, math, os
PASTA = os.path.abspath(os.environ.get('TRENA_PASTA', '.'))
_d = PASTA + '/dados/'
UF = {r['codigo_uf']: r['uf'] for r in csv.DictReader(open(_d+'estados.csv', encoding='utf-8-sig'))}
# M: (nome, uf, lat, lon, e_capital) de cada sede municipal
M = [(r['nome'], UF[r['codigo_uf']], float(r['latitude']), float(r['longitude']), r['capital'] == '1')
     for r in csv.DictReader(open(_d+'municipios.csv', encoding='utf-8-sig'))]
CAP = [m for m in M if m[4]]
IDX = {(m[0], m[1]): m for m in M}
CAPN = {c[0]: c for c in CAP}
def km(a, b):
    "distancia em linha reta entre dois itens de M"
    p, q = math.radians(a[2]), math.radians(b[2])
    x = math.sin((q-p)/2)**2 + math.cos(p)*math.cos(q)*math.sin(math.radians(b[3]-a[3])/2)**2
    return 12742*math.asin(math.sqrt(x))
