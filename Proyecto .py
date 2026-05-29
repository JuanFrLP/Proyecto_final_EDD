import os
import re
from PIL import Image, ImageDraw


class NodoMatriz:
    def __init__(self, fila, columna, color):
        self.fila = fila
        self.columna = columna
        self.color = color
        self.arriba = self.abajo = self.izquierda = self.derecha = None

class NodoCabecera:
    def __init__(self, id_cabecera):
        self.id = id_cabecera
        self.siguiente = self.anterior = None
        self.acceso_nodo = None 

class ListaCabeceras:
    def __init__(self):
        self.primero = None

    def insertar(self, nuevo_nodo):
        if self.primero is None:
            self.primero = nuevo_nodo
        elif nuevo_nodo.id < self.primero.id:
            nuevo_nodo.siguiente = self.primero
            self.primero.anterior = nuevo_nodo
            self.primero = nuevo_nodo
        else:
            actual = self.primero
            while actual.siguiente is not None and actual.siguiente.id < nuevo_nodo.id:
                actual = actual.siguiente
            nuevo_nodo.siguiente = actual.siguiente
            if actual.siguiente is not None:
                actual.siguiente.anterior = nuevo_nodo
            nuevo_nodo.anterior = actual
            actual.siguiente = nuevo_nodo

    def buscar(self, id_cabecera):
        actual = self.primero
        while actual is not None:
            if actual.id == id_cabecera: return actual
            actual = actual.siguiente
        return None

class MatrizDispersa:
    def __init__(self, id_capa):
        self.id_capa = id_capa
        self.filas = ListaCabeceras()
        self.columnas = ListaCabeceras()

    def insertar_pixel(self, fila, columna, color):
        nuevo_nodo = NodoMatriz(fila, columna, color)
        
        nodo_fila = self.filas.buscar(fila)
        if nodo_fila is None:
            nodo_fila = NodoCabecera(fila)
            self.filas.insertar(nodo_fila)
            
        nodo_columna = self.columnas.buscar(columna)
        if nodo_columna is None:
            nodo_columna = NodoCabecera(columna)
            self.columnas.insertar(nodo_columna)
            
        if nodo_fila.acceso_nodo is None:
            nodo_fila.acceso_nodo = nuevo_nodo
        elif nuevo_nodo.columna < nodo_fila.acceso_nodo.columna:
            nuevo_nodo.derecha = nodo_fila.acceso_nodo
            nodo_fila.acceso_nodo.izquierda = nuevo_nodo
            nodo_fila.acceso_nodo = nuevo_nodo
        else:
            actual = nodo_fila.acceso_nodo
            while actual.derecha is not None and actual.derecha.columna < nuevo_nodo.columna:
                actual = actual.derecha
            nuevo_nodo.derecha = actual.derecha
            if actual.derecha is not None:
                actual.derecha.izquierda = nuevo_nodo
            nuevo_nodo.izquierda = actual
            actual.derecha = nuevo_nodo

        if nodo_columna.acceso_nodo is None:
            nodo_columna.acceso_nodo = nuevo_nodo
        elif nuevo_nodo.fila < nodo_columna.acceso_nodo.fila:
            nuevo_nodo.abajo = nodo_columna.acceso_nodo
            nodo_columna.acceso_nodo.arriba = nuevo_nodo
            nodo_columna.acceso_nodo = nuevo_nodo
        else:
            actual = nodo_columna.acceso_nodo
            while actual.abajo is not None and actual.abajo.fila < nuevo_nodo.fila:
                actual = actual.abajo
            nuevo_nodo.abajo = actual.abajo
            if actual.abajo is not None:
                actual.abajo.arriba = nuevo_nodo
            nuevo_nodo.arriba = actual
            actual.abajo = nuevo_nodo

class NodoCapaABB:
    def __init__(self, id_capa):
        self.id_capa = id_capa
        self.matriz = MatrizDispersa(id_capa)
        self.izq = self.der = None

class ABBCapas:
    def __init__(self):
        self.raiz = None

    def insertar(self, id_capa):
        self.raiz = self._insertar_recursivo(self.raiz, id_capa)

    def _insertar_recursivo(self, actual, id_capa):
        if actual is None:
            return NodoCapaABB(id_capa)
        if id_capa < actual.id_capa:
            actual.izq = self._insertar_recursivo(actual.izq, id_capa)
        elif id_capa > actual.id_capa:
            actual.der = self._insertar_recursivo(actual.der, id_capa)
        return actual

    def buscar(self, id_capa):
        return self._buscar_recursivo(self.raiz, id_capa)

    def _buscar_recursivo(self, actual, id_capa):
        if actual is None or actual.id_capa == id_capa: return actual
        if id_capa < actual.id_capa: return self._buscar_recursivo(actual.izq, id_capa)
        return self._buscar_recursivo(actual.der, id_capa)

    def obtener_preorden(self, actual, lista_capas):
        if actual is not None:
            lista_capas.append(actual)
            self.obtener_preorden(actual.izq, lista_capas)
            self.obtener_preorden(actual.der, lista_capas)

    def obtener_inorden(self, actual, lista_capas):
        if actual is not None:
            self.obtener_inorden(actual.izq, lista_capas)
            lista_capas.append(actual)
            self.obtener_inorden(actual.der, lista_capas)

    def obtener_postorden(self, actual, lista_capas):
        if actual is not None:
            self.obtener_postorden(actual.izq, lista_capas)
            self.obtener_postorden(actual.der, lista_capas)
            lista_capas.append(actual)

class NodoCapaReferencia:
    def __init__(self, capa_abb_ref):
        self.capa = capa_abb_ref 
        self.siguiente = None

class NodoImagen:
    def __init__(self, id_imagen):
        self.id_imagen = id_imagen
        self.primera_capa = None 
        self.siguiente = self.anterior = None

    def agregar_capa(self, capa_abb_ref):
        nuevo = NodoCapaReferencia(capa_abb_ref)
        if self.primera_capa is None:
            self.primera_capa = nuevo
        else:
            actual = self.primera_capa
            while actual.siguiente: actual = actual.siguiente
            actual.siguiente = nuevo

class ListaCircularImagenes:
    def __init__(self):
        self.primero = None

    def insertar(self, id_imagen):
        nuevo = NodoImagen(id_imagen)
        if self.primero is None:
            self.primero = nuevo
            self.primero.siguiente = self.primero
            self.primero.anterior = self.primero
        else:
            ultimo = self.primero.anterior
            nuevo.siguiente = self.primero
            nuevo.anterior = ultimo
            self.primero.anterior = nuevo
            ultimo.siguiente = nuevo
        return nuevo

    def buscar(self, id_imagen):
        if self.primero is None: return None
        actual = self.primero
        while True:
            if actual.id_imagen == id_imagen: return actual
            actual = actual.siguiente
            if actual == self.primero: break
        return None


class NodoUsuario:
    def __init__(self, username):
        self.username = username
        self.lista_imagenes = [] 
        self.izq = self.der = None

class ABBUsuarios:
    def __init__(self):
        self.raiz = None

    def insertar(self, username):
        self.raiz = self._insertar_recursivo(self.raiz, username)

    def _insertar_recursivo(self, actual, username):
        if actual is None: return NodoUsuario(username)
        if username < actual.username:
            actual.izq = self._insertar_recursivo(actual.izq, username)
        elif username > actual.username:
            actual.der = self._insertar_recursivo(actual.der, username)
        return actual

    def buscar(self, username):
        return self._buscar_recursivo(self.raiz, username)
        
    def _buscar_recursivo(self, actual, username):
        if actual is None or actual.username == username: return actual
        if username < actual.username: return self._buscar_recursivo(actual.izq, username)
        return self._buscar_recursivo(actual.der, username)

    def eliminar(self, username):
        self.raiz = self._eliminar_recursivo(self.raiz, username)

    def _eliminar_recursivo(self, actual, username):
        if actual is None: return actual
        if username < actual.username:
            actual.izq = self._eliminar_recursivo(actual.izq, username)
        elif username > actual.username:
            actual.der = self._eliminar_recursivo(actual.der, username)
        else:
            if actual.izq is None: return actual.der
            elif actual.der is None: return actual.izq
            temp = actual.der
            while temp.izq is not None: temp = temp.izq
            actual.username = temp.username
            actual.lista_imagenes = temp.lista_imagenes
            actual.der = self._eliminar_recursivo(actual.der, temp.username)
        return actual


class GeneradorImagenesApp:
    def __init__(self):
        self.arbol_capas = ABBCapas()
        self.lista_imagenes = ListaCircularImagenes()
        self.arbol_usuarios = ABBUsuarios()

    def procesar_archivo_capas(self, ruta_archivo):
        try:
            with open(ruta_archivo, 'r', encoding='utf-8', errors='ignore') as f: 
                contenido = f.read()
            bloques_capas = re.findall(r'(\d+)\s*\{([^}]*)\}', contenido)
            ids_cargados = []
            for id_str, datos_pixeles in bloques_capas:
                id_capa = int(id_str)
                self.arbol_capas.insertar(id_capa)
                ids_cargados.append(id_str)
                capa_actual = self.arbol_capas.buscar(id_capa)
                pixeles = re.findall(r'(\d+)\s*,\s*(\d+)\s*,\s*(#[a-fA-F0-9]+)\s*;', datos_pixeles)
                for f_str, c_str, color in pixeles:
                    capa_actual.matriz.insertar_pixel(int(f_str), int(c_str), color)
            if ids_cargados:
                print(f"Capas cargadas en memoria: {', '.join(ids_cargados)}")
            else:
                print(" No se encontró ninguna capa válida en el archivo")
        except Exception as e: print(f"Error al leer capas: {e}")

    def procesar_archivo_imagenes(self, ruta_archivo):
        try:
            with open(ruta_archivo, 'r', encoding='utf-8', errors='ignore') as f: 
                contenido = f.read()
            bloques_imagenes = re.findall(r'(\d+)\s*\{([^}]*)\}', contenido)
            ids_cargados = []
            for id_str, capas_str in bloques_imagenes:
                id_img = int(id_str)
                nodo_img = self.lista_imagenes.insertar(id_img)
                ids_cargados.append(id_str)
                if capas_str.strip():
                    for id_capa_str in capas_str.split(','):
                        capa_ref = self.arbol_capas.buscar(int(id_capa_str.strip()))
                        if capa_ref: nodo_img.agregar_capa(capa_ref)
            if ids_cargados:
                print(f"Imágenes cargadas en memoria: {', '.join(ids_cargados)}")
            else:
                print("No se encontró ninguna imagen válida")
        except Exception as e: print(f"Error al leer imágenes: {e}")

    def procesar_archivo_usuarios(self, ruta_archivo):
        try:
            with open(ruta_archivo, 'r', encoding='utf-8', errors='ignore') as f: 
                contenido = f.read()
            
            bloques_usr = re.findall(r'([a-zA-Z0-9_]+)\s*:\s*([^;]*);', contenido)
            usuarios_cargados = []
            
            for username, imgs_str in bloques_usr:
                self.arbol_usuarios.insertar(username)
                usuarios_cargados.append(username)
                nodo_usr = self.arbol_usuarios.buscar(username)
                
                if imgs_str.strip():
                    lista_imgs = [int(x.strip()) for x in imgs_str.split(',') if x.strip().isdigit()]
                    nodo_usr.lista_imagenes.extend(lista_imgs)
                    
            if usuarios_cargados:
                print(f"Usuarios cargados: {', '.join(usuarios_cargados)}")
            else:
                print("No se encontró ningún usuario válido")
        except Exception as e: 
            print(f"Error al leer el archivo de usuarios: {e}")

    def generar_imagen_png(self, id_imagen, escala=15, nombre_salida=None):
        nodo_img = self.lista_imagenes.buscar(id_imagen)
        if nodo_img is None:
            print("magen no encontrada.")
            return

        if nombre_salida is None: nombre_salida = f"imagen_{id_imagen}.png"
        max_fila = max_columna = 0
        capa_actual_ref = nodo_img.primera_capa
        
        while capa_actual_ref:
            matriz = capa_actual_ref.capa.matriz
            if matriz.filas.primero:
                u_f = matriz.filas.primero
                while u_f.siguiente: u_f = u_f.siguiente
                if u_f.id > max_fila: max_fila = u_f.id
            if matriz.columnas.primero:
                u_c = matriz.columnas.primero
                while u_c.siguiente: u_c = u_c.siguiente
                if u_c.id > max_columna: max_columna = u_c.id
            capa_actual_ref = capa_actual_ref.siguiente

        if max_fila == 0 or max_columna == 0: 
            print("La imagen está vacía.")
            return

        lienzo = Image.new("RGB", (max_columna * escala, max_fila * escala), "white")
        dibujo = ImageDraw.Draw(lienzo)

        capa_actual_ref = nodo_img.primera_capa
        while capa_actual_ref:
            matriz = capa_actual_ref.capa.matriz
            fila_actual = matriz.filas.primero
            while fila_actual:
                nodo_pixel = fila_actual.acceso_nodo
                while nodo_pixel:
                    x0, y0 = (nodo_pixel.columna - 1) * escala, (nodo_pixel.fila - 1) * escala
                    dibujo.rectangle([x0, y0, x0+escala, y0+escala], fill=nodo_pixel.color)
                    nodo_pixel = nodo_pixel.derecha
                fila_actual = fila_actual.siguiente
            capa_actual_ref = capa_actual_ref.siguiente

        lienzo.save(nombre_salida)
        print(f"Imagen generada: '{nombre_salida}'.")

    def generar_imagen_capa_unica(self, id_capa, escala=15):
        capa = self.arbol_capas.buscar(id_capa)
        if not capa:
            print(f"La capa {id_capa} no existe")
            return
            
        nombre_salida = f"capa_{id_capa}_unica.png"
        max_f = max_c = 0
        m = capa.matriz
        if m.filas.primero:
            u_f = m.filas.primero
            while u_f.siguiente: u_f = u_f.siguiente
            max_f = u_f.id
        if m.columnas.primero:
            u_c = m.columnas.primero
            while u_c.siguiente: u_c = u_c.siguiente
            max_c = u_c.id
            
        if max_f == 0 or max_c == 0:
            print("La capa está vacía.")
            return
            
        lienzo = Image.new("RGB", (max_c * escala, max_f * escala), "white")
        dibujo = ImageDraw.Draw(lienzo)
        
        f_actual = m.filas.primero
        while f_actual:
            px = f_actual.acceso_nodo
            while px:
                x0, y0 = (px.columna - 1) * escala, (px.fila - 1) * escala
                dibujo.rectangle([x0, y0, x0+escala, y0+escala], fill=px.color)
                px = px.derecha
            f_actual = f_actual.siguiente
            
        lienzo.save(nombre_salida)
        print(f"Imagen generada: '{nombre_salida}'")

    def generar_imagen_por_recorrido(self, tipo_recorrido, limite_capas, escala=15):
        if self.arbol_capas.raiz is None: return
        lista_completa = []
        tipo = tipo_recorrido.lower()
        if tipo == "preorden": self.arbol_capas.obtener_preorden(self.arbol_capas.raiz, lista_completa)
        elif tipo == "inorden": self.arbol_capas.obtener_inorden(self.arbol_capas.raiz, lista_completa)
        elif tipo == "postorden": self.arbol_capas.obtener_postorden(self.arbol_capas.raiz, lista_completa)
        else: return

        capas_a_utilizar = lista_completa[:limite_capas]
        nombre_salida = f"generada_{tipo}_{limite_capas}.png"
        
        max_f = max_c = 0
        for nodo_capa in capas_a_utilizar:
            m = nodo_capa.matriz
            if m.filas.primero:
                u_f = m.filas.primero
                while u_f.siguiente: u_f = u_f.siguiente
                if u_f.id > max_f: max_f = u_f.id
            if m.columnas.primero:
                u_c = m.columnas.primero
                while u_c.siguiente: u_c = u_c.siguiente
                if u_c.id > max_c: max_c = u_c.id

        if max_f == 0 or max_c == 0: return

        lienzo = Image.new("RGB", (max_c * escala, max_f * escala), "white")
        dibujo = ImageDraw.Draw(lienzo)
        for nodo_capa in capas_a_utilizar:
            f_actual = nodo_capa.matriz.filas.primero
            while f_actual:
                px = f_actual.acceso_nodo
                while px:
                    x0, y0 = (px.columna - 1) * escala, (px.fila - 1) * escala
                    dibujo.rectangle([x0, y0, x0+escala, y0+escala], fill=px.color)
                    px = px.derecha
                f_actual = f_actual.siguiente
        lienzo.save(nombre_salida)
        print(f"Imagen generada: '{nombre_salida}'")

    def graficar_matriz_graphviz(self, id_capa, nombre_salida="matriz.dot"):
        capa = self.arbol_capas.buscar(id_capa)
        if not capa: 
            print(f"La capa {id_capa} no existe en memoria")
            return

        dot_code = "digraph MatrizDispersa {\n"
        dot_code += '  node [shape=box, style=filled, fillcolor="white", fontcolor="black"];\n'
        dot_code += '  edge [dir=both];\n'
        dot_code += f'  Raiz [label="Capa {id_capa}", group=0];\n'
        
        matriz = capa.matriz
        
        actual_f = matriz.filas.primero
        while actual_f:
            dot_code += f'  F{actual_f.id} [label="{actual_f.id}", group=0];\n'
            nodo_actual = actual_f.acceso_nodo
            while nodo_actual:
                nodo_id = f'N_{nodo_actual.fila}_{nodo_actual.columna}'
                dot_code += f'  {nodo_id} [label="{nodo_actual.color}", fillcolor="{nodo_actual.color}", group={nodo_actual.columna}];\n'
                nodo_actual = nodo_actual.derecha
            actual_f = actual_f.siguiente

        actual_c = matriz.columnas.primero
        while actual_c:
            dot_code += f'  C{actual_c.id} [label="{actual_c.id}", group={actual_c.id}];\n'
            actual_c = actual_c.siguiente

        if matriz.filas.primero: dot_code += f'  Raiz -> F{matriz.filas.primero.id};\n'
        if matriz.columnas.primero: dot_code += f'  Raiz -> C{matriz.columnas.primero.id};\n'

        actual_f = matriz.filas.primero
        while actual_f and actual_f.siguiente:
            dot_code += f'  F{actual_f.id} -> F{actual_f.siguiente.id};\n'
            actual_f = actual_f.siguiente

        dot_code += '  { rank=same; Raiz; '
        actual_c = matriz.columnas.primero
        while actual_c:
            dot_code += f'C{actual_c.id}; '
            if actual_c.siguiente:
                dot_code += f'\n  C{actual_c.id} -> C{actual_c.siguiente.id};\n'
            actual_c = actual_c.siguiente
        dot_code += '}\n'

        actual_f = matriz.filas.primero
        while actual_f:
            dot_code += f'  {{ rank=same; F{actual_f.id}; '
            nodo_actual = actual_f.acceso_nodo
            prev_id = f'F{actual_f.id}'
            while nodo_actual:
                nodo_id = f'N_{nodo_actual.fila}_{nodo_actual.columna}'
                dot_code += f'{nodo_id}; '
                dot_code += f'  {prev_id} -> {nodo_id};\n'
                prev_id = nodo_id
                nodo_actual = nodo_actual.derecha
            dot_code += '}\n'
            actual_f = actual_f.siguiente
            
        actual_c = matriz.columnas.primero
        while actual_c:
            nodo_actual = actual_c.acceso_nodo
            prev_id = f'C{actual_c.id}'
            while nodo_actual:
                nodo_id = f'N_{nodo_actual.fila}_{nodo_actual.columna}'
                dot_code += f'  {prev_id} -> {nodo_id};\n'
                prev_id = nodo_id
                nodo_actual = nodo_actual.abajo
            actual_c = actual_c.siguiente
            
        dot_code += "}\n"
        with open(nombre_salida, "w") as f: f.write(dot_code)
        nombre_png = nombre_salida.replace(".dot", ".png")
        if os.system(f"dot -Tpng {nombre_salida} -o {nombre_png}") == 0:
            print(f" Reporte generado: {nombre_png}")
        else:
            print(f"Hubo un error al convertir {nombre_salida}")

    def graficar_imagen_y_arbol(self, id_imagen, nombre_salida="imagen_arbol.dot"):
        nodo_img = self.lista_imagenes.buscar(id_imagen)
        if nodo_img is None: 
            print(f"La imagen {id_imagen} no existe")
            return

        dot = 'digraph Imagen_Y_Arbol {\n  rankdir=TB;\n'
        dot += '  node [shape=record, color=black, fontcolor=black];\n'
        if self.arbol_capas.raiz is not None: dot += self._recorrer_abb_capas(self.arbol_capas.raiz)
            
        dot += '\n  node [shape=box, style=rounded, color=red, fontcolor=black];\n'
        dot += f'  img_{id_imagen} [label="imagen{id_imagen}", style=solid];\n'
        
        capa_ref = nodo_img.primera_capa
        padre_id = f'img_{id_imagen}'
        
        while capa_ref:
            nodo_capa_id = f'ref_capa_{capa_ref.capa.id_capa}'
            dot += f'  {nodo_capa_id} [label="capa_{capa_ref.capa.id_capa}"];\n'
            dot += f'  {padre_id} -> {nodo_capa_id} [color=red];\n'
            
            if self.arbol_capas.buscar(capa_ref.capa.id_capa):
                dot += f'  {nodo_capa_id} -> nodo_{capa_ref.capa.id_capa}:f1 [color=red, style=dashed, constraint=false];\n'
                
            padre_id = nodo_capa_id
            capa_ref = capa_ref.siguiente

        dot += '}\n'
        with open(nombre_salida, "w") as f: f.write(dot)
        nombre_png = nombre_salida.replace(".dot", ".png")
        if os.system(f"dot -Tpng {nombre_salida} -o {nombre_png}") == 0:
            print(f"Reporte generado: {nombre_png}")
        else:
            print(f"Hubo un error al convertir {nombre_salida}")

    def graficar_abb_capas(self):
        dot = 'digraph ABB_Capas {\n  node [shape=record, height=0.5];\n'
        if self.arbol_capas.raiz: dot += self._recorrer_abb_capas(self.arbol_capas.raiz)
        dot += '}\n'
        with open("abb_capas.dot", "w") as f: f.write(dot)
        os.system("dot -Tpng abb_capas.dot -o abb_capas.png")
        print("Reporte generado: abb_capas.png")

    def _recorrer_abb_capas(self, nodo):
        res = f'  nodo_{nodo.id_capa} [label="<f0> |<f1> capa_{nodo.id_capa}| <f2> "];\n'
        if nodo.izq:
            res += self._recorrer_abb_capas(nodo.izq)
            res += f'  nodo_{nodo.id_capa}:f0 -> nodo_{nodo.izq.id_capa}:f1;\n'
        if nodo.der:
            res += self._recorrer_abb_capas(nodo.der)
            res += f'  nodo_{nodo.id_capa}:f2 -> nodo_{nodo.der.id_capa}:f1;\n'
        return res

    def graficar_lista_imagenes(self):
        dot = 'digraph ListaImagenes {\n  rankdir=LR;\n  node [shape=box];\n'
        if self.lista_imagenes.primero:
            actual = self.lista_imagenes.primero
            dot += '  { rank=same; \n'
            while True:
                dot += f'    img_{actual.id_imagen} [label="imagen{actual.id_imagen}"];\n'
                actual = actual.siguiente
                if actual == self.lista_imagenes.primero: break
            dot += '  }\n'
            
            actual = self.lista_imagenes.primero
            while True:
                nxt = actual.siguiente
                dot += f'  img_{actual.id_imagen} -> img_{nxt.id_imagen};\n  img_{nxt.id_imagen} -> img_{actual.id_imagen};\n'
                actual = nxt
                if actual == self.lista_imagenes.primero: break
                
            actual = self.lista_imagenes.primero
            while True:
                capa_ref = actual.primera_capa
                padre_id = f'img_{actual.id_imagen}'
                while capa_ref:
                    dot += f'  ref_{actual.id_imagen}_{capa_ref.capa.id_capa} [label="capa_{capa_ref.capa.id_capa}", style=rounded];\n'
                    dot += f'  {padre_id} -> ref_{actual.id_imagen}_{capa_ref.capa.id_capa};\n'
                    padre_id = f'ref_{actual.id_imagen}_{capa_ref.capa.id_capa}'
                    capa_ref = capa_ref.siguiente
                actual = actual.siguiente
                if actual == self.lista_imagenes.primero: break
        dot += '}\n'
        with open("lista_imagenes.dot", "w") as f: f.write(dot)
        os.system("dot -Tpng lista_imagenes.dot -o lista_imagenes.png")
        print("Reporte generado: lista_imagenes.png")

    def graficar_abb_usuarios(self):
        dot = 'digraph ABB_Usuarios {\n  node [shape=record, color=blue, fontcolor=black];\n'
        if self.arbol_usuarios.raiz:
            dot += self._recorrer_abb_usuarios(self.arbol_usuarios.raiz)
        dot += '}\n'
        with open("abb_usuarios.dot", "w") as f: f.write(dot)
        os.system("dot -Tpng abb_usuarios.dot -o abb_usuarios.png")
        print("Reporte generado: abb_usuarios.png")

    def _recorrer_abb_usuarios(self, nodo):
        res = f'  usr_{nodo.username} [label="<f0> |<f1> {nodo.username}| <f2> "];\n'
        if nodo.izq:
            res += self._recorrer_abb_usuarios(nodo.izq)
            res += f'  usr_{nodo.username}:f0 -> usr_{nodo.izq.username}:f1;\n'
        if nodo.der:
            res += self._recorrer_abb_usuarios(nodo.der)
            res += f'  usr_{nodo.username}:f2 -> usr_{nodo.der.username}:f1;\n'
        if len(nodo.lista_imagenes) > 0:
            padre = f'usr_{nodo.username}:f1'
            for id_img in nodo.lista_imagenes:
                img_nodo = f'img_{nodo.username}_{id_img}'
                res += f'  {img_nodo} [label="img{id_img}", shape=box, color=red];\n  {padre} -> {img_nodo};\n'
                padre = img_nodo
        return res

    def menu(self):
        while True:
            print("\n" + "="*40)
            print("SISTEMA DE GENERACIÓN DE IMÁGENES")
            print("="*40)
            print("1. Carga Masiva (Solo Capas e Imágenes)")
            print("2. Generar Imagen por Capa")
            print("3. Generar Imagen por Lista de Imágenes")
            print("4. Generar Imagen por Recorrido (ABB Capas)")
            print("5. Generar Imagen por Usuario")
            print("6. Reportes de Memoria (Graphviz)")
            print("7. Salir")
            opcion = input("\nSelecciona una opción: ")

            if opcion == "1":
                self.procesar_archivo_capas(input("Ruta de Capas (.cap): "))
                self.procesar_archivo_imagenes(input("Ruta de Imágenes (.im): "))
                self.procesar_archivo_usuarios(input("Ruta de Usuarios (.usr): "))
                print("Carga masiva completada con éxito.")

            elif opcion == "2":
                id_capa = int(input("Ingrese ID de Capa: "))
                self.generar_imagen_capa_unica(id_capa)

            elif opcion == "3":
                id_img = int(input("Ingrese ID de Imagen: "))
                self.generar_imagen_png(id_img)

            elif opcion == "4":
                tipo = input("Tipo de recorrido (preorden, inorden, postorden): ")
                limite = int(input("Cantidad de capas a superponer: "))
                self.generar_imagen_por_recorrido(tipo, limite)

            elif opcion == "5":
                usr = input("Nombre de usuario: ")
                nodo = self.arbol_usuarios.buscar(usr)
                if nodo and nodo.lista_imagenes:
                    print(f"Imágenes de {usr}: {nodo.lista_imagenes}")
                    id_img = int(input("Seleccione el ID a graficar: "))
                    if id_img in nodo.lista_imagenes:
                        self.generar_imagen_png(id_img)
                    else: print("La imagen no pertenece al usuario.")
                else: print("Usuario no encontrado o sin imágenes.")

            elif opcion == "6":
                print("\nGenerando reportes...")
                self.graficar_abb_capas()
                self.graficar_lista_imagenes()
                self.graficar_abb_usuarios()
                
                print("\n--- Reportes Específicos ---")
                id_capa = int(input("Ingrese el ID de la capa para graficar su Matriz Dispersa: "))
                self.graficar_matriz_graphviz(id_capa, f"matriz_capa{id_capa}.dot")
                
                id_img = int(input("Ingrese el ID de la imagen para graficar sus enlaces al árbol: "))
                self.graficar_imagen_y_arbol(id_img, f"imagen{id_img}_arbol.dot")

            elif opcion == "7":
                print("Adiós")
                break

if __name__ == "__main__":
    app = GeneradorImagenesApp()
    
    print("¡Sistema Inicializado!")
    print("Por favor, selecciona la Opción 1 para cargar tus archivos (.cap, .im, .usr)")
    
    app.menu()