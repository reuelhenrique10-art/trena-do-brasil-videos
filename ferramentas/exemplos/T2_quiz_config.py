"""T2: 5 estados so pelo contorno. Copie para PASTA/quiz_config.py."""
from comum_vertical import *
VOZ, SEG = 'pm_alex', 4
de = lambda u: [m for m in M if m[1] == u]
ponta = lambda u: max(km(a, b) for i, a in enumerate(de(u)) for b in de(u)[i+1:])      # maior distancia entre duas sedes
def area(u):       # area em km2 pelo contorno
    s = 0
    for f in json.load(open(PASTA+'/dados/uf.geojson'))['features']:
        if f['properties']['sigla'] != u: continue
        g = f['geometry']
        for poly in ([g['coordinates']] if g['type'] == 'Polygon' else g['coordinates']):
            for i, r in enumerate(poly):
                x = sum(math.radians(q[0]-p[0])*(2+math.sin(math.radians(p[1]))+math.sin(math.radians(q[1]))) for p, q in zip(r, r[1:]))
                s += (1 if i == 0 else -1)*abs(x*6371**2/2)
    return s
BA, MG, TO = ponta('BA'), len(de('MG')), ponta('TO')
NORTE = sum(len(de(u)) for u in ('AM','PA','AC','RO','RR','AP','TO')); FOZ = km(IDX[('Foz do Iguaçu', 'PR')], CAPN['Curitiba'])
AMSE = area('AM')/area('SE'); assert 70 < AMSE < 73
INTRO = [
 dict(fala='O último quase ninguém acerta.', vel=1.12, texto=['O último quase\nninguém acerta']),
 dict(fala=f'São cinco estados, só pelo contorno. Você tem {extenso(SEG)} segundos para cada um.', giro=3, texto=['5 estados\nsó pelo contorno', f'{SEG} segundos\npara cada um']),
]
ESTADOS = [     # uf, nivel, pergunta, resposta, texto na tela
 ('BA', 'FÁCIL', 'Para começar, que estado é este?', f'É a Bahia! De ponta a ponta, são {N(BA)} quilômetros.', f'{milhar(round(BA))} km\nentre as sedes mais distantes'),
 ('MG', 'FÁCIL', 'E este aqui, qual é?', f'Minas Gerais! São {N(MG)} municípios. A Região Norte inteira tem {N(NORTE)}.', f'{MG} municípios\nRegião Norte: {NORTE}'),
 ('PR', 'MÉDIO', 'Agora, que estado é este?', f'É o Paraná! De Curitiba até Foz do Iguaçu são {N(FOZ)} quilômetros.', f'{round(FOZ)} km\nde Curitiba a Foz do Iguaçu'),
 ('TO', 'DIFÍCIL', 'Ficou difícil. Qual é este?', f'É o Tocantins! As duas cidades mais distantes ficam a {N(TO)} quilômetros.', f'{round(TO)} km\nentre as sedes mais distantes'),
 ('SE', 'IMPOSSÍVEL', 'Chegou o último. Qual é este?', 'É Sergipe, o menor estado do Brasil! O Amazonas é mais de setenta vezes maior.', '+ de 70 vezes\nmenor que o Amazonas'),
]
FIM = [
 dict(fala='E aí, quantos você acertou?', fundo='brasil', texto=['Quantos você\nacertou?']),
 dict(fala='Escreve nos comentários, de zero a cinco. E conta qual te derrubou!', fundo='brasil', pausa=.8, texto=['Qual te derrubou?', 'Comente: 0 a 5']),
]
CAPA = dict(uf='SE', linhas=[('SÓ PELO', 150, BR), ('CONTORNO', 200, AM), ('5 estados', 120, BR), ('Você acerta o último?', 80, BR)])
