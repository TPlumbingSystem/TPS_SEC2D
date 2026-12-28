"""Seção 2D livre (Plotly, HTML autônomo): o usuário traça as próprias seções no mapa e vê o corte na hora.

Diferença da seção interativa antiga (gerar_secao_interativa.py): lá cada corte era pré-calculado em Python (4 ângulos × posições
fixas + 4 traçados), o que dava um HTML de ~38 MB e nenhuma liberdade. Aqui o modelo vai para o navegador (grade de relevo,
polígonos das intrusivas, constantes das camadas) e o corte de QUALQUER linha — reta ou poligonal — é calculado em JavaScript.
Até duas seções ao mesmo tempo (A–B e C–D), na mesma escala vertical, para comparar.

Novo (dez/2026): espessuras variam de lado a lado (tendência medida nos poços + variação local hipotética), Rio Bonito e Irati
ganham membros e as falhas da CPRM deslocam um pouco os contatos (rejeito HIPOTÉTICO, ajustável).

O modelo é o mesmo da seção antiga (mesmas constantes, importadas dela): contatos das formações = plano regional inclinado
(tendência do contato Teresina/Serra Alta) erodido pelo relevo; soleira e finger vão do relevo até o topo da Irati (piso de
27 m); dique desce até o piso do bloco; depósito quaternário = faixa de 30 m onde o relevo está abaixo de 450 m.
Tudo isso é INTERPRETADO a partir de contatos de superfície — não há dado de subsuperfície além dos poços.

Uso:   python gerar_secao_livre.py      ->  secao_livre.html
"""
import base64
import io
import json
import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
from PIL import Image
from plotly.offline import get_plotlyjs
from scipy.interpolate import LinearNDInterpolator, NearestNDInterpolator
from shapely.geometry import LineString, box

AQUI = Path(__file__).parent
sys.path.insert(0, str(AQUI))
import modelo_camadas as MC
import gerar_secao_interativa as S   # constantes e caminhos do modelo (a antiga continua intacta)

itx = S.itx
OUT_HTML = AQUI / "secao_livre.html"
PASSO_GRADE = 50.0   # m — grade do relevo embutida no HTML


def grade_relevo():
    xyz = np.load(S.TOPO_NPY)
    linear = LinearNDInterpolator(xyz[:, :2], xyz[:, 2])
    nearest = NearestNDInterpolator(xyz[:, :2], xyz[:, 2])
    xs = np.arange(S.X_MIN, S.X_MAX + 1e-6, PASSO_GRADE)
    ys = np.arange(S.Y_MIN, S.Y_MAX + 1e-6, PASSO_GRADE)
    gx, gy = np.meshgrid(xs, ys)
    z = linear(gx, gy)
    z = np.where(np.isnan(z), nearest(gx, gy), z)
    cod = np.clip(np.round((z + 100.0) * 10.0), 0, 65535).astype("<u2")      # cota = cod/10 - 100 (0,1 m de passo)
    global GRADE_Z
    GRADE_Z = (xs, ys, z)
    return dict(nx=len(xs), ny=len(ys), dx=PASSO_GRADE, x0=S.X_MIN, y0=S.Y_MIN, zmin=float(z.min()), zmax=float(z.max()),
                b64=base64.b64encode(cod.tobytes()).decode("ascii"))


GRADE_Z = None


def h_minimo_poligonos(geom, tol=1.0):
    """Para cada poligono de uma soleira (mesma ordem de aneis()): menor cota do relevo RELATIVA AO PLANO regional (h = z - plano)
    dentro e no contorno do poligono. Uma soleira paralela ao acamamento tem que alcancar, pelo menos, esse nivel
    para aflorar em todo o poligono -> base da lamina = plano + h_min (espessura minima, nao medida)."""
    from scipy.interpolate import RegularGridInterpolator
    from shapely import contains_xy
    xs, ys, z = GRADE_Z
    f = RegularGridInterpolator((ys, xs), z, bounds_error=False, fill_value=None)
    g = geom.simplify(tol, preserve_topology=True)
    partes = [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
    saida = []
    for p in partes:
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        x0, y0, x1, y1 = p.bounds
        gx, gy = np.meshgrid(xs[(xs >= x0) & (xs <= x1)], ys[(ys >= y0) & (ys <= y1)])
        dentro = contains_xy(p, gx, gy)
        px = list(gx[dentro]) + [c[0] for r in [p.exterior, *p.interiors] for c in r.coords]
        py = list(gy[dentro]) + [c[1] for r in [p.exterior, *p.interiors] for c in r.coords]
        px, py = np.array(px), np.array(py)
        zz = f(np.c_[py, px])
        plano = S.Z_REF_TILT + S.TREND_A * (px - S.TREND_X0) + S.TREND_B * (py - S.TREND_Y0)
        saida.append(round(float((zz - plano).min()), 1))
    return saida


def aneis(geom, tol=2.0):
    """Anéis (externo + furos) de um polígono/multipolígono como listas planas [x0,y0,x1,y1,...] em metros inteiros."""
    g = geom.simplify(tol, preserve_topology=True)
    partes = [g] if g.geom_type == "Polygon" else list(getattr(g, "geoms", []))
    saida = []
    for p in partes:
        if p.geom_type != "Polygon" or p.is_empty:
            continue
        # xy[:2]: a camada litologica tem coordenada Z
        saida.append([[int(round(v)) for xy in ring.coords for v in xy[:2]] for ring in [p.exterior, *p.interiors]])
    return saida


def satelite_jpeg():
    arr = np.moveaxis(S.obter_satelite_utm_mapa(), 0, -1)
    buf = io.BytesIO()
    Image.fromarray(arr).save(buf, format="JPEG", quality=84, optimize=True)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


def montar_dados():
    relevo = grade_relevo()
    gdf = itx.rotular(gpd.read_file(S.LITOLOGIA_ATUALIZADA))
    corpos = itx.uniao_por_classe(gdf)
    classes = []
    for chave, _classe, rotulo, grupo, cor in itx.CLASSES:
        if chave in corpos:
            classes.append(dict(k=chave, n=rotulo, g=grupo, c=cor, p=aneis(corpos[chave], 1.0),
                                hb=h_minimo_poligonos(corpos[chave], 1.0) if grupo == "Soleira" else None))
    cores = dict(S.CORES_FORMACOES_MAPA)
    geologia = []
    for row in gdf.itertuples():
        for poli in aneis(row.geometry, 3.0):
            geologia.append(dict(n=row.unidade, c=cores.get(row.unidade, "#CCCCCC"), r=poli))

    campo = []
    gdf_campo = None
    if S.PONTOS_CAMPO_GPKG.exists():
        gdf_campo = gpd.read_file(S.PONTOS_CAMPO_GPKG)
        for row in gdf_campo.itertuples():
            cor = S.CORES_LITOLOGIA_CAMPO.get(row.litologia_padronizada, S.COR_LITOLOGIA_PADRAO)
            tx = (f"<b>{row.nome_itc}</b> ({row.ponto_id})<br>Litologia: {row.litologia_padronizada}<br>"
                  f"Tipo: {row.tipo_ponto}<br>Qualidade: {row.qualidade_dado}")
            campo.append([round(row.geometry.x, 1), round(row.geometry.y, 1), cor, tx])

    geoq = []
    if S.GEOQUIMICA_CSV.exists():
        df = pd.read_csv(S.GEOQUIMICA_CSV)
        if gdf_campo is not None:
            coord = {r.ponto_id: (r.geometry.x, r.geometry.y) for r in gdf_campo.itertuples()}
            for i, r in df.iterrows():
                if pd.isna(r["utm_e"]) and pd.notna(r["ponto_id"]) and r["ponto_id"] in coord:
                    df.loc[i, "utm_e"], df.loc[i, "utm_n"] = coord[r["ponto_id"]]
        for r in df.dropna(subset=["utm_e", "utm_n"]).itertuples():
            alto = r.classificacao_ti == "Alto-Ti"
            tx = f"<b>{r.amostra}</b> ({r.classificacao_ti})<br>TiO₂ {r.TiO2:.2f}% · SiO₂ {r.SiO2:.1f}%"
            geoq.append([round(float(r.utm_e), 1), round(float(r.utm_n), 1), 1 if alto else 0, tx])

    mc = MC.gerar_dados(S)   # tendencias dos pocos + estruturas CPRM com identidade + parametros (modelo_camadas.py, compartilhado com o 3D)
    MC.ARQ_DADOS.write_text(json.dumps(mc, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')
    estruturas = mc['estruturas']

    tracados = []
    if S.TRACADOS_SHP.exists():
        for row in gpd.read_file(S.TRACADOS_SHP).sort_values("nome").itertuples():
            geom = row.geometry
            if geom.geom_type == "MultiLineString":
                geom = max(geom.geoms, key=lambda x: x.length)
            tracados.append([f"Traçado {row.nome}", [[round(c[0]), round(c[1])] for c in geom.coords]])

    return dict(
        ext=[S.X_MIN, S.X_MAX, S.Y_MIN, S.Y_MAX],
        relevo=relevo,
        camadas=dict(nomes=S.NOMES_CAMADAS, cores=S.CORES_CAMADAS, prof=S.PROFUNDIDADE_CAMADAS),
        tilt=dict(a=S.TREND_A, b=S.TREND_B, x0=S.TREND_X0, y0=S.TREND_Y0, zref=S.Z_REF_TILT),
        quat=dict(cor=S.COR_QUATERNARIO, limiar=S.QUATERNARIO_LIMIAR, esp=S.QUATERNARIO_ESPESSURA),
        sill_min=S.ESPESSURA_MINIMA_SILL,
        geo=dict(par=mc['par'], pocos=mc['pocos'], centro=mc['centro']),
        classes=classes, geologia=geologia, hipso=S.CORES_HIPSOMETRICAS,
        campo=campo, geoq=geoq, cor_ti=[S.COR_TI_BAIXO, S.COR_TI_ALTO], estruturas=estruturas, tracados=tracados,
        satelite=satelite_jpeg(),
    )


TEMPLATE = (AQUI / "secao_livre_template.html").read_text(encoding="utf-8") if (AQUI / "secao_livre_template.html").exists() else ""


def main():
    import tps_i18n

    dados = montar_dados()
    logo = S.logo_base64() or ""
    html = (TEMPLATE
            .replace("__NAVY__", S.MARCA_NAVY).replace("__PAINEL__", S.MARCA_ROXO_ESCURO).replace("__TXT__", S.MARCA_CINZA_CLARO)
            .replace("__AC__", S.MARCA_ROXO).replace("__FONTE__", S.MARCA_FONTE).replace("__LOGO__", logo)
            .replace("__PLOTLY__", get_plotlyjs()).replace("__UX_CORES__", (AQUI / "ux_cores.css").read_text(encoding="utf-8"))
            .replace("__DADOS__", json.dumps(dados, ensure_ascii=False, separators=(",", ":"))))
    OUT_HTML.write_text(html, encoding="utf-8")
    tps_i18n.injetar(OUT_HTML, css="#barra{padding-right:260px}")
    print(f"Salvo em: {OUT_HTML} ({OUT_HTML.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
