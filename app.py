from flask import Flask, render_template, request, redirect, url_for, flash
import csv
import os
from datetime import datetime

app = Flask(__name__)
app.secret_key = "segredo_simples_para_flash"

ARQUIVO_DADOS = os.path.join(os.path.dirname(__file__), "dados_saude.csv")


def inicializar_csv():
    if not os.path.exists(ARQUIVO_DADOS):
        with open(ARQUIVO_DADOS, mode="w", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            escritor.writerow([
                "nome", "data",
                "pressao_sistolica", "pressao_diastolica",
                "glicemia", "peso"
            ])


@app.route("/", methods=["GET", "POST"])
def index():
    inicializar_csv()

    if request.method == "POST":
        nome = request.form.get("nome", "").strip()
        sist = request.form.get("pressao_sist", "").strip()
        dias = request.form.get("pressao_dias", "").strip()
        glic = request.form.get("glicemia", "").strip()
        peso = request.form.get("peso", "").strip()

        if not nome or not sist or not dias or not glic or not peso:
            flash("Preencha todos os campos.", "erro")
            return redirect(url_for("index"))

        try:
            sist = int(sist)
            dias = int(dias)
            glic = float(glic)
            peso = float(peso)
        except ValueError:
            flash("Use apenas números nos campos de pressão, glicemia e peso.", "erro")
            return redirect(url_for("index"))

        data = datetime.today().strftime("%d/%m/%Y")

        with open(ARQUIVO_DADOS, "a", newline="", encoding="utf-8") as f:
            escritor = csv.writer(f)
            escritor.writerow([nome, data, sist, dias, glic, peso])

        flash("Dados salvos com sucesso!", "sucesso")
        return redirect(url_for("index"))

    return render_template("index.html")


@app.route("/listar", methods=["GET", "POST"])
def listar():
    inicializar_csv()
    registros = []
    nome_busca = ""

    if request.method == "POST":
        nome_busca = request.form.get("nome_busca", "").strip()

        if not nome_busca:
            flash("Digite um nome para buscar.", "erro")
            return redirect(url_for("listar"))

        with open(ARQUIVO_DADOS, "r", encoding="utf-8") as f:
            leitor = csv.DictReader(f)
            for linha in leitor:
                if linha["nome"].strip().lower() == nome_busca.lower():
                    registros.append(linha)

        if not registros:
            flash("Nenhum registro encontrado para esse nome.", "erro")

    return render_template("listar.html", registros=registros, nome_busca=nome_busca)


if __name__ == "__main__":
    app.run(debug=True)