"""Seção regional (HTML autônomo, Plotly): duas escalas.

  A) Bacia do Paraná, esquema NW–SE (~1150 km): Figura 7 de Morelatto (2017, ANP/R15), que reproduz Milani e Zalán (1998),
     DIGITALIZADA E SIMPLIFICADA (contatos por cor + corpos básicos da figura). É esquema: não serve para medir.
  B) Seção de poços ANP de Santa Catarina (W→E, ~250 km), com os topos de unidade e os intervalos de corpos intrusivos
     de cada poço (2_Banco_de_Dados/dados_base/pocos_ANP_isolados.xlsx, só leitura). Entre poços é interpolação linear.

A faixa do Taió e as superfícies do modelo de camadas do projeto aparecem só como referência (o modelo extrapola o plano local).
Uso:  python gerar_secao_regional.py   ->  secao_regional.html
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from plotly.offline import get_plotlyjs

import modelo_camadas as MC
import gerar_secao_interativa as S
import tps_i18n

AQUI = Path(__file__).parent
OUT_HTML = AQUI / "secao_regional.html"
MILANI = AQUI / "dados_regionais" / "milani_esquema.json"
XLSX = AQUI.parents[1] / "2_Banco_de_Dados" / "dados_base" / "pocos_ANP_isolados.xlsx"
TAIO = (582500.0, 6995000.0, 604500.0, 7029000.0)   # janela do modelo (UTM 22S)

# unidades dos poços, de cima para baixo: (coluna, rótulo, cor). Cores das unidades do projeto mantidas (Serra Alta/Irati/Palermo/Rio Bonito);
# as demais são cores neutras só deste esquema.
UNIDADES = [
    ("Gp_SerraGeral", "Serra Geral", "#2E8B57"),   # cor da CPRM (SIG SC) para a Serra Geral
    ("Fm_Botucatu", "Botucatu", "#E8D27A"),
    ("Fm_Piramboia", "Pirambóia", "#F2E24A"),
    ("Fm_RosarioDoSul", "Rosário do Sul", "#E3C65A"),
    ("Fm_RioDoRasto", "Rio do Rasto", "#D9A88A"),
    ("sbGp_EstradaNova", "Estrada Nova (Teresina + Serra Alta)", "#FB8D74"),
    ("Fm_Irati", "Irati", "#C8625D"),
    ("Fm_Palermo", "Palermo", "#FF7757"),
    ("Fm_RioBonito", "Rio Bonito", "#E3644F"),
    ("Gp_Itarare", "Itararé", "#B5173D"),
    ("Gp_Parana", "Grupo Paraná", "#B7D6C6"),
    ("Gp_RioIvai", "Rio Ivaí", "#DB7C28"),
    ("Embasamento", "Embasamento", "#B72D22"),
]


def montar_pocos():
    xl = pd.read_excel(XLSX, sheet_name=None)
    res, top, cor = xl["Resumo"], xl["Topos_unidades"], xl["Corpos_intrusivos"]
    x = res["E_utm22s"].to_numpy(float)
    y = res["N_utm22s"].to_numpy(float)
    # reta de mínimos quadrados pelos poços (orientada de oeste para leste)
    cx, cy = x.mean(), y.mean()
    u, sv, vt = np.linalg.svd(np.c_[x - cx, y - cy], full_matrices=False)
    d = vt[0] if vt[0][0] > 0 else -vt[0]
    n = np.array([-d[1], d[0]])   # normal (esquerda do sentido W→E = norte)

    def proj(px, py):
        px, py = np.asarray(px, float), np.asarray(py, float)
        return ((px - cx) * d[0] + (py - cy) * d[1]) / 1000.0, ((px - cx) * n[0] + (py - cy) * n[1]) / 1000.0

    s, off = proj(x, y)
    s0 = s.min()
    s = s - s0
    ordem = np.argsort(s)
    nomes_u = [u[0] for u in UNIDADES]
    pocos, topos, bases = [], [], []   # por poço: elevação do topo e da base de cada unidade (NaN = desconhecido)
    for i in ordem:
        nome = res.loc[i, "Poco"]
        collar, td = float(res.loc[i, "Cota_boca_m"]), float(res.loc[i, "Profundidade_total_m"])
        t = top[top["Poco"] == nome].set_index("unidade")
        presentes = [k for k, u in enumerate(nomes_u) if u in t.index]
        primeira, ultima = presentes[0], presentes[-1]
        tz, bz = [], []
        for k, u in enumerate(nomes_u):
            if u in t.index:
                tz.append(collar - float(t.loc[u, "prof_topo_m"])); bz.append(collar - float(t.loc[u, "prof_base_m"]))
            elif k < primeira:
                tz.append(collar); bz.append(collar)          # erodida/ausente acima da 1ª unidade medida
            elif k < ultima:                                    # ausente entre duas medidas: espessura zero
                prox = next(j for j in presentes if j > k)
                v = collar - float(t.loc[nomes_u[prox], "prof_topo_m"])
                tz.append(v); bz.append(v)
            else:
                tz.append(np.nan); bz.append(np.nan)           # abaixo do fundo do poço: desconhecido
        topos.append(tz); bases.append(bz)
        pocos.append(dict(nome=nome, mun=str(res.loc[i, "Municipio"]), s=round(float(s[i]), 2), off=round(float(off[i]), 1), collar=collar, td=td,
                          e=float(x[i]), n=float(y[i]), prof_ultima=UNIDADES[ultima][1],
                          corpos=[[round(collar - float(r.prof_topo_m), 1), round(collar - float(r.prof_base_m), 1), round(float(r.espessura_m), 1),
                                   str(r.unidade_encaixante)] for r in cor[cor["Poco"] == nome].itertuples()]))
    topos, bases = np.array(topos), np.array(bases)

    # polígonos por unidade (interpolação linear entre os poços que definem a unidade; sem extrapolar)
    sp = np.array([p["s"] for p in pocos])
    grade = np.arange(sp.min(), sp.max() + 0.01, 1.0)
    poligonos = []
    for k, (u, rot, c) in enumerate(UNIDADES):
        ok = ~np.isnan(topos[:, k]) & ~np.isnan(bases[:, k])
        if ok.sum() < 2:
            continue
        g = grade[(grade >= sp[ok].min()) & (grade <= sp[ok].max())]
        zt = np.interp(g, sp[ok], topos[ok, k]); zb = np.interp(g, sp[ok], bases[ok, k])
        if np.nanmax(zt - zb) < 0.5:
            continue
        poligonos.append(dict(rot=rot, cor=c, x=[round(float(a), 2) for a in g], ztopo=[round(float(a), 1) for a in zt], zbase=[round(float(a), 1) for a in zb],
                              pocos=[p["nome"] for p, o in zip(pocos, ok) if o]))
    superficie = dict(x=[round(float(a), 2) for a in grade], z=[round(float(a), 1) for a in np.interp(grade, sp, [p["collar"] for p in pocos])])

    # faixa do Taió projetada na reta e referência do modelo de camadas (plano regional; não é dado de poço)
    cantos = [(TAIO[0], TAIO[1]), (TAIO[0], TAIO[3]), (TAIO[2], TAIO[1]), (TAIO[2], TAIO[3])]
    sc, _ = proj([c[0] for c in cantos], [c[1] for c in cantos])
    sc = sc - s0
    ctr = (593463.0, 7012062.0)
    s_ctr, off_ctr = proj([ctr[0]], [ctr[1]])
    s_ctr = float(s_ctr[0] - s0)
    sm = np.linspace(sc.min(), sc.max(), 12)
    # pontos da reta dentro da faixa: x,y = centro + (s + s0)*d ... (s em km)
    px = cx + (sm + s0) * 1000.0 * d[0]
    py = cy + (sm + s0) * 1000.0 * d[1]
    plano = MC.plano(px, py)
    modelo = dict(x=[round(float(a), 2) for a in sm],
                  irati=[round(float(v - 430.0), 1) for v in plano], base_rb=[round(float(v - 854.0), 1) for v in plano])
    return dict(pocos=pocos, poligonos=poligonos, superficie=superficie,
                taio=dict(x0=round(float(sc.min()), 2), x1=round(float(sc.max()), 2), centro=round(s_ctr, 2), off_centro=round(float(off_ctr[0]), 1)),
                modelo=modelo, azimute=round(float(np.degrees(np.arctan2(d[0], d[1])) % 360), 1),
                extensao=[round(float(grade.min()), 1), round(float(grade.max()), 1)],
                mapa=dict(e=[float(a) for a in x], n=[float(a) for a in y], nomes=[res.loc[i, "Poco"] for i in range(len(res))],
                          linha=[[float(cx + (grade.min() + s0) * 1000 * d[0]), float(cy + (grade.min() + s0) * 1000 * d[1])],
                                 [float(cx + (grade.max() + s0) * 1000 * d[0]), float(cy + (grade.max() + s0) * 1000 * d[1])]],
                          taio=[TAIO[0], TAIO[1], TAIO[2], TAIO[3]]))


def main():
    milani = json.loads(MILANI.read_text(encoding="utf-8"))
    pocos = montar_pocos()
    print(f"poços: {len(pocos['pocos'])}, polígonos: {len(pocos['poligonos'])}, azimute da reta {pocos['azimute']}°, extensão {pocos['extensao']} km; "
          f"deslocamento máx. dos poços à reta: {max(abs(p['off']) for p in pocos['pocos'])} km")
    tpl = (AQUI / "secao_regional_template.html").read_text(encoding="utf-8")
    logo = S.logo_base64() or ""
    html = (tpl.replace("__NAVY__", S.MARCA_NAVY).replace("__PAINEL__", S.MARCA_ROXO_ESCURO).replace("__TXT__", S.MARCA_CINZA_CLARO)
            .replace("__AC__", S.MARCA_ROXO).replace("__FONTE__", S.MARCA_FONTE).replace("__LOGO__", logo)
            .replace("__PLOTLY__", get_plotlyjs())
            .replace("__DADOS__", json.dumps(dict(milani=milani, pocos=pocos), ensure_ascii=False, separators=(",", ":"))))
    OUT_HTML.write_text(html, encoding="utf-8")
    tps_i18n.injetar(OUT_HTML, css="#barra{padding-right:260px}")
    print(f"Salvo em: {OUT_HTML} ({OUT_HTML.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
