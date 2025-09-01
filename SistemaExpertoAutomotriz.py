import clips
import tkinter as tk
from tkinter import messagebox

env = clips.Environment()

env.build("""
(deftemplate sintoma
    (slot nombre)
    (slot valor))
""")

env.build("""
(deftemplate diagnostico
    (slot falla))
""")


# Reglas

env.build("""
(defrule no-enciende
    (sintoma (nombre encendido) (valor no))
    =>
    (assert (diagnostico (falla "El vehículo no enciende, revisar batería o motor de arranque"))))
""")

env.build("""
(defrule enciende-falla-inestable
    (sintoma (nombre encendido) (valor si))
    (sintoma (nombre ralenti_inestable) (valor si))
    =>
    (assert (diagnostico (falla "Ralentí inestable: posible falla en inyectores o filtro de combustible"))))
""")

env.build("""
(defrule enciende-consumo-alto
    (sintoma (nombre encendido) (valor si))
    (sintoma (nombre consumo_alto) (valor si))
    =>
    (assert (diagnostico (falla "Consumo elevado de combustible: posible sensor de oxígeno o inyectores sucios"))))
""")

env.build("""
(defrule enciende-perdida-potencia
    (sintoma (nombre encendido) (valor si))
    (sintoma (nombre perdida_potencia) (valor si))
    =>
    (assert (diagnostico (falla "Pérdida de potencia: revisar bomba de combustible o sensor MAP"))))
""")

env.build("""
(defrule arranque-dificil-frio
    (sintoma (nombre encendido) (valor si))
    (sintoma (nombre arranque_frio) (valor si))
    =>
    (assert (diagnostico (falla "Dificultad de arranque en frío: posible sensor de temperatura de refrigerante o inyectores con fugas"))))
""")


# ********************* Interfaz **********************

class SistemaExpertoApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema Experto - Diagnóstico de Inyección Automotriz")
        
        self.sintomas = {
            "encendido": tk.StringVar(value="no"),
            "ralenti_inestable": tk.StringVar(value="no"),
            "consumo_alto": tk.StringVar(value="no"),
            "perdida_potencia": tk.StringVar(value="no"),
            "arranque_frio": tk.StringVar(value="no")
        }
        
        tk.Label(root, text="Diagnóstico de fallas en sistema de inyección", font=("Arial", 18, "bold")).pack(pady=10)

        self.crear_pregunta("¿El automóvil enciende?", "encendido")
        self.crear_pregunta("¿Presenta dificultad de arranque en frío?", "arranque_frio")
        self.crear_pregunta("¿Si enciende, presenta ralentí inestable?", "ralenti_inestable")
        self.crear_pregunta("¿Tiene consumo de combustible alto?", "consumo_alto")
        self.crear_pregunta("¿Presenta pérdida de potencia?", "perdida_potencia")

        tk.Button(root, text="Obtener diagnóstico", command=self.diagnosticar, bg="lightblue").pack(pady=15)

    def crear_pregunta(self, texto, clave):
        frame = tk.Frame(self.root)
        frame.pack(anchor="w", pady=15)
        tk.Label(frame, text=texto, font=("Arial", 13)).pack(side="left")
        tk.Radiobutton(frame, text="Sí", variable=self.sintomas[clave], value="si").pack(side="left")
        tk.Radiobutton(frame, text="No", variable=self.sintomas[clave], value="no").pack(side="left")

    def diagnosticar(self):
        env.reset()

        for clave, valor in self.sintomas.items():
            env.assert_string(f"(sintoma (nombre {clave}) (valor {valor.get()}))")

        env.run()

        diagnosticos = [str(f["falla"]) for f in env.facts() if f.template.name == "diagnostico"]

        if diagnosticos:
            messagebox.showinfo("Diagnóstico", "\n".join(diagnosticos))
        else:
            messagebox.showinfo("Diagnóstico", "No se encontraron fallas con los síntomas ingresados.")


# ********************* Main *********************
if __name__ == "__main__":
    root = tk.Tk()
    app = SistemaExpertoApp(root)
    root.mainloop()
    