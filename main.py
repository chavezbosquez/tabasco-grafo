"""
Tutorial interactivo sobre teoría de grafos y el algoritmo de Dijkstra,
desarrollado con Flet. Visualiza la red de carreteras de las 17 ciudades
principales de Tabasco, México.
Los datos del grafo se cargan desde 'tabasco.json'. Edita ese archivo para
agregar o quitar ciudades y carreteras sin modificar el código.
"""

import heapq
import json
import pathlib
import flet as ft
import flet.canvas as cv

ANCHO_PANEL = 350  # Ancho del panel lateral
RADIO_NODO  = 11   # Tamaño de los nodos
ARCHIVO_JSON = pathlib.Path(__file__).parent / "tabasco.json"


def cargar_grafo(ruta: pathlib.Path):
    """
    Lee el archivo tabasco.json y retorna:
        - Lista de nombres de ciudades
        - Lista de tuplas (ciudad_a, ciudad_b, km)
        - Diccionario {ciudad: (longitud, latitud)}
    """
    with open(ruta, encoding="utf-8") as f:
        datos = json.load(f)
    # Posiciones geográficas normalizadas (lon, lat)
    ciudades   = [n["id"] for n in datos["nodos"]]
    carreteras = [(e["from"], e["to"], e["km"]) for e in datos["carreteras"]]
    posiciones = {n["id"]: (n["lon"], n["lat"]) for n in datos["nodos"]}
    return ciudades, carreteras, posiciones


def normalizar(datos: dict, w: float, h: float, pad: float = 70.0) -> dict:
    """Convierte pares (longitud, latitud) a posiciones en píxeles del canvas."""
    lons = [v[0] for v in datos.values()]
    lats = [v[1] for v in datos.values()]
    lo_min, lo_max = min(lons), max(lons)
    la_min, la_max = min(lats), max(lats)
    resultado = {}
    for ciudad, (lo, la) in datos.items():
        x = pad + (lo - lo_min) / (lo_max - lo_min) * (w - 2 * pad)
        y = pad + (la_max - la) / (la_max - la_min) * (h - 2 * pad)
        resultado[ciudad] = (x, y)
    return resultado


# Algoritmo de Dijkstra
def build_adj(ciudades, carreteras):
    adj = {c: [] for c in ciudades}
    for a, b, w in carreteras:
        adj[a].append((b, w))
        adj[b].append((a, w))
    return adj

def dijkstra(adj, ciudades, origen: str, destino: str):
    """Retorna la distancia en km, la ruta, y los pasos realizados)."""
    dist = {n: float("inf") for n in ciudades}
    prev = {n: None for n in ciudades}
    dist[origen] = 0
    pq = [(0, origen)]
    pasos = [
        "INICIALIZACIÓN",
        "  dist[todas las ciudades] = ∞",
        f"  dist[{origen}] = 0",
        "  insertar (0, origen) → cola de prioridad",
        "",
        "RELAJACIÓN",
    ]
    visitados = set()

    while pq:
        d_u, u = heapq.heappop(pq)
        if u in visitados:
            continue
        visitados.add(u)
        if u == destino:
            break
        for v, w in adj[u]:
            alt = dist[u] + w
            if alt < dist[v]:
                dist[v] = alt
                prev[v] = u
                heapq.heappush(pq, (alt, v))
                pasos.append(f"  relajar {u} → {v}")
                pasos.append(f"          {dist[u]} + {w} = {alt} km  ✓")

    # Reconstruir ruta
    path, node = [], destino
    while node:
        path.append(node)
        node = prev[node]
    path.reverse()

    if not path or path[0] != origen:
        return float("inf"), [], pasos

    pasos += [
        "",
        "RESULTADO",
        f"  Distancia total : {dist[destino]} km",
        f"  Saltos          : {len(path) - 1}",
        "",
        "RUTA",
    ] + [f"  {'●' if i == 0 else '→'} {c}" for i, c in enumerate(path)]
    return dist[destino], path, pasos


# Flet app
def main(page: ft.Page):
    page.title    = "Red carretera empírica de Tabasco"
    page.padding  = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    ciudades_ordenadas = sorted(CIUDADES)

    # Tamaño dinámico del canvas. Ocupa el espacio a la derecha de la barra lateral.
    # Obtiene las dimensiones de la página y se recalcula en cada redimensionado.
    def tamanho_canvas():
        """Retorna (ancho, alto) del canvas según el tamaño actual de la página."""
        pw = page.width  or 1200
        ph = page.height or 750
        cw = max(400, pw - ANCHO_PANEL)
        ch = max(300, ph)
        return cw, ch

    def paint(color, estilo, ancho=1.0):
        p = ft.Paint()
        p.color = color
        p.style = estilo
        p.stroke_width = ancho
        return p

    # Nodos del grafo
    def crear_grafo(cw: float, ch: float, ruta=None):
        posiciones = normalizar(DATOS, cw, ch)

        set_ruta   = set()
        set_nodos  = set()
        if ruta and len(ruta) > 1:
            set_nodos = set(ruta)
            for i in range(len(ruta) - 1):
                set_ruta.add((ruta[i],     ruta[i + 1]))
                set_ruta.add((ruta[i + 1], ruta[i]))

        origen = ruta[0]  if ruta else None
        destino = ruta[-1] if ruta else None
        lista_graph = []

        # aristas
        for a, b, w in CARRETERAS:
            x1, y1 = posiciones[a]
            x2, y2 = posiciones[b]
            en_ruta = (a, b) in set_ruta
            lista_graph.append(cv.Line(
                x1, y1, x2, y2,
                paint=paint(ft.Colors.RED_800 if en_ruta else ft.Colors.BLUE_GREY_300,
                               ft.PaintingStyle.STROKE,
                               3.5     if en_ruta else 1.4)
            ))
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2
            lista_graph.append(cv.Text(
                x=mx, y=my-9,
                spans=[ft.TextSpan(  # Etiquetas de distancia
                    str(w),
                    style=ft.TextStyle(
                        size=12,
                        color=ft.Colors.RED_800 if en_ruta else ft.Colors.BLUE_GREY_600,
                        weight=ft.FontWeight.BOLD if en_ruta else ft.FontWeight.W_500,
                    )
                )],
                alignment=ft.Alignment(0, 0),
            ))

        # Nodos
        for ciudad in CIUDADES:
            x, y = posiciones[ciudad]
            if ciudad in (origen, destino):
                fill_c, ring_c = ft.Colors.AMBER_800, ft.Colors.AMBER_800
            elif ciudad in set_nodos:
                fill_c, ring_c = ft.Colors.RED_800, ft.Colors.RED_800
            else:
                fill_c, ring_c = ft.Colors.GREEN_700, ft.Colors.GREEN_900

            lista_graph.append(cv.Circle(x, y, RADIO_NODO, paint=paint(fill_c, ft.PaintingStyle.FILL)))
            lista_graph.append(cv.Circle(x, y, RADIO_NODO, paint=paint(ft.Colors.WHITE, ft.PaintingStyle.STROKE, 2)))
            lista_graph.append(cv.Circle(x, y, RADIO_NODO + 2, paint=paint(ring_c,   ft.PaintingStyle.STROKE, 1.5)))
            lista_graph.append(cv.Text(
                x=x, y=y - RADIO_NODO - 5,
                spans=[ft.TextSpan(  # Etiqueta de cada nodo
                    ciudad,
                    style=ft.TextStyle(size=14, color=ft.Colors.INDIGO_900, weight=ft.FontWeight.W_500)
                )],
                alignment=ft.Alignment(0, 1),
            ))

        return lista_graph
    
    def circulo(color):
        return ft.Container(width=13, height=13, bgcolor=color, border_radius=7)
    
    def on_resize(e):
        ancho, alto = tamanho_canvas()
        canvas.width  = ancho
        canvas.height = alto
        canvas.shapes = crear_grafo(ancho, alto, _state["path"] or None)
        page.update()

    def abrir_dialogo(dlg):
        if dlg not in page.overlay:
            page.overlay.append(dlg)
        dlg.open = True
        page.update()

    def cerrar_dialogo(dlg):
        dlg.open = False
        page.update()

    def _cargar_md(archivo: str) -> str:
        path = pathlib.Path(__file__).parent / archivo
        return path.read_text(encoding="utf-8") if path.exists() else f"(Archivo {archivo} no encontrado)"

    def _crear_dialogo(titulo: str, archivo_md: str) -> ft.AlertDialog:
        d = ft.AlertDialog(
            modal=False,
            content=ft.Container(
                width=820,
                height=580,
                content=ft.Column(
                    [ft.Markdown(
                        _cargar_md(archivo_md),
                        extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                        code_theme="atom-one-light",
                        selectable=True,
                        expand=True,
                    )],
                    scroll=ft.ScrollMode.AUTO,
                    expand=True,
                ),
            ),
            bgcolor=ft.Colors.WHITE,
            actions_alignment=ft.MainAxisAlignment.END,
        )
        d.actions = [
            ft.TextButton(
                "Cerrar",
                on_click=lambda e: cerrar_dialogo(d),
                style=ft.ButtonStyle(color=ft.Colors.BLUE_800),
            )
        ]
        return d

    def run_dijkstra(e):
        origen    = drp_origen.value
        destino   = drp_destino.value
        if not origen or not destino:
            return
        if origen == destino:
            txt_resultado.value = "⚠️  Elige dos ciudades diferentes."
            txt_pasos.value = "Selecciona las ciudades y presiona  ▶  Ruta"
            page.update()
            return

        distance, path, pasos = dijkstra(adj, CIUDADES, origen, destino)
        _state["path"] = path

        cw, ch = tamanho_canvas()
        canvas.shapes = crear_grafo(cw, ch, path)

        if not path:
            txt_resultado.value = "🚫 No se encontró una ruta."
            txt_pasos.value = "Selecciona las ciudades y presiona  ▶  Ruta"
        else:
            txt_resultado.value = (
                f"{origen}  →  {destino}\n"
                f"    Distancia : {distance} km\n"
                f"    Ciudades : {len(path)}"
            )
        txt_pasos.value = "\n".join(pasos)
        page.update()

    def do_reset(e):
        _state["path"] = []
        cw, ch = tamanho_canvas()
        canvas.shapes = crear_grafo(cw, ch)
        txt_resultado.value = ""
        txt_pasos.value = "Selecciona las ciudades y presiona  ▶  Ruta"
        page.update()
    
    # UI Flet
    # Canvas inicial
    cw0, ch0 = tamanho_canvas()
    canvas = cv.Canvas(
        shapes=crear_grafo(cw0, ch0),
        width=cw0,
        height=ch0,
        expand=False,
    )
    pnl_canvas = ft.Container(
        content=canvas,
        # Mapa de fondo (no queda muy bien que digamos)
        #image=ft.DecorationImage(
        #    src="tabasco.jpg",
        #    fit=ft.BoxFit.CONTAIN,
        #    opacity=0.50,
        #),
        expand=True
    )
    txt_resultado = ft.Text(
        "",
        color=ft.Colors.INDIGO,
        weight=ft.FontWeight.BOLD,
        size=14,
        font_family="Consolas",
        selectable=True
    )
    pnl_resultado = ft.Container(
        content=txt_resultado,
        bgcolor=ft.Colors.BLUE_100,
        border_radius=10,
        border=ft.Border.all(1, ft.Colors.GREY),
        padding=ft.Padding.symmetric(horizontal=16, vertical=12),
        width=ANCHO_PANEL
    )
    txt_pasos = ft.Text(
        "Selecciona las ciudades y presiona  ▶  Ruta",
        color=ft.Colors.BLACK,
        size=13,
        font_family="Consolas",
        selectable=True
    )
    pnl_pasos = ft.Container(
        content=ft.Column([txt_pasos], scroll=ft.ScrollMode.AUTO),
        bgcolor=ft.Colors.GREY_300,
        border=ft.Border.all(1, ft.Colors.GREY),
        border_radius=10,
        padding=14,
        width=ANCHO_PANEL,
        expand=True
    )
    drp_origen = ft.Dropdown(
        label="Ciudad de origen",
        value="Villahermosa",
        options=[ft.DropdownOption(c) for c in ciudades_ordenadas],
        width=ANCHO_PANEL
    )
    drp_destino = ft.Dropdown(
        label="Ciudad de destino",
        value="Tenosique",
        options=[ft.DropdownOption(c) for c in ciudades_ordenadas],
        width=ANCHO_PANEL
    )
    # Diálogo Acerca de
    dlg_acercade = ft.AlertDialog(
        modal=False,
        title=ft.Text("Red carretera empírica de Tabasco", size=16, weight=ft.FontWeight.BOLD, selectable=True),
        content=ft.Column([
            ft.Text(
                "Explorador de ruta la más corta usando el Algoritmo de Dijkstra.\n"
                "Tutorial interactivo sobre teoría de grafos para estudiantes de\n"
                "la asignatura Estructura de Datos y afines.\n\n" +
                f"El grafo consta de {len(CIUDADES)} ciudades y {len(CARRETERAS)} carreteras tomando como\n" +
                "ejemplo el mapa carretero de Tabasco:",
                size=15, color=ft.Colors.BLUE_GREY_900, selectable=True),
            ft.TextButton(
                "https://vialidades.com.mx/red-carretera-del-estado-de-tabasco/",
                url="https://vialidades.com.mx/red-carretera-del-estado-de-tabasco/",
                style=ft.ButtonStyle(color="blue")
            ),
            ft.Divider(),
            ft.Text("Desarrollado con ❤️ por Oscar Chávez-Bosquez", size=13, color=ft.Colors.BLUE_GREY_700, selectable=True)
        ], tight=True, spacing=6),
        actions=[
            ft.TextButton(
                "Cerrar",
                on_click=lambda e: cerrar_dialogo(dlg_acercade),
                style=ft.ButtonStyle(color=ft.Colors.BLUE_800)
            )
        ],
        bgcolor=ft.Colors.WHITE,
        actions_alignment=ft.MainAxisAlignment.END
    )
    estilo_btn = ft.ButtonStyle(
        text_style=ft.TextStyle(weight=ft.FontWeight.BOLD, size=16),
        shape=ft.RoundedRectangleBorder(radius=8),
        padding=ft.Padding.symmetric(horizontal=18, vertical=20),
    )
    btn_ruta = ft.Button(
        "▶  Ruta",
        on_click=run_dijkstra,
        bgcolor=ft.Colors.INDIGO,
        color=ft.Colors.WHITE,
        expand=True,
        style=estilo_btn
    )
    btn_reset = ft.Button(
        "↺  Reiniciar",
        on_click=do_reset,
        bgcolor=ft.Colors.INDIGO,
        color=ft.Colors.WHITE,
        expand=True,
        style=estilo_btn
    )
    # Simbología
    row_leyenda = ft.Row(
        [
            ft.Text("\t"), circulo(ft.Colors.GREEN_700), ft.Text("Ciudad", size=14, color=ft.Colors.BLUE_GREY_600, selectable=True),
            ft.Container(width=10),
            circulo(ft.Colors.AMBER_800),    ft.Text("Origen / Destino", size=14, color=ft.Colors.BLUE_GREY_600, selectable=True),
            ft.Container(width=10),
            circulo(ft.Colors.RED_800),    ft.Text("Ruta más corta", size=14, color=ft.Colors.BLUE_GREY_600, selectable=True),
        ],
        spacing=5
    )
    # Barra lateral
    pnl_menu = ft.Container(
        width=ANCHO_PANEL,
        bgcolor=ft.Colors.INDIGO_50,
        padding=ft.Padding.symmetric(horizontal=22, vertical=20),
        shadow=ft.BoxShadow(blur_radius=12, color=ft.Colors.with_opacity(0.13, ft.Colors.BLACK),
                            offset=ft.Offset(2, 0)),
        content=ft.Column([
            ft.Text("Teoría de Grafos", size=28, weight=ft.FontWeight.BOLD, selectable=True),
            ft.Text("Algoritmo de Dijkstra", size=20, selectable=True),
            ft.Text("17 municipios de Tabasco, México", size=15, color=ft.Colors.BLUE_GREY_600, selectable=True),
            ft.Divider(color=ft.Colors.BLUE_GREY_200, height=22),
            drp_origen,
            ft.Container(height=10),
            drp_destino,
            ft.Container(height=18),
            ft.Row([btn_ruta, btn_reset], spacing=10),
            ft.Divider(color=ft.Colors.BLUE_GREY_200, height=20),
            pnl_resultado,
            ft.Container(height=4),
            ft.Text("Pasos del algoritmo", size=13, color=ft.Colors.BLUE_GREY_600,
                    weight=ft.FontWeight.BOLD, selectable=True),
            ft.Container(height=6),
            pnl_pasos,
            ft.Container(height=10),
            ft.Divider(color=ft.Colors.BLUE_GREY_200, height=10),
            ft.Row([
                ft.Button(
                    "Teoría de Grafos",
                    icon=ft.Icons.ACCOUNT_TREE_OUTLINED,
                    expand=True,
                    on_click=lambda e: abrir_dialogo(dlg_teoria_grafos),
                    style=ft.ButtonStyle(
                        text_style=ft.TextStyle(size=13, weight=ft.FontWeight.BOLD),
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=10)
                    )
                ),
                ft.Button(
                    "Algoritmo de Dijkstra",
                    icon=ft.Icons.ROUTE_OUTLINED,
                    expand=True,
                    on_click=lambda e: abrir_dialogo(dlg_dijkstra),
                    style=ft.ButtonStyle(
                        text_style=ft.TextStyle(size=13, weight=ft.FontWeight.BOLD),
                        shape=ft.RoundedRectangleBorder(radius=8),
                        padding=ft.Padding.symmetric(horizontal=8, vertical=10)
                    )
                ),
            ], spacing=5),
            ft.Divider(color=ft.Colors.BLUE_GREY_200, height=10),
            ft.TextButton(
                "ℹ  Acerca de",
                on_click=lambda e: abrir_dialogo(dlg_acercade),
                style=ft.ButtonStyle(color=ft.Colors.BLUE_GREY_600),
                width=ANCHO_PANEL
            ),
        ], spacing=0, expand=True)
    )
    # Panel del grafo
    pnl_grafo = ft.Container(
        bgcolor=ft.Colors.WHITE,
        expand=True,
        padding=ft.Padding(bottom=20),
        content=ft.Column([
            pnl_canvas,
            row_leyenda,
        ], expand=True)
    ) 
    # Lista de adyacencia (se reconstruye si se recarga el JSON)
    adj = build_adj(CIUDADES, CARRETERAS)
    # Ruta resaltada actual (vacía = sin ruta)
    _state = {"path": []}
    # Crear los 
    dlg_teoria_grafos = _crear_dialogo("Teoría de Grafos", "teoria_de_grafos.md")
    dlg_dijkstra      = _crear_dialogo("Algoritmo de Dijkstra", "algoritmo_dijkstra.md")
    page.on_resize = on_resize
    page.add(ft.Row([pnl_menu, pnl_grafo], expand=True, spacing=0))


CIUDADES, CARRETERAS, DATOS = cargar_grafo(ARCHIVO_JSON)
if __name__ == "__main__":
    ft.run(main)
else:
    ft.run(main, export_asgi_app=True)
