import os
import json
import threading
from ftplib import FTP
import pandas as pd
import customtkinter as ctk
from tkinter import filedialog, messagebox

# ================= CONFIG =================
FTP_HOST = "69.6.213.101"
FTP_USER = "senior@ftpbuiattearmazens.com.br"
FTP_PASS = "Outubro@2025"
FTP_PATH = "/midea/nf_venda/pdf_bkp"

CONFIG_FILE = "config.json"
HIST_FILE = "historico.json"

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# ================= UTIL =================
def carregar_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return {}

def salvar_config(data):
    with open(CONFIG_FILE, "w") as f:
        json.dump(data, f)

def carregar_historico():
    if os.path.exists(HIST_FILE):
        with open(HIST_FILE, "r") as f:
            return set(json.load(f))
    return set()

def salvar_historico(hist):
    with open(HIST_FILE, "w") as f:
        json.dump(list(hist), f)

# ================= APP =================
class RoboApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("Robô de NF")
        self.root.geometry("600x450")

        self.config = carregar_config()
        self.historico = carregar_historico()

        self.excel_path = self.config.get("excel", "")
        self.pasta_destino = self.config.get("pasta", "")

        self.criar_interface()

    def criar_interface(self):
        ctk.CTkLabel(self.root, text="Robô de Download de NF", font=("Arial", 20)).pack(pady=10)

        self.status_label = ctk.CTkLabel(self.root, text="Desconectado", text_color="red")
        self.status_label.pack(pady=5)

        ctk.CTkButton(self.root, text="Selecionar Excel", command=self.selecionar_excel).pack(pady=10)
        self.label_excel = ctk.CTkLabel(self.root, text=self.excel_path or "Nenhum Excel selecionado")
        self.label_excel.pack()

        ctk.CTkButton(self.root, text="Selecionar Pasta", command=self.selecionar_pasta).pack(pady=10)
        self.label_pasta = ctk.CTkLabel(self.root, text=self.pasta_destino or "Nenhuma pasta selecionada")
        self.label_pasta.pack()

        ctk.CTkButton(self.root, text="Iniciar Robô", command=self.iniciar_thread).pack(pady=20)

    def selecionar_excel(self):
        path = filedialog.askopenfilename(filetypes=[("Excel", "*.xlsx")])
        if path:
            self.excel_path = path
            self.label_excel.configure(text=path)
            self.salvar_config()

    def selecionar_pasta(self):
        path = filedialog.askdirectory()
        if path:
            self.pasta_destino = path
            self.label_pasta.configure(text=path)
            self.salvar_config()

    def salvar_config(self):
        salvar_config({
            "excel": self.excel_path,
            "pasta": self.pasta_destino
        })

    def iniciar_thread(self):
        threading.Thread(target=self.executar_robo, daemon=True).start()

    def conectar_ftp(self):
        try:
            ftp = FTP()
            ftp.connect(FTP_HOST, 21, timeout=10)
            ftp.login(FTP_USER, FTP_PASS)
            ftp.cwd(FTP_PATH)
            self.status_label.configure(text="Conectado", text_color="green")
            return ftp
        except:
            self.status_label.configure(text="Erro ao conectar", text_color="red")
            return None

    def executar_robo(self):
        if not self.excel_path or not self.pasta_destino:
            messagebox.showerror("Erro", "Selecione Excel e Pasta!")
            return

        ftp = self.conectar_ftp()
        if not ftp:
            return

        df = pd.read_excel(self.excel_path, usecols=[0])
        numeros = df.iloc[:, 0].dropna().astype(int)

        arquivos_ftp = ftp.nlst()
        novos_arquivos = []

        for numero in numeros:
            numero_formatado = f"{int(numero):07d}"

            arquivo_encontrado = None

            # 🔍 BUSCA TIPO CTRL + F
            for arquivo in arquivos_ftp:
                if numero_formatado in arquivo:
                    arquivo_encontrado = arquivo
                    break

            if not arquivo_encontrado:
                print(f"NF não encontrada: {numero_formatado}")
                continue

            caminho_local = os.path.join(self.pasta_destino, arquivo_encontrado)

            if arquivo_encontrado in self.historico:
                continue

            try:
                with open(caminho_local, "wb") as f:
                    ftp.retrbinary(f"RETR {arquivo_encontrado}", f.write)

                novos_arquivos.append(caminho_local)
                self.historico.add(arquivo_encontrado)

            except Exception as e:
                print(f"Erro ao baixar {arquivo_encontrado}: {e}")

        ftp.quit()
        salvar_historico(self.historico)

        # ================= IMPRESSÃO =================
        if novos_arquivos:
            resposta = messagebox.askyesno(
                "Impressão",
                f"{len(novos_arquivos)} PDFs baixados.\nDeseja imprimir?"
            )

            if resposta:
                self.imprimir_arquivos(novos_arquivos)
            else:
                messagebox.showinfo("Finalizado", "Download concluído sem impressão.")
                return

        else:
            messagebox.showinfo("Aviso", "Nenhum arquivo novo encontrado.")
            return

        messagebox.showinfo("Finalizado", "Download e impressão concluídos!")

    def imprimir_arquivos(self, arquivos):
        for arquivo in arquivos:
            try:
                os.startfile(arquivo, "print")
            except Exception as e:
                print(f"Erro ao imprimir {arquivo}: {e}")

    def run(self):
        self.root.mainloop()

# ================= RUN =================
if __name__ == "__main__":
    app = RoboApp()
    app.run()