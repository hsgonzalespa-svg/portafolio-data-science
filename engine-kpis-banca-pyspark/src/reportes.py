"""Gráficos y dashboard HTML a partir de las tablas del engine (carpeta tablas/).

Uso: python src/reportes.py
"""
from __future__ import annotations

import base64
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
TABLAS = RAIZ / "tablas"
FIGURAS = RAIZ / "reports" / "figuras"

AZUL, NARANJA, AQUA, AMARILLO = "#257de0", "#f47230", "#00b894", "#f2a600"
TEXTO, TEXTO_2, GRILLA = "#191919", "#666666", "#e6e6e6"

plt.rcParams.update({
    "font.size": 10, "axes.edgecolor": GRILLA, "axes.labelcolor": TEXTO_2,
    "xtick.color": TEXTO_2, "ytick.color": TEXTO_2, "axes.spines.top": False,
    "axes.spines.right": False, "axes.grid": True, "grid.color": GRILLA,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "axes.titlesize": 11,
    "axes.titleweight": "bold", "axes.titlecolor": TEXTO, "figure.dpi": 130,
})


def leer(nombre: str) -> pd.DataFrame:
    return pd.read_csv(TABLAS / f"{nombre}.csv")


def guardar(fig, nombre: str) -> Path:
    FIGURAS.mkdir(parents=True, exist_ok=True)
    ruta = FIGURAS / f"{nombre}.png"
    fig.savefig(ruta, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    return ruta


def millones(x, _=None):
    return f"{x / 1e6:,.0f}"


def fig_pasivos_activos():
    p = leer("kpi_pasivos_mes").query("region == 'Total'").sort_values("mes")
    a = leer("kpi_activos_mes").sort_values("mes")
    fig, ejes = plt.subplots(1, 2, figsize=(10, 3.4))
    for eje, df, col, color, titulo in [
        (ejes[0], p, "saldo_total", AZUL, "Pasivos: saldo en cuentas (millones de CZK)"),
        (ejes[1], a, "saldo_cartera", NARANJA, "Activos: cartera de préstamos vigente (millones de CZK)"),
    ]:
        x = pd.to_datetime(df["mes"])
        eje.plot(x, df[col], color=color, linewidth=2)
        eje.yaxis.set_major_formatter(millones)
        eje.set_title(titulo, loc="left")
        eje.annotate(f"{df[col].iloc[-1] / 1e6:,.0f}", (x.iloc[-1], df[col].iloc[-1]),
                     xytext=(4, 0), textcoords="offset points", va="center", color=TEXTO)
    return guardar(fig, "pasivos_y_activos")


def fig_canales():
    c = leer("kpi_canales_mes")
    c["anio"] = c["mes"].str[:4]
    t = c.groupby(["anio", "canal"])["monto"].sum().unstack(fill_value=0)
    t = t.div(t.sum(axis=1), axis=0)
    orden = [("retiro_efectivo", "Retiro en efectivo", AZUL),
             ("transferencia_enviada", "Transferencia", NARANJA),
             ("retiro_tarjeta", "Tarjeta", AQUA)]
    fig, eje = plt.subplots(figsize=(7, 3.4))
    abajo = pd.Series(0.0, index=t.index)
    for col, nombre, color in orden:
        eje.bar(t.index, t[col], bottom=abajo, color=color, label=nombre, width=0.7,
                edgecolor="white", linewidth=1)
        abajo += t[col]
    for anio in [t.index[0], t.index[-1]]:
        eje.annotate(f"{t.loc[anio, 'retiro_efectivo']:.0%}", (anio, t.loc[anio, "retiro_efectivo"] / 2),
                     ha="center", va="center", color="white", fontweight="bold")
    eje.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    eje.set_title("Cómo sale el dinero de las cuentas (% del monto de cargos)", loc="left")
    eje.legend(frameon=False, ncol=3, loc="upper left", bbox_to_anchor=(0, -0.08))
    return guardar(fig, "canales")


def fig_penetracion():
    o = leer("oportunidades_segmento")
    orden_seg = ["Muy bajo", "Bajo", "Medio", "Alto", "Muy alto"]
    o = o.set_index("segmento_saldo").loc[orden_seg]
    series = [("pct_con_prestamo", "Préstamo con nosotros", AZUL),
              ("pct_con_tarjeta", "Tarjeta con nosotros", NARANJA),
              ("pct_seguro_otro_banco", "Paga seguro en otro banco", AQUA),
              ("pct_leasing_otro_banco", "Paga leasing en otro banco", AMARILLO)]
    fig, eje = plt.subplots(figsize=(9, 3.6))
    ancho = 0.2
    for i, (col, nombre, color) in enumerate(series):
        pos = [j + (i - 1.5) * ancho for j in range(len(o))]
        eje.bar(pos, o[col], width=ancho - 0.02, color=color, label=nombre)
    eje.set_xticks(range(len(o)), [f"{s}\n({int(v / 1000)} mil CZK)" for s, v in zip(o.index, o["saldo_prom"])])
    eje.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    eje.set_title("Tenencia de productos por segmento de saldo promedio", loc="left")
    eje.legend(frameon=False, ncol=2, loc="upper left")
    eje.set_ylim(0, 0.6)
    return guardar(fig, "penetracion_por_segmento")


def fig_cosechas():
    k = leer("kpi_calidad_cartera")
    g = k.groupby("cosecha").agg(prestamos=("prestamos", "sum"), malos=("prestamos_malos", "sum"))
    g["tasa"] = g["malos"] / g["prestamos"]
    fig, eje = plt.subplots(figsize=(6, 3.2))
    eje.bar(g.index.astype(str), g["tasa"], color=AZUL, width=0.6)
    for x, (t, n) in enumerate(zip(g["tasa"], g["prestamos"])):
        eje.annotate(f"{t:.0%}\n{n} préstamos", (x, t), xytext=(0, 3), textcoords="offset points",
                     ha="center", va="bottom", fontsize=8.5, color=TEXTO)
    eje.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    eje.set_ylim(0, g["tasa"].max() * 1.35)
    eje.set_title("Préstamos malos por año de desembolso (cosecha)", loc="left")
    return guardar(fig, "calidad_por_cosecha")


def fig_riesgo():
    c = leer("cliente_360")
    c["grupo"] = c["meses_saldo_negativo_12m"].clip(upper=4).map(
        {0: "0", 1: "1", 2: "2", 3: "3", 4: "4 o más"})
    g = c.groupby("grupo").agg(prob=("prob_riesgo", "mean"), n=("account_id", "count"))
    fig, eje = plt.subplots(figsize=(6, 3.2))
    eje.bar(g.index, g["prob"], color=NARANJA, width=0.6)
    for x, (p, n) in enumerate(zip(g["prob"], g["n"])):
        eje.annotate(f"{p:.0%}\n{n:,} cuentas", (x, p), xytext=(0, 3), textcoords="offset points",
                     ha="center", va="bottom", fontsize=8.5, color=TEXTO)
    eje.set_ylim(0, 1.15)
    eje.yaxis.set_major_formatter(lambda v, _: f"{v:.0%}")
    eje.set_xlabel("Meses con saldo negativo en el último año")
    eje.set_title("Probabilidad de impago estimada por el modelo", loc="left")
    return guardar(fig, "riesgo_por_sobregiro")


def fig_campanas():
    r = leer("resumen_campanas")
    nombres = {"compra_de_deuda": "Compra de deuda", "prestamo_preaprobado": "Préstamo preaprobado",
               "tarjeta_digital": "Tarjeta digital"}
    r["nombre"] = r["campana"].map(nombres)
    fig, eje = plt.subplots(figsize=(7, 2.8))
    y = range(len(r))
    eje.barh([i + 0.18 for i in y], r["elegibles"], height=0.34, color=AZUL, label="Cumplen las reglas")
    eje.barh([i - 0.18 for i in y], r["en_lista"], height=0.34, color=NARANJA, label="En la lista final")
    for i, (e, l) in enumerate(zip(r["elegibles"], r["en_lista"])):
        eje.annotate(f"{e:,}", (e, i + 0.18), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5)
        eje.annotate(f"{l:,}", (l, i - 0.18), xytext=(4, 0), textcoords="offset points", va="center", fontsize=8.5)
    eje.set_yticks(list(y), r["nombre"])
    eje.invert_yaxis()
    eje.set_title("Clientes por campaña", loc="left")
    eje.legend(frameon=False, loc="lower right")
    eje.grid(axis="y", visible=False)
    return guardar(fig, "campanas")


def img64(ruta: Path) -> str:
    return "data:image/png;base64," + base64.b64encode(ruta.read_bytes()).decode()


def dashboard(figs: dict[str, Path]) -> Path:
    man = json.loads((TABLAS / "manifiesto.json").read_text(encoding="utf-8"))
    dq = json.loads((TABLAS / "controles_calidad.json").read_text(encoding="utf-8"))
    corte = man["corte"]
    p = leer("kpi_pasivos_mes").query("region == 'Total'").set_index("mes")
    a = leer("kpi_activos_mes").set_index("mes")
    t = leer("kpi_tarjetas_mes").query("tipo_tarjeta == 'total'").set_index("mes")
    c = leer("kpi_canales_mes").query("mes == @corte").set_index("canal")
    r = leer("resumen_campanas")
    tarjetas = [
        ("Saldo en cuentas", f"{p.loc[corte, 'saldo_total'] / 1e6:,.0f} M CZK", f"{p.loc[corte, 'var_saldo_anual']:+.0%} en 12 meses"),
        ("Cuentas activas en el mes", f"{p.loc[corte, 'cuentas_activas']:,}", f"de {p.loc[corte, 'cuentas_abiertas']:,} abiertas"),
        ("Cartera de préstamos", f"{a.loc[corte, 'saldo_cartera'] / 1e6:,.1f} M CZK", f"{a.loc[corte, 'prestamos_vigentes']:,} préstamos vigentes"),
        ("Cartera en préstamos malos", f"{a.loc[corte, 'pct_cartera_mala']:.1%}", "del saldo vigente"),
        ("Cuentas con tarjeta", f"{t.loc[corte, 'penetracion']:.0%}", f"{t.loc[corte, 'tarjetas']:,} tarjetas"),
        ("Cargos en efectivo", f"{c.loc['retiro_efectivo', 'participacion_monto']:.0%}", "del monto que sale de las cuentas"),
    ]
    cards = "".join(f'<div class="card"><div class="lbl">{l}</div><div class="val">{v}</div><div class="sub">{s}</div></div>' for l, v, s in tarjetas)
    filas_camp = "".join(
        f"<tr><td>{x.producto}</td><td>{x.elegibles:,}</td><td>{x.excluidos_por_riesgo:,}</td><td>{x.en_lista:,}</td></tr>" for x in r.itertuples())
    filas_dq = "".join(f"<tr><td>{'✔' if d['ok'] else '✘'}</td><td>{d['nombre']}</td><td>{d['detalle']}</td></tr>" for d in dq)
    figuras = "".join(f'<figure><img src="{img64(v)}" alt="{k}"></figure>' for k, v in figs.items())
    html = f"""<!DOCTYPE html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Dashboard de KPIs por producto · corte {corte}</title>
<style>
body{{font-family:system-ui,-apple-system,Segoe UI,Roboto,sans-serif;margin:0;background:#f6f7f9;color:#191919}}
main{{max-width:1100px;margin:auto;padding:24px}} h1{{font-size:22px;margin:0 0 4px}} h2{{font-size:16px;margin:28px 0 8px}}
.meta{{color:#666;font-size:13px}} .cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:12px;margin-top:16px}}
.card{{background:#fff;border:1px solid #e6e6e6;border-radius:10px;padding:14px}} .lbl{{font-size:12px;color:#666}}
.val{{font-size:22px;font-weight:700;margin:4px 0}} .sub{{font-size:12px;color:#666}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(440px,1fr));gap:12px}}
figure{{background:#fff;border:1px solid #e6e6e6;border-radius:10px;margin:0;padding:10px}} img{{width:100%}}
table{{border-collapse:collapse;width:100%;background:#fff;font-size:13px}} th,td{{border-bottom:1px solid #eee;padding:6px 8px;text-align:left}}
th{{background:#fafafa}}
</style></head><body><main>
<h1>KPIs por producto y campañas · corte {corte}</h1>
<div class="meta">Generado por el engine (Spark {man['spark']}) en {man['segundos_total']} s · {man['controles_ok']} de {man['controles_total']} controles de calidad OK ·
Datos: Berka Dataset (PKDD'99), banco checo, 1993-1998, montos en coronas checas (CZK)</div>
<div class="cards">{cards}</div>
<h2>Indicadores</h2><div class="grid">{figuras}</div>
<h2>Campañas del corte</h2>
<table><tr><th>Campaña</th><th>Cumplen las reglas</th><th>Fuera por riesgo</th><th>En la lista</th></tr>{filas_camp}</table>
<h2>Controles de calidad</h2>
<table><tr><th></th><th>Control</th><th>Resultado</th></tr>{filas_dq}</table>
</main></body></html>"""
    ruta = RAIZ / "reports" / "dashboard_kpis.html"
    ruta.write_text(html, encoding="utf-8")
    return ruta


def main() -> None:
    figs = {
        "pasivos_y_activos": fig_pasivos_activos(),
        "canales": fig_canales(),
        "penetracion_por_segmento": fig_penetracion(),
        "calidad_por_cosecha": fig_cosechas(),
        "riesgo_por_sobregiro": fig_riesgo(),
        "campanas": fig_campanas(),
    }
    print("dashboard:", dashboard(figs))


if __name__ == "__main__":
    main()
