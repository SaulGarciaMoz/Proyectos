import customtkinter as ctk
from tkinter import filedialog
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from analysis import run_linear_regression, run_logistic_regression, run_kmeans
import os

# Configuración de tema y colores
ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

class PreviewWindow(ctk.CTkToplevel):
    def __init__(self, df, parent=None):
        super().__init__(parent)
        self.title("Previsualización de Datos")
        self.geometry("800x600")
        
        # Frame de información
        info_frame = ctk.CTkFrame(self)
        info_frame.pack(padx=20, pady=10, fill="x")
        
        # Mostrar información del DataFrame
        info_text = f"Dimensiones: {df.shape[0]} filas × {df.shape[1]} columnas\n"
        info_text += f"Columnas: {', '.join(df.columns)}\n"
        info_text += "Tipos de datos:\n" + "\n".join(f"  {col}: {str(dtype)}" for col, dtype in df.dtypes.items())
        
        ctk.CTkLabel(info_frame, text=info_text, justify="left").pack(padx=10, pady=10)
        
        # Frame para la tabla
        table_frame = ctk.CTkFrame(self)
        table_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Crear tabla con los primeros 100 registros
        preview_df = df.head(100)
        
        # Crear headers
        for j, col in enumerate(preview_df.columns):
            ctk.CTkLabel(
                table_frame,
                text=str(col),
                font=("Helvetica", 12, "bold"),
                fg_color="#2986cc",
                text_color="white",
                width=120
            ).grid(row=0, column=j, padx=1, pady=1, sticky="nsew")
        
        # Crear celdas con datos
        for i, row in enumerate(preview_df.values, 1):
            for j, value in enumerate(row):
                ctk.CTkLabel(
                    table_frame,
                    text=str(value),
                    width=120,
                    height=25,
                    fg_color=("#F8F9FA" if i % 2 == 0 else "#FFFFFF")
                ).grid(row=i, column=j, padx=1, pady=1, sticky="nsew")
        
        # Configurar expansión de columnas
        for j in range(len(preview_df.columns)):
            table_frame.grid_columnconfigure(j, weight=1)
        
        # Botón para cerrar
        ctk.CTkButton(
            self,
            text="Cerrar",
            command=self.destroy,
            fg_color="#2986cc",
            hover_color="#1f669b"
        ).pack(pady=10)

class ResultWindow(ctk.CTkToplevel):
    def __init__(self, result_data, parent=None):
        super().__init__(parent)
        self.title("Resultados del Análisis")
        self.geometry("800x600")
        
        # Frame para información
        info_frame = ctk.CTkFrame(self)
        info_frame.pack(padx=20, pady=10, fill="x")
        
        # Mostrar información del modelo
        model_info = result_data["model_info"]
        variables = result_data["variables"]
        
        info_text = f"Variables analizadas:\n{variables['x']} vs {variables['y']}\n\n"
        for key, value in model_info.items():
            if isinstance(value, float):
                info_text += f"{key}: {value:.4f}\n"
            else:
                info_text += f"{key}: {value}\n"
        
        ctk.CTkLabel(info_frame, text=info_text, justify="left").pack(padx=10, pady=10)
        
        # Frame para la gráfica
        plot_frame = ctk.CTkFrame(self)
        plot_frame.pack(padx=20, pady=10, fill="both", expand=True)
        
        # Mostrar la gráfica
        canvas = FigureCanvasTkAgg(result_data["plot"], plot_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        
        # Botón para volver
        ctk.CTkButton(self, text="Volver", command=self.destroy).pack(pady=10)

class App(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        # Configuración de la ventana principal
        self.title("Analizador de Datos - Proyecto BI")
        self.geometry("600x400")
        self.configure(fg_color=("#FAFAFA", "#FAFAFA"))
        
        self.file_path = None
        self.df = None
        
        # Frame principal
        main_frame = ctk.CTkFrame(self, fg_color=("#FFFFFF", "#FFFFFF"))
        main_frame.pack(padx=20, pady=20, fill="both", expand=True)
        
        # Título
        ctk.CTkLabel(
            main_frame, 
            text="Análisis de Datos",
            font=("Helvetica", 24, "bold")
        ).pack(pady=20)
        
        # Frame para archivo
        file_frame = ctk.CTkFrame(main_frame)
        file_frame.pack(padx=10, pady=10, fill="x")
        
        self.file_label = ctk.CTkLabel(file_frame, text="Ningún archivo seleccionado", text_color="gray")
        self.file_label.pack(side="left", padx=10)
        
        button_frame = ctk.CTkFrame(file_frame, fg_color="transparent")
        button_frame.pack(side="right")
        
        self.preview_button = ctk.CTkButton(
            button_frame,
            text="Previsualizar",
            command=self.preview_data,
            state="disabled",
            fg_color="#2986cc",
            hover_color="#1f669b"
        )
        self.preview_button.pack(side="right", padx=5)
        
        ctk.CTkButton(
            button_frame,
            text="Cargar archivo",
            command=self.load_file,
            fg_color="#2986cc",
            hover_color="#1f669b"
        ).pack(side="right", padx=5)
        
        # Selector de algoritmo
        algo_frame = ctk.CTkFrame(main_frame)
        algo_frame.pack(padx=10, pady=20, fill="x")
        
        ctk.CTkLabel(algo_frame, text="Seleccione el algoritmo:").pack(pady=5)
        
        self.combo_algo = ctk.CTkOptionMenu(
            algo_frame,
            values=["Regresión Lineal", "Regresión Logística", "K-Means"],
            fg_color="#2986cc",
            button_color="#1f669b"
        )
        self.combo_algo.pack(pady=5)
        
        # Botón de análisis
        self.analyze_button = ctk.CTkButton(
            main_frame,
            text="Ejecutar análisis",
            command=self.run_analysis,
            state="disabled",
            fg_color="#2986cc",
            hover_color="#1f669b"
        )
        self.analyze_button.pack(pady=20)
    
    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("CSV/XLSX", "*.csv *.xlsx")])
        if path:
            self.file_path = path
            self.df = pd.read_csv(path) if path.endswith(".csv") else pd.read_excel(path)
            filename = os.path.basename(path)
            self.file_label.configure(
                text=f"Archivo: {filename} ({len(self.df)} filas)",
                text_color="#2986cc"
            )
            self.analyze_button.configure(state="normal")
            self.preview_button.configure(state="normal")
    
    def preview_data(self):
        if self.df is not None:
            PreviewWindow(self.df, self)
    
    def run_analysis(self):
        if self.df is None:
            return
        
        plt.close('all')  # Limpiar figuras anteriores
        
        algo = self.combo_algo.get()
        if algo == "K-Means":
            result = run_kmeans(self.df)
        elif algo == "Regresión Lineal":
            result = run_linear_regression(self.df)
        elif algo == "Regresión Logística":
            result = run_logistic_regression(self.df)
        
        if result["success"]:
            ResultWindow(result, self)
        else:
            dialog = ctk.CTkInputDialog(
                text=result["message"],
                title="Error en el análisis"
            )

if __name__ == "__main__":
    app = App()
    app.mainloop()
