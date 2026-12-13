"""Interface grafica (customtkinter).

Importar este pacote configura o backend do matplotlib (TkAgg) e o tema do customtkinter,
antes de qualquer janela ou figura ser criada.
"""
import customtkinter as ctk
import matplotlib

matplotlib.use("TkAgg")
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("green")
