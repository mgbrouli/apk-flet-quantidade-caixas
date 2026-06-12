import sqlite3
import unicodedata
import os
import flet as ft


#Banco de dados configuração inicial

def normalizar_texto(texto):
    if not texto: return ""
    return ''.join(
        c for c in unicodedata.normalize('NFD', texto)
        if unicodedata.category(c) != 'Mn'
    ).lower().strip()
    

def iniciar_banco():
    db_path = os.path.join(os.getcwd(), "estoque.db")
    conn = sqlite3.connect(db_path, check_same_thread=False)
    
    conn.create_function("NORMALIZAR", 1, normalizar_texto)
    
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT UNIQUE,
            quantidade TEXT
        )
    
    """
    )
    
    conn.commit()
    return conn

conn = iniciar_banco()
cursor = conn.cursor()


#Cores do tema

ROXO_PRINCIPAL = ft.Colors.DEEP_PURPLE_500
ROXO_LEVE = ft.Colors.DEEP_PURPLE_50
LARANJA_PRINCIPAL = ft.Colors.ORANGE_700
LARANJA_LEVE = ft.Colors.ORANGE_50
TEXTO_ESCURO = ft.Colors.DEEP_PURPLE_900

#interface do aplicativo (Fet)

def main(page: ft.Page):
    page.title = "Consulta de caixas"
    page.theme_mode = ft.ThemeMode.LIGHT
    
    page.bgcolor = ft.Colors.WHITE
    page.scroll = ft.ScrollMode.AUTO
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.START
    
    page.window.width = 400
    page.window.height = 700
    #Função de logicas
    
    def buscar_produto(e):
        termo = txt_pesquisa.value.strip().lower()
        if not termo:
            lista_resultados.controls.clear()
            lista_resultados.controls.append(ft.Text("Digite algo para pesquisar",color=ft.Colors.RED ))
            page.update()
            return
        
        txt_pesquisa.value = ""
        termo_tratado = normalizar_texto(termo)
        
        cursor.execute(
            "SELECT nome, quantidade FROM produtos WHERE NORMALIZAR(nome) LIKE ?", 
            (f"{termo_tratado}%",)
        )
        resultados = cursor.fetchall()
        lista_resultados.controls.clear()
        
        if resultados:
            for item in resultados:
                lista_resultados.controls.append(
                    ft.Container(
                        content=ft.Text(
                            f"{item[0]} : {item[1]}",
                            size=16,
                            weight=ft.FontWeight.W_500
                        ),
                        padding=10,
                        border=ft.Border.only(bottom=ft.border.BorderSide(1, ft.Colors.BLUE_GREY_100))
                    )
                )
        else:
            lista_resultados.controls.append(
                ft.Text(f"Nenhum item encontrado '{termo}'.", color=ft.Colors.RED_600)
            )
        page.update()
        
    def salvar_novo_produto(e):
        nome = txt_novo_nome.value.strip()
        qtd = txt_nova_qtd.value.strip()
        
        if nome and qtd:
            try:
                cursor.execute("INSERT INTO produtos (nome, quantidade) VALUES (?, ?)", (nome, qtd))
                conn.commit()
                lista_resultados.controls.append(ft.Text(f"'{nome}' cadastrado com sucesso!"))

                txt_novo_nome.value = ""
                txt_nova_qtd.value = ""
            except sqlite3.IntegrityError:
                lista_resultados.controls.append(ft.Text(f"O item '{nome}' já existe no banco de dados"))
        else:
            lista_resultados.controls.append(ft.Text(f"Preencha Nome e Quantidade para cadastrar!"))
            
            
        page.update()
        
    def excluir_produto(e):
        termo = txt_pesquisa.value.strip()
        if not termo:
            lista_resultados.controls.append(ft.Text("Digite o nome exato para excluir.", color=ft.Colors.RED))
            page.update()
            return

        cursor.execute("SELECT id FROM produtos WHERE LOWER(nome) = ?", (termo.lower(),))
        if cursor.fetchone():
            cursor.execute("DELETE FROM produtos WHERE LOWER(nome) = ?", (termo.lower(),))
            conn.commit()
            lista_resultados.controls.append(ft.Text(f"'{termo}' foi excluído.", color=ft.Colors.BLUE_GREY_700))
            txt_pesquisa.value = ""
        else:
            lista_resultados.controls.append(ft.Text(f"'{termo}' não encontrado para excluir.", color=ft.Colors.RED))
            
        page.update()
        
    
    #Componentes visuais
    
    lista_resultados = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True, spacing=8)
    
        
    visor_container = ft.Container(
        content=lista_resultados,
        padding=15,
        bgcolor=ROXO_LEVE,
        border_radius=16,
        border=ft.Border.all(1.5, ft.Colors.DEEP_PURPLE_100),
        
        width=360,
        height=280,
        expand=False,
        
    )

    #Seção de pesquisa    
    txt_pesquisa = ft.TextField(
        label="Nome do Produto",
        hint_text="Ex: Abacaxi", 
        text_align=ft.TextAlign.CENTER,
        width=360,
        border_color=ROXO_PRINCIPAL,
        focused_border_color=LARANJA_PRINCIPAL,
        label_style=ft.TextStyle(color=TEXTO_ESCURO)
        )
    btn_pesquisar = ft.FilledButton(
        content=ft.Text("Pesquisar", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD),
        icon=ft.Icons.SEARCH, 
        on_click=buscar_produto, 
        style=ft.ButtonStyle(bgcolor=ROXO_PRINCIPAL),
        expand=True
    )
    btn_excluir = ft.IconButton(
        icon=ft.Icons.DELETE_OUTLINED,
        icon_color=LARANJA_PRINCIPAL, 
        on_click=excluir_produto ,
        tooltip="Excluir produto digitado"
        )
    
    #Seção de cadastro
    txt_novo_nome = ft.TextField(label="Novo Produto", border_color=ROXO_PRINCIPAL, dense=True)
    txt_nova_qtd = ft.TextField(label="Qtd/Caixa",border_color=ROXO_PRINCIPAL ,dense=True)
    btn_cadastrar = ft.FilledButton(
        content=ft.Text("Cadastrar no banco", color=ft.Colors.WHITE),
        icon=ft.Icons.ADD,
        on_click=salvar_novo_produto,
        style=ft.ButtonStyle(bgcolor=LARANJA_PRINCIPAL),
    )
    
    aba_cadastro = ft.ExpansionTile(
        title=ft.Text("Adicionar novo Item ao Banco", size=14, weight=ft.FontWeight.W_500),
        collapsed_icon_color=ROXO_PRINCIPAL,
        icon_color=LARANJA_PRINCIPAL,
        bgcolor=LARANJA_LEVE,
        controls=[
            ft.Container(
                content=ft.Column([
                    txt_novo_nome,
                    txt_nova_qtd,
                    ft.Row([btn_cadastrar], alignment=ft.MainAxisAlignment.CENTER)
                ], spacing=10),
                padding=10
            )
        ],
        width=360
    )
    
    #Montagem da tela
    page.add(
        ft.Text("Sistema de cunsuta de Embalagem", size=18, weight=ft.FontWeight.BOLD, color=ft.Colors.BLUE_900),
        
                
        #Area do visor
        visor_container,
        ft.Container(height=5),
        
        #Linha de pesquisa e exclusao
        txt_pesquisa,
        ft.Container(
            content=ft.Row([btn_pesquisar, btn_excluir], alignment=ft.MainAxisAlignment.CENTER),
            width=360,
        ),
        ft.Divider(height=15),
        
        #Area de cadastro
        aba_cadastro
    )
    
#Executa o App

ft.app(main)