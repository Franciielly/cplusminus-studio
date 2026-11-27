
import tkinter as tk
from tkinter import ttk
from tkinter.scrolledtext import ScrolledText

from cplusminus import run_program, LanguageError


class CPlusMinusStudio:
    def __init__(self, root):
        self.root = root
        self.root.title("C+- Studio")
        self.root.geometry("1100x750")
        self.root.minsize(850, 600)

        self.root.configure(bg="#f3f4f6")

        self.create_interface()

    def create_interface(self):
        # Cabeçalho
        header = tk.Frame(self.root, bg="#263c5a", height=65)
        header.pack(fill="x")
        header.pack_propagate(False)

        title = tk.Label(
            header,
            text="C+- Studio",
            font=("Arial", 20, "bold"),
            fg="white",
            bg="#263c5a"
        )
        title.pack(side="left", padx=20, pady=15)

        subtitle = tk.Label(
            header,
            text="Ambiente educacional de programação",
            font=("Arial", 10),
            fg="#dbeafe",
            bg="#263c5a"
        )
        subtitle.pack(side="left", padx=10, pady=20)

        # Barra de ferramentas
        toolbar = tk.Frame(self.root, bg="#f3f4f6")
        toolbar.pack(fill="x", padx=15, pady=10)

        ttk.Button(
            toolbar,
            text="▶ Executar",
            command=self.execute_code
        ).pack(side="left", padx=5)

        ttk.Button(
            toolbar,
            text="Limpar código",
            command=self.clear_code
        ).pack(side="left", padx=5)

        ttk.Button(
            toolbar,
            text="Limpar saída",
            command=self.clear_output
        ).pack(side="left", padx=5)

        # Área do editor
        editor_frame = ttk.LabelFrame(
            self.root,
            text="Editor de código"
        )
        editor_frame.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=5
        )

        self.editor = ScrolledText(
            editor_frame,
            height=13,
            font=("Consolas", 12),
            wrap="none",
            undo=True
        )
        self.editor.pack(fill="both", expand=True, padx=8, pady=8)

        exemplo = '''# Exemplo de programa

cria nota1 = 8
cria nota2 = 6

cria media = (nota1 + nota2) / 2

mostrar("Media: " + media)

explicar((nota1 + nota2) / 2)
'''

        self.editor.insert("1.0", exemplo)

        # Painéis inferiores
        bottom = ttk.Panedwindow(
            self.root,
            orient=tk.HORIZONTAL
        )
        bottom.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        # Painel de saída
        output_frame = ttk.LabelFrame(
            bottom,
            text="Saída e explicações"
        )

        self.output = ScrolledText(
            output_frame,
            height=12,
            font=("Consolas", 11),
            wrap="word",
            state="disabled"
        )
        self.output.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        self.output.tag_config(
            "heading",
            foreground="#2563eb",
            font=("Consolas", 11, "bold")
        )

        self.output.tag_config(
            "success",
            foreground="#15803d"
        )

        self.output.tag_config(
            "error",
            foreground="#dc2626"
        )

        # Painel de variáveis
        variables_frame = ttk.LabelFrame(
            bottom,
            text="Variáveis"
        )

        self.variables_table = ttk.Treeview(
            variables_frame,
            columns=("value", "type"),
            show="headings",
            height=10
        )

        self.variables_table.heading(
            "value",
            text="Valor"
        )

        self.variables_table.heading(
            "type",
            text="Tipo"
        )

        self.variables_table.heading(
            "#0",
            text="Variável"
        )

        self.variables_table["columns"] = ("name", "value", "type")
        self.variables_table["show"] = "headings"

        self.variables_table.heading(
            "name",
            text="Nome"
        )

        self.variables_table.column(
            "name",
            width=100,
            anchor="center"
        )

        self.variables_table.column(
            "value",
            width=110,
            anchor="center"
        )

        self.variables_table.column(
            "type",
            width=90,
            anchor="center"
        )

        self.variables_table.pack(
            fill="both",
            expand=True,
            padx=5,
            pady=5
        )

        bottom.add(output_frame, weight=3)
        bottom.add(variables_frame, weight=2)

    def write_output(self, message, tag=None):
        self.output.configure(state="normal")
        self.output.insert("end", str(message) + "\n", tag)
        self.output.configure(state="disabled")
        self.output.see("end")

    def clear_output(self):
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")

        for item in self.variables_table.get_children():
            self.variables_table.delete(item)

    def clear_code(self):
        self.editor.delete("1.0", "end")

    def update_variables(self, variables):
        # Limpa os dados anteriores
        for item in self.variables_table.get_children():
            self.variables_table.delete(item)

        # Insere as variáveis da execução atual
        for name, value in variables.items():
            displayed_value = getattr(value, "value", value)

            if isinstance(displayed_value, str):
                variable_type = "Texto"
            elif isinstance(displayed_value, bool):
                variable_type = "Booleano"
            elif isinstance(displayed_value, int):
                variable_type = "Inteiro"
            elif isinstance(displayed_value, float):
                variable_type = "Decimal"
            else:
                variable_type = type(displayed_value).__name__

            self.variables_table.insert(
                "",
                "end",
                values=(
                    name,
                    str(displayed_value),
                    variable_type
                )
            )

    def execute_code(self):
        source = self.editor.get("1.0", "end-1c").strip()

        self.clear_output()

        if not source:
            self.write_output(
                "Digite algum código antes de executar.",
                "error"
            )
            return

        # Dicionário que armazena as variáveis do programa
        variables = {}

        try:
            results = run_program(source, variables)

            self.write_output(
                "Programa executado com sucesso!",
                "success"
            )

            for result in results:
                self.write_output(result)

            # Atualiza o painel com as variáveis criadas
            self.update_variables(variables)

        except LanguageError as error:
            self.write_output(
                f"Erro na linguagem: {error}",
                "error"
            )
            self.update_variables(variables)

        except RecursionError:
            self.write_output(
                "Erro: limite de recursão atingido.",
                "error"
            )
            self.update_variables(variables)

        except Exception as error:
            self.write_output(
                f"Erro inesperado: {error}",
                "error"
            )
            self.update_variables(variables)


def main():
    root = tk.Tk()
    CPlusMinusStudio(root)
    root.mainloop()


if __name__ == "__main__":
    main()
