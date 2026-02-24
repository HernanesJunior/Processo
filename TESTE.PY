import tkinter as tk
from tkinter import ttk, messagebox
from ttkbootstrap import Style
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime
import os

# Configurações Iniciais
postos_motivos = {
    'Raku-Raku': [
        'Falta de bandeja', 'Ligar Cabine', 'Acumulo de bandeja', 'Sincronismos',
        'Alimentação', 'Engate', 'Falta de Dispositivos', 'Troca de Cor',
        'Falha de Pistola Automática', 'Atraso Aspiração', 'Ar-condicionado Cabine',
        'Troca de Pintor', 'Falha de Pistola Manual', 'Outros'
    ],
    'Carregamento': [
        'Tempo de Pausa intervalos', 'Falta de peça', 'Temperatura Estufa',
        'Mal Funcionamento Ebara', 'Falta de Espaço', 'Outros'
    ],
    'Inspeção': [
        'Falta de tinta', 'Lixo na Peça', 'Falta de Colaborador',
        'Fosfato na peça', 'Falha no Equipamento', 'Outros'
    ],
    'Descarregamento': [
        'HG/ELO Empenado para Robô', 'Queda de HG na Célula do Robô',
        'Sensor Robô Motoman', 'Sensor Robô Fanuc', 'Trans. Fora de Tempo para Robô',
        'Power Free Parou', 'Falta de Sincronismo', 'Falha no Pega do Robô',
        'Falha no Pega Robô Motoman', 'Acumulo de Bandeja no Robô',
        'Trans. LSA Parou', 'Falha de Pistão/LS Power Free',
        'Chassi Descendo Moldado', 'Falta de Espaço', 'Outros'
    ],
    'Geral': [
        'Processo parado', 'reunião setorial'
    ]
}

paradas_ativas = []
historico_paradas = []
cores_borda_posto = {
    'Raku-Raku': 'blue',
    'Carregamento': 'orange',
    'Inspeção': 'purple',
    'Descarregamento': 'green'
}

def atualizar_motivos(event=None):
    posto = combo_posto.get()
    motivos = postos_motivos.get(posto, [])
    combo_motivo['values'] = motivos
    if motivos:
        combo_motivo.current(0)
    # Se o posto for selecionado, reativa o Entry de "Outros" e limpa o valor
    if posto:
        entry_outro_motivo.config(state='normal')
        entry_outro_motivo.delete(0, tk.END)
    else:
        entry_outro_motivo.config(state='disabled')
        entry_outro_motivo.delete(0, tk.END)
        combo_motivo['values'] = []
        combo_motivo.set('')

def iniciar_parada():
    posto = combo_posto.get()
    motivo_selecionado = combo_motivo.get()
    outro_motivo = entry_outro_motivo.get().strip()

    if not posto:
        messagebox.showerror('Erro', 'Selecione o posto!')
        return

    if motivo_selecionado == 'Outros':
        if not outro_motivo:
            messagebox.showerror('Erro', 'Descreva o motivo em "Outros"!')
            return
        motivo_final = outro_motivo
    elif not motivo_selecionado:
        messagebox.showerror('Erro', 'Selecione ou descreva o motivo!')
        return
    else:
        motivo_final = motivo_selecionado

    inicio = datetime.now()
    paradas_ativas.append({'posto': posto, 'motivo': motivo_final, 'inicio': inicio})
    atualizar_interface()
    # Limpar o campo "Outros" após iniciar a parada
    entry_outro_motivo.delete(0, tk.END)
    # Resetar a seleção do combobox de motivo para evitar duplicações acidentais
    combo_motivo.set('')

def finalizar_parada(index):
    parada = paradas_ativas.pop(index)
    fim = datetime.now()
    duracao = (fim - parada['inicio']).total_seconds()
    historico_paradas.append({
        'posto': parada['posto'],
        'motivo': parada['motivo'],
        'inicio': parada['inicio'].strftime('%d/%m/%Y, %H:%M:%S'),
        'fim': fim.strftime('%d/%m/%Y, %H:%M:%S'),
        'duracao': int(duracao)
    })
    atualizar_interface()
    atualizar_posto_mais_afetado()

def exportar_excel():
    if not historico_paradas:
        messagebox.showinfo('Info', 'Nenhuma parada para exportar!')
        return
    df = pd.DataFrame(historico_paradas)
    df.to_excel('historico_paradas.xlsx', index=False)
    messagebox.showinfo('Exportado', 'Histórico exportado para historico_paradas.xlsx!')

def limpar_historico():
    if messagebox.askyesno('Confirmação', 'Deseja realmente limpar o histórico?'):
        historico_paradas.clear()
        atualizar_interface()
        atualizar_posto_mais_afetado()

def sair_sistema():
    if messagebox.askyesno('Sair', 'Deseja realmente sair do sistema?'):
        app.destroy()


def atualizar_posto_mais_afetado():
    if historico_paradas:
        postos = [p['posto'] for p in historico_paradas]
        posto_mais_afetado = max(set(postos), key=postos.count)
    else:
        posto_mais_afetado = "-"
    lbl_posto_afetado.config(text=f"Posto Mais Afetado:\n{posto_mais_afetado}")

def gerar_dashboard_graficos():
    if not historico_paradas:
        messagebox.showinfo('Info', 'Nenhuma parada para gerar gráfico!')
        return

    # Cria uma figura com 3 subplots lado a lado
    fig, axes = plt.subplots(1, 3, figsize=(15, 4))  # 15 de largura, 4 de altura

    # Gráfico 1: Frequência de Motivos
    gerar_grafico_frequencia_motivos(axes[0])

    # Gráfico 2: Tempo Total por Posto
    gerar_grafico_tempo_postos(axes[1])

    # Gráfico 3: Percentual de Tempo por Motivo
    gerar_grafico_percentual_motivos(axes[2])

    # Ajustar layout para não ficar cortado
    plt.tight_layout()

    # Exibir tudo junto
    exibir_grafico(fig)

def gerar_grafico_frequencia_motivos(ax):
    motivos = [p['motivo'] for p in historico_paradas]
    contagem = {}
    for motivo in motivos:
        contagem[motivo] = contagem.get(motivo, 0) + 1

    ax.bar(contagem.keys(), contagem.values(), color='cornflowerblue')
    ax.set_title('Frequência de Motivos')
    ax.set_ylabel('Ocorrências')
    ax.set_xlabel('Motivo')
    ax.tick_params(axis='x', rotation=45)

def gerar_grafico_tempo_postos(ax):
    tempo_postos = {}
    for parada in historico_paradas:
        tempo_postos[parada['posto']] = tempo_postos.get(parada['posto'], 0) + parada['duracao']

    ax.bar(tempo_postos.keys(), tempo_postos.values(), color='mediumseagreen')
    ax.set_title('Tempo Total por Posto')
    ax.set_ylabel('Tempo (s)')
    ax.set_xlabel('Posto')
    ax.tick_params(axis='x', rotation=45)

def gerar_grafico_percentual_motivos(ax):
    tempo_motivos = {}
    total_tempo = sum(p['duracao'] for p in historico_paradas)

    for parada in historico_paradas:
        tempo_motivos[parada['motivo']] = tempo_motivos.get(parada['motivo'], 0) + parada['duracao']

    motivos = list(tempo_motivos.keys())
    percentuais = [(v / total_tempo) * 100 for v in tempo_motivos.values()]

    ax.bar(motivos, percentuais, color='tomato')
    ax.set_title('Distribuição de Tempo (%)')
    ax.set_ylabel('Percentual (%)')
    ax.set_xlabel('Motivo')
    ax.tick_params(axis='x', rotation=45)

def exibir_grafico(fig):
    janela_grafico = tk.Toplevel()
    janela_grafico.title('Dashboard de Análise')
    janela_grafico.geometry('1200x500')  # Deixa a janela já no tamanho bom
    canvas = FigureCanvasTkAgg(fig, master=janela_grafico)
    canvas.draw()
    canvas.get_tk_widget().pack(fill='both', expand=True)


def atualizar_interface():
    for widget in frame_paradas_ativas.winfo_children():
        widget.destroy()
    for widget in frame_historico.winfo_children():
        widget.destroy()
    for widget in frame_postos.winfo_children():
        widget.destroy()

    if paradas_ativas:
        for idx, parada in enumerate(paradas_ativas):
            lbl_texto_ativo = ttk.Label(frame_paradas_ativas, text=f"{parada['posto']} - {parada['motivo']} - Início: {parada['inicio'].strftime('%H:%M:%S')}", foreground='red')
            lbl_texto_ativo.grid(row=idx, column=0, sticky='w')
            btn = ttk.Button(frame_paradas_ativas, text='Finalizar', bootstyle='danger', command=lambda i=idx: finalizar_parada(i))
            btn.grid(row=idx, column=1)

    total_paradas = len(historico_paradas)
    tempo_total = sum(p['duracao'] for p in historico_paradas)
    lbl_total_paradas.config(text=f"Total de Paradas:\n{total_paradas}")
    lbl_tempo_total.config(text=f"Tempo Total (s):\n{tempo_total}")
    atualizar_posto_mais_afetado()

    # Configurar o weight das colunas da frame_postos para redimensionamento
    for i in range(len(postos_motivos)):
        frame_postos.columnconfigure(i, weight=1)

    for idx, posto in enumerate(postos_motivos.keys()):
        cor_borda = cores_borda_posto.get(posto, 'gray')
        frame = ttk.Frame(frame_postos, relief='solid', style=f"{cor_borda}.TFrame", padding=(10, 10))
        frame.grid(row=0, column=idx, padx=10, pady=10, sticky='nsew') # sticky='nsew' para o frame se expandir
        frame.columnconfigure(0, weight=1) # Para responsividade horizontal dentro do frame (se usar grid interno)

        paradas_posto = [p for p in historico_paradas if p['posto'] == posto]
        tempo_posto = sum(p['duracao'] for p in paradas_posto)
        status = 'Operacional'
        cor_texto_status = 'green'

        if paradas_posto:
            status = 'Com Paradas'
            cor_texto_status = 'orange'

        for ativa in paradas_ativas:
            if ativa['posto'] == posto:
                status = 'Parada Ativa'
                cor_texto_status = 'red'
                break

        # Usando pack com fill='x' e expand=True para responsividade horizontal do texto

        ttk.Label(frame, text=posto, font=('Arial', 14, 'bold')).pack(pady=5, fill='x', expand=True)
        ttk.Label(frame, text=f"Paradas: {len(paradas_posto)}", font=('Arial', 9)).pack(pady=2, fill='x', expand=True)
        ttk.Label(frame, text=f"Tempo total: {tempo_posto}s", font=('Arial', 9)).pack(pady=2, fill='x', expand=True)
        ttk.Label(frame, text=f"Status: {status}", foreground=cor_texto_status, font=('Arial', 9)).pack(pady=5, fill='x', expand=True)

    cols = ('Posto', 'Motivo', 'Início', 'Fim', 'Duração (s)')
    tree = ttk.Treeview(frame_historico, columns=cols, show='headings')
    for col in cols:
        tree.heading(col, text=col, anchor='center')  # Centralizar o cabeçalho
        tree.column(col, anchor='center')          # Centralizar os dados

    for p in historico_paradas:
        tree.insert('', 'end', values=(p['posto'], p['motivo'], p['inicio'], p['fim'], p['duracao']))
    tree.pack(fill='both', expand=True)

app = tk.Tk()
app.title('Controle de Paradas')
app.geometry('1200x900')
app.resizable(True, True) # Permite redimensionar a janela
style = Style("flatly")

for cor in cores_borda_posto.values():
    style.configure(f"{cor}.TFrame", background='white', bordercolor=cor, borderwidth=4, relief='solid')
style.configure("gray.TFrame", background='white', bordercolor='gray', borderwidth=4, relief='solid')

# Criar o notebook
notebook = ttk.Notebook(app)
notebook.pack(fill='both', expand=True)

# Frames do notebook
frame_dashboard = ttk.Frame(notebook)
frame_graficos = ttk.Frame(notebook)
notebook.add(frame_dashboard)
# notebook.add(frame_graficos, text='Gráficos') # Remova esta linha

# Configurar o redimensionamento das linhas e colunas do frame_dashboard
frame_dashboard.grid_columnconfigure(0, weight=1)
frame_dashboard.grid_rowconfigure(1, weight=0) # Paradas Ativas
frame_dashboard.grid_rowconfigure(2, weight=0) # Indicadores
frame_dashboard.grid_rowconfigure(3, weight=1) # Postos
frame_dashboard.grid_rowconfigure(4, weight=1) # Histórico
frame_dashboard.grid_rowconfigure(5, weight=0) # Botões

# Topo: Títulos, Combobox e Botão de Iniciar
# Topo: Títulos, Combobox e Botão de Iniciar
frame_topo = ttk.Frame(frame_dashboard, padding=10)
frame_topo.grid(row=0, column=0, sticky='ew', padx=10)

# Frame para os títulos
frame_titulo = ttk.Frame(frame_topo)
frame_titulo.grid(row=0, column=0, columnspan=3, pady=(0, 10), sticky='n')


lbl_titulo = ttk.Label(frame_titulo, text='Controle de Paradas de Processo', font=('Arial', 18, 'bold'))
lbl_titulo.pack()
lbl_subtitulo = ttk.Label(frame_titulo, text='Pintura Metal SPC PÓ', font=('Arial', 14))
lbl_subtitulo.pack()

# Label para o Combobox de Posto
lbl_posto = ttk.Label(frame_topo, text='Posto')
lbl_posto.grid(row=1, column=0, padx=5, sticky='sw') # Usei 'sw' para alinhar à parte inferior esquerda

combo_posto = ttk.Combobox(frame_topo, values=list(postos_motivos.keys()), state='readonly')
combo_posto.grid(row=2, column=0, padx=5, sticky='nw') # Usei 'nw' para alinhar à parte superior esquerda
combo_posto.bind('<<ComboboxSelected>>', atualizar_motivos)

# Label para o Combobox de Motivo
lbl_motivo = ttk.Label(frame_topo, text='Motivo')
lbl_motivo.grid(row=1, column=1, padx=5, sticky='sw') # Usei 'sw'

combo_motivo = ttk.Combobox(frame_topo, values=[], state='readonly')
combo_motivo.grid(row=2, column=1, padx=5, sticky='nw') # Usei 'nw'

# Campo para escrever outros motivos
lbl_outro_motivo = ttk.Label(frame_topo, text='Outro Motivo')
lbl_outro_motivo.grid(row=1, column=2, padx=5, sticky='sw')

entry_outro_motivo = ttk.Entry(frame_topo)
entry_outro_motivo.grid(row=2, column=2, padx=5, sticky='ew')
entry_outro_motivo.insert(0, "Outro Motivo")
entry_outro_motivo.config(state='disabled') # Desabilitado inicialmente

# Atualizar a lista de motivos ao selecionar o posto
def on_posto_select(event):
    atualizar_motivos()
    posto_selecionado = combo_posto.get()
    if posto_selecionado:
        motivos = postos_motivos.get(posto_selecionado, [])
        combo_motivo['values'] = motivos
        if 'Outros' in motivos:
            # Se "Outros" estiver na lista, o campo de entrada é habilitado quando "Outros" for selecionado
            def on_motivo_select(event_motivo):
                if combo_motivo.get() == 'Outros':
                    entry_outro_motivo.config(state='normal')
                    entry_outro_motivo.focus()
                else:
                    entry_outro_motivo.config(state='disabled')
                    entry_outro_motivo.delete(0, tk.END) # Limpa o campo se outro motivo for selecionado
            combo_motivo.bind('<<ComboboxSelected>>', on_motivo_select)
        else:
            entry_outro_motivo.config(state='disabled')
            entry_outro_motivo.delete(0, tk.END)
    else:
        combo_motivo['values'] = []
        combo_motivo.set('')
        entry_outro_motivo.config(state='disabled')
        entry_outro_motivo.delete(0, tk.END)

combo_posto.bind('<<ComboboxSelected>>', on_posto_select)

btn_iniciar = ttk.Button(frame_topo, text='Iniciar Parada', bootstyle='success', command=iniciar_parada)
btn_iniciar.grid(row=2, column=3, padx=5, sticky='w') # Move o botão para a mesma linha dos Combobox

# Paradas Ativas
# Continuação...

frame_paradas_ativas = ttk.LabelFrame(frame_dashboard, text='Paradas Ativas', padding=10)
frame_paradas_ativas.grid(row=1, column=0, sticky='ew', padx=10, pady=(15, 5))

# Indicadores principais
frame_indicadores = ttk.Frame(frame_dashboard, padding=10)
frame_indicadores.grid(row=2, column=0, sticky='ew', padx=10, pady=(5, 15))
frame_indicadores.columnconfigure(0, weight=1)
frame_indicadores.columnconfigure(1, weight=1)
frame_indicadores.columnconfigure(2, weight=1)
lbl_total_paradas = ttk.Label(frame_indicadores, text='Total de Paradas:\n0', font=('Arial', 15, 'bold'), background='dodgerblue', foreground='white', padding=10)
lbl_total_paradas.grid(row=0, column=0, sticky='nsew', padx=5, ipadx=40, ipady=30)
lbl_tempo_total = ttk.Label(frame_indicadores, text='Tempo Total (s):\n0', font=('Arial', 15, 'bold'), background='mediumslateblue', foreground='white', padding=10)
lbl_tempo_total.grid(row=0, column=1, sticky='nsew', padx=5, ipadx=40, ipady=30)
lbl_posto_afetado = ttk.Label(frame_indicadores, text='Posto Mais Afetado:\n-', font=('Arial', 15, 'bold'), background='#10b981', foreground='white', padding=10)
lbl_posto_afetado.grid(row=0, column=2, sticky='nsew', padx=5, ipadx=40, ipady=30)

# Postos
frame_postos = ttk.LabelFrame(frame_dashboard, text='Paradas por Posto', padding=10)
frame_postos.grid(row=3, column=0, sticky='nsew', padx=10, pady=10) # sticky='nsew' para expandir verticalmente

# Histórico
frame_historico = ttk.LabelFrame(frame_dashboard, text='Histórico de Paradas', padding=10)
frame_historico.grid(row=4, column=0, sticky='nsew', padx=10, pady=10) # sticky='nsew' para expandir verticalmente
# Histórico
frame_historico = ttk.LabelFrame(frame_dashboard, text='Histórico de Paradas', padding=10)
frame_historico.grid(row=4, column=0,sticky='nsew', padx=10, pady=10)

# Botões inferiores
frame_botoes = ttk.Frame(frame_dashboard, padding=10)
frame_botoes.grid(row=5, column=0,sticky='ew', padx=10, pady=10)

btn_exportar = ttk.Button(frame_botoes, text='Exportar Histórico', bootstyle='success', command=exportar_excel)
btn_exportar.pack(side='right', padx=5)

btn_limpar = ttk.Button(frame_botoes, text='Limpar Histórico', bootstyle='danger', command=limpar_historico)
btn_limpar.pack(side='right', padx=5)

btn_graficos = ttk.Button(frame_botoes, text='Gerar Dashboard', bootstyle='primary', command=gerar_dashboard_graficos)
btn_graficos.pack(side='right', padx=5)

btn_sair = ttk.Button(frame_botoes, text='Sair', bootstyle='danger', command=sair_sistema)
btn_sair.pack(side='left', padx=5)

# Frame de Gráficos
frame_instrucao_graficos = ttk.Frame(frame_graficos, padding=20)
frame_instrucao_graficos.pack(fill='both', expand=True)

lbl_instrucao = ttk.Label(frame_instrucao_graficos, text='Para gerar os gráficos, vá até a aba "Dashboard" e clique em "Gerar Dashboard".', font=('Arial', 14))
lbl_instrucao.pack(pady=20)

# Atualiza a interface na inicialização
atualizar_interface()

# Loop principal
app.mainloop()