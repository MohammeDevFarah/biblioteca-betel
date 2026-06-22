"""
Tema visual da Biblioteca Betel.
Paleta extraída da identidade visual da Igreja Batista Betel de Mesquita.
"""

# ── Cores principais ──────────────────────────────────────────────────────────
GOLD_PRIMARY   = "#C8942A"   # dourado da cruz / logo
GOLD_HOVER     = "#E0A830"   # dourado claro (hover)
GOLD_DARK      = "#A07820"   # dourado escuro (pressed)
GOLD_SUBTLE    = "#3A2E10"   # dourado muito escuro (fundo de destaque)

BG_DARK        = "#1E1E1E"   # fundo principal da janela
BG_MEDIUM      = "#2B2B2B"   # painéis / cards
BG_LIGHT       = "#3C3C3C"   # elementos sobre painéis
BG_SIDEBAR     = "#252525"   # barra lateral

TEXT_PRIMARY   = "#F0F0F0"   # texto principal
TEXT_SECONDARY = "#AAAAAA"   # texto secundário / labels
TEXT_DISABLED  = "#666666"   # texto desabilitado
TEXT_ON_GOLD   = "#1E1E1E"   # texto sobre fundos dourados

BORDER_COLOR   = "#404040"   # bordas sutis
SEPARATOR      = "#3A3A3A"   # linhas separadoras

SUCCESS        = "#4CAF50"   # verde sucesso
SUCCESS_BG     = "#1B3A1C"
ERROR          = "#E53935"   # vermelho erro
ERROR_BG       = "#3A1B1B"
WARNING        = "#FF8F00"   # laranja alerta
WARNING_BG     = "#3A2A10"
INFO           = "#2196F3"   # azul info
INFO_BG        = "#102040"

# Status dos livros
STATUS_COLORS = {
    "Disponível":  "#4CAF50",
    "Emprestado":  "#FF8F00",
    "Baixado":     "#9E9E9E",
    "Danificado":  "#E53935",
    "Perdido":     "#B71C1C",
}

# ── Fontes ─────────────────────────────────────────────────────────────────────
FONT_FAMILY    = "Segoe UI"

FONT_TITLE     = (FONT_FAMILY, 22, "bold")
FONT_SUBTITLE  = (FONT_FAMILY, 16, "bold")
FONT_HEADING   = (FONT_FAMILY, 14, "bold")
FONT_BODY      = (FONT_FAMILY, 12)
FONT_BODY_BOLD = (FONT_FAMILY, 12, "bold")
FONT_SMALL     = (FONT_FAMILY, 10)
FONT_LABEL     = (FONT_FAMILY, 11)
FONT_MONO      = ("Consolas", 11)

# ── Dimensões ──────────────────────────────────────────────────────────────────
SIDEBAR_WIDTH  = 220
HEADER_HEIGHT  = 60
CORNER_RADIUS  = 8
PADDING_SM     = 8
PADDING_MD     = 16
PADDING_LG     = 24

# ── Configuração CustomTkinter ─────────────────────────────────────────────────
CTK_THEME = {
    "CTk": {
        "fg_color": [BG_DARK, BG_DARK]
    },
    "CTkFrame": {
        "corner_radius": CORNER_RADIUS,
        "border_width": 1,
        "fg_color": [BG_MEDIUM, BG_MEDIUM],
        "top_fg_color": [BG_MEDIUM, BG_MEDIUM],
        "border_color": [BORDER_COLOR, BORDER_COLOR]
    },
    "CTkButton": {
        "corner_radius": CORNER_RADIUS,
        "border_width": 0,
        "fg_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "hover_color": [GOLD_HOVER, GOLD_HOVER],
        "border_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "text_color": [TEXT_ON_GOLD, TEXT_ON_GOLD],
        "text_color_disabled": [TEXT_DISABLED, TEXT_DISABLED]
    },
    "CTkLabel": {
        "corner_radius": 0,
        "fg_color": "transparent",
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY]
    },
    "CTkEntry": {
        "corner_radius": CORNER_RADIUS,
        "border_width": 1,
        "fg_color": [BG_LIGHT, BG_LIGHT],
        "border_color": [BORDER_COLOR, BORDER_COLOR],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "placeholder_text_color": [TEXT_DISABLED, TEXT_DISABLED]
    },
    "CTkOptionMenu": {
        "corner_radius": CORNER_RADIUS,
        "fg_color": [BG_LIGHT, BG_LIGHT],
        "button_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "button_hover_color": [GOLD_HOVER, GOLD_HOVER],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "dropdown_fg_color": [BG_MEDIUM, BG_MEDIUM],
        "dropdown_hover_color": [BG_LIGHT, BG_LIGHT],
        "dropdown_text_color": [TEXT_PRIMARY, TEXT_PRIMARY]
    },
    "CTkTextbox": {
        "corner_radius": CORNER_RADIUS,
        "border_width": 1,
        "fg_color": [BG_LIGHT, BG_LIGHT],
        "border_color": [BORDER_COLOR, BORDER_COLOR],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "scrollbar_button_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "scrollbar_button_hover_color": [GOLD_HOVER, GOLD_HOVER]
    },
    "CTkScrollbar": {
        "corner_radius": CORNER_RADIUS,
        "border_spacing": 4,
        "fg_color": "transparent",
        "button_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "button_hover_color": [GOLD_HOVER, GOLD_HOVER]
    },
    "CTkScrollableFrame": {
        "label_fg_color": [BG_MEDIUM, BG_MEDIUM]
    },
    "CTkSegmentedButton": {
        "corner_radius": CORNER_RADIUS,
        "border_width": 2,
        "fg_color": [BG_LIGHT, BG_LIGHT],
        "selected_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "selected_hover_color": [GOLD_HOVER, GOLD_HOVER],
        "unselected_color": [BG_LIGHT, BG_LIGHT],
        "unselected_hover_color": [BG_MEDIUM, BG_MEDIUM],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "text_color_disabled": [TEXT_DISABLED, TEXT_DISABLED]
    },
    "CTkComboBox": {
        "corner_radius": CORNER_RADIUS,
        "border_width": 1,
        "fg_color": [BG_LIGHT, BG_LIGHT],
        "border_color": [BORDER_COLOR, BORDER_COLOR],
        "button_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "button_hover_color": [GOLD_HOVER, GOLD_HOVER],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "dropdown_fg_color": [BG_MEDIUM, BG_MEDIUM],
        "dropdown_hover_color": [BG_LIGHT, BG_LIGHT],
        "dropdown_text_color": [TEXT_PRIMARY, TEXT_PRIMARY]
    },
    "CTkCheckBox": {
        "corner_radius": 4,
        "border_width": 2,
        "fg_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "border_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "hover_color": [GOLD_HOVER, GOLD_HOVER],
        "checkmark_color": [TEXT_ON_GOLD, TEXT_ON_GOLD],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "text_color_disabled": [TEXT_DISABLED, TEXT_DISABLED]
    },
    "CTkSwitch": {
        "corner_radius": 1000,
        "border_width": 3,
        "button_length": 0,
        "fg_color": [BG_LIGHT, BG_LIGHT],
        "progress_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "button_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "button_hover_color": [TEXT_SECONDARY, TEXT_SECONDARY],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "text_color_disabled": [TEXT_DISABLED, TEXT_DISABLED]
    },
    "CTkProgressBar": {
        "corner_radius": 1000,
        "border_width": 0,
        "fg_color": [BG_LIGHT, BG_LIGHT],
        "progress_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "border_color": [BORDER_COLOR, BORDER_COLOR]
    },
    "CTkSlider": {
        "corner_radius": 1000,
        "button_corner_radius": 1000,
        "border_width": 6,
        "button_length": 0,
        "fg_color": [BG_LIGHT, BG_LIGHT],
        "progress_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "button_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "button_hover_color": [GOLD_HOVER, GOLD_HOVER]
    },
    "CTkInputDialog": {
        "fg_color": [BG_MEDIUM, BG_MEDIUM]
    },
    "DropdownMenu": {
        "fg_color": [BG_MEDIUM, BG_MEDIUM],
        "hover_color": [BG_LIGHT, BG_LIGHT],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY]
    },
    "CTkFont": {
        "family": FONT_FAMILY,
        "size": 12,
        "weight": "normal"
    },
    "CTkTabview": {
        "corner_radius": CORNER_RADIUS,
        "border_width": 0,
        "fg_color": [BG_MEDIUM, BG_MEDIUM],
        "segmented_button_fg_color": [BG_LIGHT, BG_LIGHT],
        "segmented_button_selected_color": [GOLD_PRIMARY, GOLD_PRIMARY],
        "segmented_button_selected_hover_color": [GOLD_HOVER, GOLD_HOVER],
        "segmented_button_unselected_color": [BG_LIGHT, BG_LIGHT],
        "segmented_button_unselected_hover_color": [BG_MEDIUM, BG_MEDIUM],
        "text_color": [TEXT_PRIMARY, TEXT_PRIMARY],
        "text_color_disabled": [TEXT_DISABLED, TEXT_DISABLED]
    },
    "CTkToplevel": {
        "fg_color": [BG_MEDIUM, BG_MEDIUM]
    }
}
