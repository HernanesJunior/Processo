import tkinter as tk
from tkinter import ttk, messagebox
from ttkbootstrap import Style
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime
import os
import json

# Configurações Iniciais
ARQUIVO_DADOS = 'dados_paradas/dados.json'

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
    ]
}

paradas_ativas = []
historico_paradas = []
cores_borda_posto = {
    'Raku-Raku': '#0066cc',
    'Carregamento': '#ff9900',
    'Inspeção': '#9900cc',
    'Descarregamento': '#00aa00'
}

# Cores da interface
COR_BACKGROUND = '#f0f2f5'
COR_PRIMARY = '#0066cc'
COR_SUCCESS = '#10b981'
COR_WARNING = '#f59e0b'
COR_DANGER = '#ef4444'

def salvar_dados():
    """Persiste o histórico de paradas em arquivo JSON"""
    try:
        os.makedirs(os.path.dirname(ARQUIVO_DADOS), exist_ok=True)
        dados = {'historico_paradas': historico_paradas}
        with open(ARQUIVO_DADOS, 'w', encoding='utf-8') as f:
            json.dump(dados, f, indent=2, ensure_ascii=False)
    except Exception as e:
        print(f"Erro ao salvar dados: {e}")

def carregar_dados():
    """Carrega o histórico de paradas do arquivo JSON"""
    global historico_paradas
    try:
        if os.path.exists(ARQUIVO_DADOS):
            with open(ARQUIVO_DADOS, 'r', encoding='utf-8') as f:
                dados = json.load(f)
                historico_paradas = dados.get('historico_paradas', [])
    except Exception as e:
        print(f"Erro ao carregar dados: {e}")
        historico_paradas = []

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
    if 0 <= index < len(paradas_ativas):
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
        salvar_dados()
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
    if messagebox.askyesno('Confirmação', 'Deseja realmente limpar o histórico?\nEsta ação não pode ser desfeita.'):
        historico_paradas.clear()
        salvar_dados()
        atualizar_interface()
        atualizar_posto_mais_afetado()
        messagebox.showinfo('Sucesso', 'Histórico foi limpo com sucesso!')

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

def gerar_grafico_frequencia_motivos():
    if not historico_paradas:
        messagebox.showinfo('Info', 'Nenhuma parada para gerar gráfico!')
        return

    motivos = [p['motivo'] for p in historico_paradas]
    contagem = {}
    for motivo in motivos:
        contagem[motivo] = contagem.get(motivo, 0) + 1

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(contagem.keys(), contagem.values(), color='cornflowerblue')
    ax.set_title('Frequência de Paradas por Motivo')
    ax.set_ylabel('Número de Ocorrências')
    ax.set_xlabel('Motivo')
    plt.xticks(rotation=45, ha='right')

    exibir_grafico(fig)

def gerar_grafico_tempo_postos():
    if not historico_paradas:
        messagebox.showinfo('Info', 'Nenhuma parada para gerar gráfico!')
        return

    tempo_postos = {}
    for parada in historico_paradas:
        tempo_postos[parada['posto']] = tempo_postos.get(parada['posto'], 0) + parada['duracao']

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(tempo_postos.keys(), tempo_postos.values(), color='mediumseagreen')
    ax.set_title('Tempo Total de Paradas por Posto')
    ax.set_ylabel('Tempo Total (segundos)')
    ax.set_xlabel('Posto')
    plt.xticks(rotation=45, ha='right')

    exibir_grafico(fig)

def gerar_grafico_percentual_motivos():
    if not historico_paradas:
        messagebox.showinfo('Info', 'Nenhuma parada para gerar gráfico!')
        return

    tempo_motivos = {}
    total_tempo = sum(p['duracao'] for p in historico_paradas)

    for parada in historico_paradas:
        tempo_motivos[parada['motivo']] = tempo_motivos.get(parada['motivo'], 0) + parada['duracao']

    motivos = list(tempo_motivos.keys())
    percentuais = [(v / total_tempo) * 100 for v in tempo_motivos.values()]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar(motivos, percentuais, color='tomato')
    ax.set_title('Distribuição de Tempo (%) por Motivo')
    ax.set_ylabel('Percentual (%)')
    ax.set_xlabel('Motivo')
    plt.xticks(rotation=45, ha='right')

    exibir_grafico(fig)

def exibir_grafico(fig):
    janela_grafico = tk.Toplevel()
    janela_grafico.title('Gráfico de Análise')

    canvas = FigureCanvasTkAgg(fig, master=janela_grafico)
    canvas.draw()
    canvas.get_tk_widget().pack(fill='both', expand=True)

def atualizar_interface():
    """Atualiza toda a interface com dados atualizados"""
    # Limpar paradas ativas
    for widget in frame_paradas_ativas.winfo_children():
        widget.destroy()
    
    # Limpar histórico
    for widget in frame_historico.winfo_children():
        widget.destroy()
    
    # Limpar postos
    for widget in frame_postos.winfo_children():
        widget.destroy()

    # ===== ATUALIZAR PARADAS ATIVAS =====
    if paradas_ativas:
        for idx, parada in enumerate(paradas_ativas):
            tempo_decorrido = (datetime.now() - parada['inicio']).total_seconds()
            minutos = int(tempo_decorrido // 60)
            segundos = int(tempo_decorrido % 60)
            
            frame_parada = tk.Frame(frame_paradas_ativas, bg='#fecaca', relief='flat', bd=0)
            frame_parada.pack(fill='x', padx=5, pady=4)
            
            info_text = f"🔴 {parada['posto']} | {parada['motivo']} | {minutos:02d}:{segundos:02d}"
            lbl = tk.Label(frame_parada, text=info_text, font=('Arial', 10, 'bold'), bg='#fecaca', fg='#7f1d1d', justify='left')
            lbl.pack(side='left', fill='x', expand=True, padx=12, pady=8)
            
            btn = ttk.Button(frame_parada, text='✓ Finalizar', bootstyle='danger', command=lambda i=idx: finalizar_parada(i))
            btn.pack(side='right', padx=10, pady=5)
    else:
        lbl_vazio = tk.Label(frame_paradas_ativas, text='✓ Nenhuma parada ativa', font=('Arial', 10, 'italic'), bg='#f8fafc', fg='#94a3b8')
        lbl_vazio.pack(pady=15)

    # ===== ATUALIZAR INDICADORES =====
    total_paradas = len(historico_paradas)
    tempo_total = sum(p['duracao'] for p in historico_paradas)
    minutos_total = tempo_total // 60
    
    lbl_total_paradas.config(text=f"Total de Paradas\n{total_paradas}")
    lbl_tempo_total.config(text=f"Tempo Total\n{tempo_total}s ({minutos_total}m)")
    atualizar_posto_mais_afetado()

    # ===== ATUALIZAR POSTOS =====
    for posto in postos_motivos.keys():
        cor_borda = cores_borda_posto.get(posto, '#999')
        
        # Frame para o cartão do posto
        frame_parada_posto = tk.Frame(frame_postos, bg='white', relief='flat', bd=1, highlightthickness=1, highlightbackground='#e2e8f0')
        frame_parada_posto.pack(side='left', padx=8, pady=10, ipadx=15, ipady=12)
        
        paradas_posto = [p for p in historico_paradas if p['posto'] == posto]
        tempo_posto = sum(p['duracao'] for p in paradas_posto)
        status = '✓ Operacional'
        cor_status = '#10b981'
        bg_status = '#dcfce7'

        if paradas_posto:
            status = '⚠ Com Paradas'
            cor_status = '#f59e0b'
            bg_status = '#fef3c7'

        for ativa in paradas_ativas:
            if ativa['posto'] == posto:
                status = '🔴 Parada Ativa!'
                cor_status = '#ef4444'
                bg_status = '#fee2e2'
                break

        # Titulo do posto
        lbl_posto = tk.Label(frame_parada_posto, text=posto, font=('Arial', 11, 'bold'), bg='white', fg=cor_borda)
        lbl_posto.pack(pady=4)
        
        # Separador
        ttk.Separator(frame_parada_posto, orient='horizontal').pack(fill='x', pady=6)
        
        # Informações
        lbl_paradas = tk.Label(frame_parada_posto, text=f"Paradas: {len(paradas_posto)}", font=('Arial', 8), bg='white', fg='#64748b')
        lbl_paradas.pack(pady=1)
        
        lbl_tempo = tk.Label(frame_parada_posto, text=f"Tempo: {tempo_posto}s", font=('Arial', 8), bg='white', fg='#64748b')
        lbl_tempo.pack(pady=1)
        
        # Frame para status colorido
        frame_status = tk.Frame(frame_parada_posto, bg=bg_status)
        frame_status.pack(fill='x', pady=6)
        lbl_status = tk.Label(frame_status, text=status, font=('Arial', 8, 'bold'), bg=bg_status, fg=cor_status)
        lbl_status.pack(pady=3, padx=5)

    # ===== ATUALIZAR HISTÓRICO =====
    filtro_selecionado = combo_filtro.get() if 'combo_filtro' in globals() else 'Todos'
    
    if filtro_selecionado == 'Todos':
        dados_filtrados = historico_paradas
    else:
        dados_filtrados = [p for p in historico_paradas if p['posto'] == filtro_selecionado]

    cols = ('Posto', 'Motivo', 'Início', 'Fim', 'Duração (s)')
    tree = ttk.Treeview(frame_historico, columns=cols, show='headings', height=12)
    
    # Configurar colunas
    for col in cols:
        tree.heading(col, text=col, anchor='center')
        tree.column(col, anchor='w', width=120)
        if col == 'Duração (s)':
            tree.column(col, anchor='center', width=100)

    # Inserir dados
    for p in dados_filtrados:
        tree.insert('', 'end', values=(p['posto'], p['motivo'], p['inicio'], p['fim'], p['duracao']))
    
    # Scrollbar para o treeview
    scrollbar_tree = ttk.Scrollbar(frame_historico, orient='vertical', command=tree.yview)
    tree.configure(yscroll=scrollbar_tree.set)
    
    tree.pack(side='left', fill='both', expand=True)
    scrollbar_tree.pack(side='right', fill='y')

app = tk.Tk()
app.title('🏭 Controle de Paradas - Pintura Metal')
app.geometry('1600x950')
app.resizable(True, True)

# Definir cor de fundo global
app.configure(bg='#f8fafc')

style = Style('flatly')

# Configurar estilos globais
style.configure('TFrame', background='#f8fafc')
style.configure('TLabel', background='#f8fafc')
style.configure('TLabelframe', background='#f8fafc')
style.configure('TLabelframe.Label', background='#f8fafc', foreground='#1f2937', font=('Arial', 11, 'bold'))
style.configure('TNotebook', background='#f8fafc')
style.configure('TNotebook.Tab', padding=[20, 10])

# Estilos customizados
style.configure("Title.TLabel", font=('Arial', 20, 'bold'), foreground='#0f172a', background='#f8fafc')
style.configure("Subtitle.TLabel", font=('Arial', 12), foreground='#64748b', background='#f8fafc')
style.configure("Info.TLabel", font=('Arial', 10), foreground='#475569', background='#f8fafc')

# Criar o notebook
notebook = ttk.Notebook(app)
notebook.pack(fill='both', expand=True, padx=0, pady=0)

# Frames do notebook
frame_dashboard = ttk.Frame(notebook)
frame_graficos = ttk.Frame(notebook)
notebook.add(frame_dashboard, text='📊 Dashboard')
notebook.add(frame_graficos, text='📈 Gráficos & Análise')

# Configurar o redimensionamento do dashboard
frame_dashboard.columnconfigure(0, weight=1)
frame_dashboard.rowconfigure(0, weight=0)  # Topo
frame_dashboard.rowconfigure(1, weight=0)  # Controles
frame_dashboard.rowconfigure(2, weight=0)  # Paradas Ativas
frame_dashboard.rowconfigure(3, weight=0)  # Indicadores
frame_dashboard.rowconfigure(4, weight=0)  # Postos
frame_dashboard.rowconfigure(5, weight=1)  # Histórico
frame_dashboard.rowconfigure(6, weight=0)  # Botões

# ===== TOPO: CABEÇALHO =====
frame_header = ttk.Frame(frame_dashboard, padding=(15, 12, 15, 8))
frame_header.grid(row=0, column=0, sticky='ew', padx=0, pady=0)
frame_header.columnconfigure(0, weight=1)

lbl_titulo = ttk.Label(frame_header, text='🏭 Controle de Paradas de Processo', style='Title.TLabel')
lbl_titulo.pack(anchor='w', pady=(5, 2))

lbl_subtitulo = ttk.Label(frame_header, text='Seção de Pintura Metal', style='Subtitle.TLabel')
lbl_subtitulo.pack(anchor='w', pady=(0, 5))

# Separador visual
separator = ttk.Separator(frame_dashboard, orient='horizontal')
separator.grid(row=0, column=0, sticky='ew', padx=0, pady=(0, 0))

# ===== CONTROLES DE ENTRADA =====
frame_controles = ttk.LabelFrame(frame_dashboard, text='➕ Registrar Nova Parada', padding=12)
frame_controles.grid(row=1, column=0, sticky='ew', padx=12, pady=10)
frame_controles.columnconfigure(5, weight=1)

# Labels e campos
ttk.Label(frame_controles, text='Posto:', style='Info.TLabel').grid(row=0, column=0, sticky='w', padx=5, pady=5)
combo_posto = ttk.Combobox(frame_controles, values=list(postos_motivos.keys()), state='readonly', width=18)
combo_posto.grid(row=0, column=1, sticky='ew', padx=5, pady=5, ipady=4)
combo_posto.bind('<<ComboboxSelected>>', atualizar_motivos)

ttk.Label(frame_controles, text='Motivo:', style='Info.TLabel').grid(row=0, column=2, sticky='w', padx=5, pady=5)
combo_motivo = ttk.Combobox(frame_controles, values=[], state='readonly', width=20)
combo_motivo.grid(row=0, column=3, sticky='ew', padx=5, pady=5, ipady=4)

ttk.Label(frame_controles, text='Especificar (Outros):', style='Info.TLabel').grid(row=0, column=4, sticky='w', padx=5, pady=5)
entry_outro_motivo = ttk.Entry(frame_controles, width=20)
entry_outro_motivo.grid(row=0, column=5, sticky='ew', padx=5, pady=5, ipady=4)
entry_outro_motivo.config(state='disabled')

btn_iniciar = ttk.Button(frame_controles, text='▶ Iniciar Parada', bootstyle='success', command=iniciar_parada)
btn_iniciar.grid(row=0, column=6, sticky='ew', padx=10, pady=5, ipadx=15, ipady=4)

# Configurar expand para responsividade
frame_controles.columnconfigure(1, weight=0)
frame_controles.columnconfigure(3, weight=0)
frame_controles.columnconfigure(5, weight=1)

# Função para bindings de motivo
def on_motivo_select(event_motivo):
    if combo_motivo.get() == 'Outros':
        entry_outro_motivo.config(state='normal')
        entry_outro_motivo.focus()
    else:
        entry_outro_motivo.config(state='disabled')
        entry_outro_motivo.delete(0, tk.END)

def on_posto_select(event):
    atualizar_motivos()
    combo_motivo.bind('<<ComboboxSelected>>', on_motivo_select)

combo_posto.bind('<<ComboboxSelected>>', on_posto_select)

# ===== PARADAS ATIVAS =====
frame_paradas_ativas_container = ttk.LabelFrame(frame_dashboard, text='🔴 Paradas Ativas', padding=10)
frame_paradas_ativas_container.grid(row=2, column=0, sticky='ew', padx=12, pady=(5, 10))

canvas_paradas = tk.Canvas(frame_paradas_ativas_container, bg='#f8fafc', highlightthickness=0, height=80)
scrollbar_paradas = ttk.Scrollbar(frame_paradas_ativas_container, orient='vertical', command=canvas_paradas.yview)
frame_paradas_ativas = ttk.Frame(canvas_paradas)
frame_paradas_ativas.configure(style='TFrame')

frame_paradas_ativas.bind("<Configure>", lambda e: canvas_paradas.configure(scrollregion=canvas_paradas.bbox("all")))
canvas_paradas.create_window((0, 0), window=frame_paradas_ativas, anchor="nw")
canvas_paradas.configure(yscrollcommand=scrollbar_paradas.set)

canvas_paradas.pack(side='left', fill='both', expand=True)
scrollbar_paradas.pack(side='right', fill='y')

# ===== INDICADORES (KPIs) =====
frame_indicadores = ttk.Frame(frame_dashboard, padding=10)
frame_indicadores.grid(row=3, column=0, sticky='ew', padx=12, pady=10)
frame_indicadores.columnconfigure(0, weight=1)
frame_indicadores.columnconfigure(1, weight=1)
frame_indicadores.columnconfigure(2, weight=1)

# Card 1: Total de Paradas
frame_card1 = tk.Frame(frame_indicadores, bg='#0066cc', relief='flat')
frame_card1.grid(row=0, column=0, sticky='nsew', padx=5, ipadx=0, ipady=0)
lbl_total_paradas = tk.Label(frame_card1, text='Total de Paradas\n0', font=('Arial', 13, 'bold'), bg='#0066cc', fg='white', padx=20, pady=16)
lbl_total_paradas.pack(fill='both', expand=True)

# Card 2: Tempo Total
frame_card2 = tk.Frame(frame_indicadores, bg='#ff9900', relief='flat')
frame_card2.grid(row=0, column=1, sticky='nsew', padx=5, ipadx=0, ipady=0)
lbl_tempo_total = tk.Label(frame_card2, text='Tempo Total\n0s', font=('Arial', 13, 'bold'), bg='#ff9900', fg='white', padx=20, pady=16)
lbl_tempo_total.pack(fill='both', expand=True)

# Card 3: Posto Mais Afetado
frame_card3 = tk.Frame(frame_indicadores, bg='#10b981', relief='flat')
frame_card3.grid(row=0, column=2, sticky='nsew', padx=5, ipadx=0, ipady=0)
lbl_posto_afetado = tk.Label(frame_card3, text='Posto Mais Afetado\n-', font=('Arial', 13, 'bold'), bg='#10b981', fg='white', padx=20, pady=16)
lbl_posto_afetado.pack(fill='both', expand=True)

# ===== CARDS DOS POSTOS =====
frame_postos_container = ttk.LabelFrame(frame_dashboard, text='📍 Status dos Postos', padding=10)
frame_postos_container.grid(row=4, column=0, sticky='ew', padx=12, pady=10)

canvas_postos = tk.Canvas(frame_postos_container, bg='#f8fafc', highlightthickness=0, height=150)
scrollbar_postos = ttk.Scrollbar(frame_postos_container, orient='horizontal', command=canvas_postos.xview)
frame_postos = ttk.Frame(canvas_postos)
frame_postos.configure(style='TFrame')

frame_postos.bind("<Configure>", lambda e: canvas_postos.configure(scrollregion=canvas_postos.bbox("all")))
canvas_postos.create_window((0, 0), window=frame_postos, anchor="nw")
canvas_postos.configure(xscrollcommand=scrollbar_postos.set)

canvas_postos.pack(side='top', fill='both', expand=True)
scrollbar_postos.pack(side='bottom', fill='x')

# ===== HISTÓRICO =====
frame_historico_container = ttk.LabelFrame(frame_dashboard, text='📋 Histórico de Paradas', padding=10)
frame_historico_container.grid(row=5, column=0, sticky='nsew', padx=12, pady=10)
frame_dashboard.rowconfigure(5, weight=1)

# Frame para controles de filtro
frame_filtro = ttk.Frame(frame_historico_container)
frame_filtro.pack(fill='x', padx=5, pady=(0, 10))

ttk.Label(frame_filtro, text='🔍 Filtrar por Posto:', style='Info.TLabel').pack(side='left', padx=5)
combo_filtro = ttk.Combobox(frame_filtro, values=['Todos'] + list(postos_motivos.keys()), state='readonly', width=15)
combo_filtro.set('Todos')
combo_filtro.pack(side='left', padx=5)

frame_historico = ttk.Frame(frame_historico_container)
frame_historico.pack(fill='both', expand=True)

# ===== BOTÕES =====
frame_botoes = ttk.Frame(frame_dashboard, padding=10)
frame_botoes.grid(row=6, column=0, sticky='ew', padx=12, pady=10)
frame_botoes.columnconfigure(0, weight=1)

ttk.Label(frame_botoes, text='', style='Info.TLabel').pack(side='left')  # Espaçador

btn_exportar = ttk.Button(frame_botoes, text='📊 Exportar Excel', bootstyle='success', command=exportar_excel)
btn_exportar.pack(side='right', padx=5, ipadx=10, ipady=4)

btn_limpar = ttk.Button(frame_botoes, text='🗑️ Limpar Histórico', bootstyle='warning', command=limpar_historico)
btn_limpar.pack(side='right', padx=5, ipadx=10, ipady=4)

btn_sair = ttk.Button(frame_botoes, text='❌ Sair', bootstyle='danger', command=sair_sistema)
btn_sair.pack(side='right', padx=5, ipadx=10, ipady=4)



# ===== ABA DE GRÁFICOS =====
frame_graficos.columnconfigure(0, weight=1)
frame_graficos.rowconfigure(1, weight=1)

# Botões de controle
frame_botoes_graficos = ttk.Frame(frame_graficos, padding=12)
frame_botoes_graficos.grid(row=0, column=0, sticky='ew', padx=0, pady=0)
frame_botoes_graficos.columnconfigure(0, weight=1)

lbl_graf_titulo = ttk.Label(frame_botoes_graficos, text='🔄 Atualizar Gráficos:', style='Subtitle.TLabel')
lbl_graf_titulo.pack(side='left', padx=5)

btn_atualizar_freq = ttk.Button(frame_botoes_graficos, text='Frequência', bootstyle='info', command=lambda: gerar_grafico_frequencia_motivos_integrado())
btn_atualizar_freq.pack(side='left', padx=3, ipadx=8, ipady=4)

btn_atualizar_tempo = ttk.Button(frame_botoes_graficos, text='Tempo por Posto', bootstyle='info', command=lambda: gerar_grafico_tempo_postos_integrado())
btn_atualizar_tempo.pack(side='left', padx=3, ipadx=8, ipady=4)

btn_atualizar_perc = ttk.Button(frame_botoes_graficos, text='Percentual', bootstyle='info', command=lambda: gerar_grafico_percentual_motivos_integrado())
btn_atualizar_perc.pack(side='left', padx=3, ipadx=8, ipady=4)

# Container para os gráficos
frame_graficos_info = ttk.Frame(frame_graficos)
frame_graficos_info.grid(row=1, column=0, sticky='nsew', padx=10, pady=10)
frame_graficos_info.columnconfigure(0, weight=1)
frame_graficos_info.columnconfigure(1, weight=1)
frame_graficos_info.rowconfigure(0, weight=1)
frame_graficos_info.rowconfigure(1, weight=1)

# Frames para os gráficos
frame_graf1 = ttk.LabelFrame(frame_graficos_info, text='📊 Frequência por Motivo', padding=5)
frame_graf1.grid(row=0, column=0, sticky='nsew', padx=5, pady=5)
frame_graficos_info.rowconfigure(0, weight=1)

frame_graf2 = ttk.LabelFrame(frame_graficos_info, text='⏱️ Tempo Total por Posto', padding=5)
frame_graf2.grid(row=0, column=1, sticky='nsew', padx=5, pady=5)

frame_graf3 = ttk.LabelFrame(frame_graficos_info, text='📈 Distribuição de Tempo (%)', padding=5)
frame_graf3.grid(row=1, column=0, columnspan=2, sticky='nsew', padx=5, pady=5)
frame_graficos_info.rowconfigure(1, weight=1)

def exibir_grafico_integrado(fig, frame):
    """Exibe gráfico dentro de um frame ao invés de em janela separada"""
    for widget in frame.winfo_children():
        widget.destroy()
    
    canvas = FigureCanvasTkAgg(fig, master=frame)
    canvas.draw()
    canvas.get_tk_widget().pack(fill='both', expand=True)
    plt.close(fig)

def gerar_grafico_frequencia_motivos_integrado():
    if not historico_paradas:
        messagebox.showinfo('Info', 'Nenhuma parada para gerar gráfico!')
        return

    motivos = [p['motivo'] for p in historico_paradas]
    contagem = {}
    for motivo in motivos:
        contagem[motivo] = contagem.get(motivo, 0) + 1

    fig, ax = plt.subplots(figsize=(6, 4), dpi=90)
    colors = ['#0066cc', '#ff9900', '#9900cc', '#00aa00', '#ef4444']
    ax.bar(range(len(contagem)), list(contagem.values()), color=colors[:len(contagem)])
    ax.set_xticks(range(len(contagem)))
    ax.set_xticklabels(list(contagem.keys()), rotation=45, ha='right', fontsize=9)
    ax.set_title('Frequência de Paradas por Motivo', fontsize=12, fontweight='bold', pad=10)
    ax.set_ylabel('Número de Ocorrências', fontsize=10)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    fig.tight_layout()
    exibir_grafico_integrado(fig, frame_graf1)

def gerar_grafico_tempo_postos_integrado():
    if not historico_paradas:
        messagebox.showinfo('Info', 'Nenhuma parada para gerar gráfico!')
        return

    tempo_postos = {}
    for parada in historico_paradas:
        tempo_postos[parada['posto']] = tempo_postos.get(parada['posto'], 0) + parada['duracao']

    fig, ax = plt.subplots(figsize=(6, 4), dpi=90)
    postos_list = list(tempo_postos.keys())
    cores = [cores_borda_posto.get(p, '#999') for p in postos_list]
    ax.bar(range(len(tempo_postos)), list(tempo_postos.values()), color=cores)
    ax.set_xticks(range(len(tempo_postos)))
    ax.set_xticklabels(postos_list, rotation=45, ha='right', fontsize=9)
    ax.set_title('Tempo Total de Paradas por Posto', fontsize=12, fontweight='bold', pad=10)
    ax.set_ylabel('Tempo Total (segundos)', fontsize=10)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    fig.tight_layout()
    exibir_grafico_integrado(fig, frame_graf2)

def gerar_grafico_percentual_motivos_integrado():
    if not historico_paradas:
        messagebox.showinfo('Info', 'Nenhuma parada para gerar gráfico!')
        return

    tempo_motivos = {}
    total_tempo = sum(p['duracao'] for p in historico_paradas)

    for parada in historico_paradas:
        tempo_motivos[parada['motivo']] = tempo_motivos.get(parada['motivo'], 0) + parada['duracao']

    motivos = list(tempo_motivos.keys())
    percentuais = [(v / total_tempo) * 100 for v in tempo_motivos.values()]

    fig, ax = plt.subplots(figsize=(12, 4), dpi=90)
    colors = ['#0066cc', '#ff9900', '#9900cc', '#00aa00', '#ef4444', '#10b981']
    ax.bar(range(len(motivos)), percentuais, color=colors[:len(motivos)])
    ax.set_xticks(range(len(motivos)))
    ax.set_xticklabels(motivos, rotation=45, ha='right', fontsize=9)
    ax.set_title('Distribuição de Tempo (%) por Motivo', fontsize=12, fontweight='bold', pad=10)
    ax.set_ylabel('Percentual (%)', fontsize=10)
    ax.grid(axis='y', alpha=0.3, linestyle='--')
    fig.tight_layout()
    exibir_grafico_integrado(fig, frame_graf3)

# Atualizar toda a interface
carregar_dados()
atualizar_interface()

# Configurar callback para filtro
def on_filtro_select(event=None):
    atualizar_interface()

combo_filtro.bind('<<ComboboxSelected>>', on_filtro_select)

# Função para atualizar interface a cada segundo (para cronômetro de paradas ativas)
def atualizar_cronometro():
    try:
        # Verifica se a janela ainda existe
        if not app.winfo_exists():
            return
        
        if paradas_ativas:
            # Reconstrói apenas a seção de paradas ativas
            for widget in frame_paradas_ativas.winfo_children():
                widget.destroy()
            
            for idx, parada in enumerate(paradas_ativas):
                tempo_decorrido = (datetime.now() - parada['inicio']).total_seconds()
                minutos = int(tempo_decorrido // 60)
                segundos = int(tempo_decorrido % 60)
                
                frame_parada = tk.Frame(frame_paradas_ativas, bg='#fecaca', relief='flat', bd=0)
                frame_parada.pack(fill='x', padx=5, pady=4)
                
                info_text = f"🔴 {parada['posto']} | {parada['motivo']} | {minutos:02d}:{segundos:02d}"
                lbl = tk.Label(frame_parada, text=info_text, font=('Arial', 10, 'bold'), bg='#fecaca', fg='#7f1d1d')
                lbl.pack(side='left', fill='x', expand=True, padx=12, pady=8)
                
                btn = ttk.Button(frame_parada, text='✓ Finalizar', bootstyle='danger', command=lambda i=idx: finalizar_parada(i))
                btn.pack(side='right', padx=10, pady=5)
        
        app.after(1000, atualizar_cronometro)
    except:
        pass

app.after(1000, atualizar_cronometro)

app.mainloop()