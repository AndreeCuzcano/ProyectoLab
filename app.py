import gspread
import pandas as pd
from flask import Flask, render_template

NOMBRE_SHEET = "LabFinal_Data_Cuzcano"

app = Flask(__name__)


def cargar_datos():
    cliente = gspread.service_account(filename="credentials.json")
    hoja = cliente.open(NOMBRE_SHEET).sheet1
    return pd.DataFrame(hoja.get_all_records())


@app.route("/")
def inicio():
    try:
        df = cargar_datos()
        df["Cantidad"] = pd.to_numeric(df["Cantidad"], errors="coerce")
        df["Precio"] = pd.to_numeric(df["Precio"], errors="coerce")
        df["Total"] = df["Cantidad"] * df["Precio"]

        total_registros = len(df)
        suma_ventas = round(df["Total"].sum(), 2)
        precio_maximo = df["Precio"].max()

        resumen = (
            df.groupby("Categoria")
            .agg(Registros=("ID", "count"), Ventas=("Total", "sum"))
            .reset_index()
            .to_dict("records")
        )

        return render_template(
            "index.html",
            total_registros=total_registros,
            suma_ventas=suma_ventas,
            precio_maximo=precio_maximo,
            resumen=resumen,
            columnas=list(df.columns),
            filas=df.to_dict("records"),
            error=None,
        )
    except Exception as e:
        return render_template("index.html", error=str(e)), 500



if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)