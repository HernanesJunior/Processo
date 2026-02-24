# 🏭 Controle de Paradas - Pintura Metal

Sistema completo para monitorar e registrar paradas de processo na seção de pintura metálica, com análises em tempo real e geração de relatórios.

## 📋 Sumário

- [Características](#características)
- [Requisitos](#requisitos)
- [Instalação](#instalação)
- [Como Usar](#como-usar)
- [Estrutura de Postos](#estrutura-de-postos)
- [Interface](#interface)
- [Recursos Principais](#recursos-principais)
- [Arquivos Gerados](#arquivos-gerados)

## ✨ Características

✅ **Interface Moderna e Responsiva** - Layout adaptável que se ajusta a diferentes resoluções  
✅ **Registro em Tempo Real** - Cronômetro automático de paradas ativas  
✅ **Dashboard Completo** - Visualização de KPIs e status dos postos  
✅ **Análise com Gráficos** - 3 tipos de gráficos para análise de dados  
✅ **Filtros Inteligentes** - Visualizar dados por posto específico  
✅ **Persistência de Dados** - Salva automaticamente em JSON  
✅ **Exportação Excel** - Gera relatórios profissionais  
✅ **Multifuncional** - Suporta 4 postos com múltiplos motivos  

## 🔧 Requisitos

- Python 3.7+
- Windows 10/11

### Dependências Python

```
tkinter (já incluso no Python)
ttkbootstrap>=1.6.0
pandas>=1.3.0
matplotlib>=3.4.0
openpyxl>=3.0.0
```

## 📦 Instalação

### 1. Clone ou baixe o repositório

```bash
cd "c:\Users\JUNIOR\OneDrive\Desktop\projetos Junior\PROJETO_HCNC"
```

### 2. Instale as dependências

```bash
pip install ttkbootstrap pandas matplotlib openpyxl
```

### 3. Execute o programa

```bash
python sistema_PARADAS.py
```

## 🎮 Como Usar

### Registrar uma Parada

1. **Selecione o Posto** - Escolha entre: Raku-Raku, Carregamento, Inspeção, Descarregamento
2. **Escolha o Motivo** - Selecione o motivo da parada da lista
3. **Especifique (Optional)** - Se selecionou "Outros", descreva o motivo
4. **Clique em "▶ Iniciar Parada"** - O cronômetro começará

### Finalizar uma Parada

- Clique em **"✓ Finalizar"** no card de parada ativa
- A parada será registrada no histórico automaticamente

### Visualizar Dados

2. **Dashboard** - Visão geral com indicadores e status dos postos
2. **Gráficos** - Análises detalhadas com 3 tipos de visualizações

### Filtrar Histórico

- Use o seletor "🔍 Filtrar por Posto" para visualizar apenas um posto
- Selecione "Todos" para ver todo o histórico

### Exportar Dados

- Clique em **"📊 Exportar Excel"** para gerar um arquivo com o histórico
- O arquivo será salvo como `historico_paradas.xlsx`

## 🏢 Estrutura de Postos

### 1. **Raku-Raku** 🔵
- Falta de bandeja
- Ligar Cabine
- Acumulo de bandeja
- Sincronismos
- Alimentação
- Engate
- Falta de Dispositivos
- Troca de Cor
- Falha de Pistola Automática
- Atraso Aspiração
- Ar-condicionado Cabine
- Troca de Pintor
- Falha de Pistola Manual
- Outros

### 2. **Carregamento** 🟠
- Tempo de Pausa intervalos
- Falta de peça
- Temperatura Estufa
- Mal Funcionamento Ebara
- Falta de Espaço
- Outros

### 3. **Inspeção** 🟣
- Falta de tinta
- Lixo na Peça
- Falta de Colaborador
- Fosfato na peça
- Falha no Equipamento
- Outros

### 4. **Descarregamento** 🟢
- HG/ELO Empenado para Robô
- Queda de HG na Célula do Robô
- Sensor Robô Motoman
- Sensor Robô Fanuc
- Trans. Fora de Tempo para Robô
- Power Free Parou
- Falta de Sincronismo
- Falha no Pega do Robô
- Falha no Pega Robô Motoman
- Acumulo de Bandeja no Robô
- Trans. LSA Parou
- Falha de Pistão/LS Power Free
- Chassi Descendo Moldado
- Falta de Espaço
- Outros

## 🎨 Interface

### Dashboard

```
┌─────────────────────────────────────────────────────┐
│   🏭 Controle de Paradas de Processo              │
│   Seção de Pintura Metal                           │
├─────────────────────────────────────────────────────┤
│ ➕ Registrar Nova Parada                           │
│ [Posto] [Motivo] [Especifique] [▶ Iniciar Parada] │
├─────────────────────────────────────────────────────┤
│ 🔴 Paradas Ativas                                  │
│ [Paradas em tempo real com cronômetro]            │
├─────────────────────────────────────────────────────┤
│ [Total Paradas] [Tempo Total] [Posto Afetado]     │
├─────────────────────────────────────────────────────┤
│ 📍 Status dos Postos                               │
│ [Raku-Raku] [Carregamento] [Inspeção] [Descar...] │
├─────────────────────────────────────────────────────┤
│ 📋 Histórico de Paradas                            │
│ [Tabela com todos os registros]                    │
├─────────────────────────────────────────────────────┤
│ [📊 Exportar]  [🗑️ Limpar]  [❌ Sair]            │
└─────────────────────────────────────────────────────┘
```

### Guia de Cores

- 🔵 **Azul (#0066cc)** - Raku-Raku
- 🟠 **Laranja (#ff9900)** - Carregamento
- 🟣 **Roxo (#9900cc)** - Inspeção
- 🟢 **Verde (#00aa00)** - Descarregamento

### Status Visual

| Status | Cor | Significado |
|--------|-----|-------------|
| ✓ Operacional | Verde | Sem paradas |
| ⚠ Com Paradas | Amarelo | Teve paradas (resolvidas) |
| 🔴 Parada Ativa! | Vermelho | Parada em andamento |

## 🎯 Recursos Principais

### Dashboard
- **Paradas Ativas** - Cronômetro em tempo real
- **KPIs** - Total de paradas, tempo total, posto mais afetado
- **Status de Postos** - Cards com informações do cada estação
- **Histórico Completo** - Tabela com todos os registros
- **Filtro** - Visualize dados de um posto específico

### Gráficos

1. **Frequência por Motivo** - Quantas vezes cada motivo ocorreu
2. **Tempo por Posto** - Tempo total de parada por estação
3. **Distribuição de Tempo (%)** - Percentual de tempo gasto em cada motivo

## 📁 Arquivos Gerados

```
dados_paradas/
├── dados.json              ← Histórico de paradas (persistência)

historico_paradas.xlsx      ← Relatório Excel (gerado ao exportar)
```

### Estrutura de dados.json

```json
{
  "historico_paradas": [
    {
      "posto": "Raku-Raku",
      "motivo": "Falta de bandeja",
      "inicio": "24/02/2026, 14:30:45",
      "fim": "24/02/2026, 14:35:20",
      "duracao": 275
    }
  ]
}
```

## 🚀 Dicas de Uso

- **Sincronização**: Os dados são salvos automaticamente após cada parada
- **Backup**: Faça backup do arquivo `dados.json` regularmente
- **Gráficos**: Atualize os gráficos clicando nos botões antes de analisar
- **Filtro**: Use o filtro para análises específicas por posto
- **Excel**: Abra os relatórios no Excel para análises adicionais

## 🛠️ Troubleshooting

### Erro ao iniciar
```
pip install --upgrade ttkbootstrap pandas matplotlib openpyxl
```

### Dados não aparecem
- Verifique se o arquivo `dados_paradas/dados.json` existe
- Procure por backups da pasta `dados_paradas`

### Erro ao exportar Excel
- Verifique se tem permissão de escrita na pasta
- A pasta `dados_paradas` será criada automaticamente

## 📖 Exemplos de Uso

### Registrar parada normal
1. Selecione: **Raku-Raku**
2. Motivo: **Falta de bandeja**
3. Clique: **▶ Iniciar Parada**
4. Quando resolver: **✓ Finalizar**

### Registrar motivo personalizado
1. Selecione: **Descarregamento**
2. Motivo: **Outros**
3. Descreva: _"Problema com sensor X123"_
4. Clique: **▶ Iniciar Parada**

## 📧 Suporte

Para dúvidas ou sugestões sobre o sistema, entre em contato com a equipe de desenvolvimento.

---

**Versão:** 2.0  
**Última Atualização:** 24 de Fevereiro de 2026  
**Desenvolvido para:** Seção de Pintura Metal