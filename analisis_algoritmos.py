"""
Sistema de Análisis de Algoritmos para Grafos y Matrices
=========================================================
Programa que implementa diversas técnicas de análisis de algoritmos:
- Programación Dinámica (determinista y probabilística)
- Caminos y Circuitos de Euler
- Caminos de Hamilton
- Verificación de grafos planos
- Coloración de grafos

Autor: Sistema de Análisis de Algoritmos
Fecha: Noviembre 2025
"""

import random
from collections import defaultdict, deque
from typing import List, Dict, Tuple, Optional
import copy


# ============================================================================
# UTILIDADES PARA GRAFOS
# ============================================================================

class Grafo:
    """Clase para representar un grafo con sus operaciones básicas"""
    
    def __init__(self, vertices: int, dirigido: bool = False):
        """
        Inicializa un grafo
        Args:
            vertices: Número de vértices del grafo
            dirigido: Si es True, el grafo es dirigido; si es False, no dirigido
        """
        self.V = vertices
        self.dirigido = dirigido
        self.adyacencia = defaultdict(list)  # Lista de adyacencia
        self.aristas = []  # Lista de aristas (u, v, peso)
        # Mapeo de índices a letras y viceversa
        self.indice_a_letra = {i: chr(65 + i) for i in range(vertices)}  # 0->A, 1->B, etc.
        self.letra_a_indice = {chr(65 + i): i for i in range(vertices)}
    
    def agregar_arista(self, u, v, peso: int = 1):
        """Agrega una arista al grafo (u y v pueden ser letras o índices)"""
        # Convertir a índices si son letras
        u_idx = self.letra_a_indice[u] if isinstance(u, str) else u
        v_idx = self.letra_a_indice[v] if isinstance(v, str) else v
        
        self.adyacencia[u_idx].append((v_idx, peso))
        self.aristas.append((u_idx, v_idx, peso))
        
        # Si no es dirigido, agregamos la arista inversa
        if not self.dirigido:
            self.adyacencia[v_idx].append((u_idx, peso))
    
    def obtener_grados(self) -> Dict[int, int]:
        """Retorna un diccionario con el grado de cada vértice"""
        grados = {i: 0 for i in range(self.V)}
        for u in self.adyacencia:
            for v, _ in self.adyacencia[u]:
                grados[u] += 1
                if self.dirigido:
                    grados[v] += 1
        return grados
    
    def mostrar(self):
        """Muestra el grafo en formato legible"""
        print(f"\nGrafo ({'Dirigido' if self.dirigido else 'No Dirigido'}) con {self.V} vértices:")
        print("-" * 50)
        for u in range(self.V):
            letra_u = self.indice_a_letra[u]
            if u in self.adyacencia:
                vecinos = [f"{self.indice_a_letra[v]}(peso:{p})" for v, p in self.adyacencia[u]]
                print(f"Vértice {letra_u}: {' → '.join(vecinos)}")
            else:
                print(f"Vértice {letra_u}: (sin conexiones)")
        print("-" * 50)


def generar_grafo_aleatorio(vertices: int, aristas: int, dirigido: bool = False) -> Grafo:
    """Genera un grafo aleatorio para pruebas"""
    g = Grafo(vertices, dirigido)
    aristas_agregadas = 0
    
    while aristas_agregadas < aristas:
        u = random.randint(0, vertices - 1)
        v = random.randint(0, vertices - 1)
        if u != v:  # Evitar auto-bucles
            peso = random.randint(1, 10)
            g.agregar_arista(u, v, peso)
            aristas_agregadas += 1
    
    return g


# ============================================================================
# 1. PROGRAMACIÓN DINÁMICA DETERMINISTA
# ============================================================================

def fibonacci_pd(n: int) -> int:
    """
    Calcula el n-ésimo número de Fibonacci usando Programación Dinámica
    Complejidad: O(n) tiempo, O(n) espacio
    """
    if n <= 1:
        return n
    
    # Tabla para almacenar resultados
    dp = [0] * (n + 1)
    dp[0] = 0
    dp[1] = 1
    
    # Llenar la tabla de forma ascendente
    for i in range(2, n + 1):
        dp[i] = dp[i-1] + dp[i-2]
    
    return dp[n]


def problema_mochila(pesos: List[int], valores: List[int], capacidad: int) -> Tuple[int, List[int]]:
    """
    Resuelve el problema de la mochila 0/1 usando Programación Dinámica
    Args:
        pesos: Lista de pesos de los objetos
        valores: Lista de valores de los objetos
        capacidad: Capacidad máxima de la mochila
    Returns:
        Tupla (valor máximo, lista de índices de objetos seleccionados)
    """
    n = len(pesos)
    
    # Crear tabla DP: dp[i][w] = valor máximo con i objetos y capacidad w
    dp = [[0] * (capacidad + 1) for _ in range(n + 1)]
    
    # Llenar la tabla
    for i in range(1, n + 1):
        for w in range(capacidad + 1):
            # Si no incluimos el objeto i-1
            dp[i][w] = dp[i-1][w]
            
            # Si incluimos el objeto i-1 (si cabe)
            if pesos[i-1] <= w:
                dp[i][w] = max(dp[i][w], dp[i-1][w - pesos[i-1]] + valores[i-1])
    
    # Reconstruir la solución
    objetos_seleccionados = []
    w = capacidad
    for i in range(n, 0, -1):
        if dp[i][w] != dp[i-1][w]:
            objetos_seleccionados.append(i-1)
            w -= pesos[i-1]
    
    return dp[n][capacidad], objetos_seleccionados[::-1]


def floyd_warshall(grafo: Grafo) -> List[List[float]]:
    """
    Algoritmo de Floyd-Warshall para encontrar caminos más cortos entre todos los pares
    Usa Programación Dinámica
    Complejidad: O(V³)
    """
    V = grafo.V
    INF = float('inf')
    
    # Inicializar matriz de distancias
    dist = [[INF] * V for _ in range(V)]
    
    # Distancia de un vértice a sí mismo es 0
    for i in range(V):
        dist[i][i] = 0
    
    # Llenar distancias iniciales con las aristas
    for u in grafo.adyacencia:
        for v, peso in grafo.adyacencia[u]:
            dist[u][v] = peso
    
    # Aplicar Floyd-Warshall
    for k in range(V):
        for i in range(V):
            for j in range(V):
                # Si hay un camino más corto de i a j pasando por k
                if dist[i][k] + dist[k][j] < dist[i][j]:
                    dist[i][j] = dist[i][k] + dist[k][j]
    
    return dist


# ============================================================================
# 2. PROGRAMACIÓN DINÁMICA PROBABILÍSTICA
# ============================================================================

def camino_esperado_probabilistico(matriz_prob: List[List[Tuple[float, float]]]) -> float:
    """
    Calcula el valor esperado de un camino en una matriz con probabilidades
    matriz_prob[i][j] = (valor, probabilidad)
    
    Útil en problemas de decisión bajo incertidumbre
    """
    n = len(matriz_prob)
    m = len(matriz_prob[0])
    
    # dp[i][j] = valor esperado desde (0,0) hasta (i,j)
    dp = [[0.0] * m for _ in range(n)]
    
    # Caso base: posición inicial
    dp[0][0] = matriz_prob[0][0][0] * matriz_prob[0][0][1]
    
    # Primera fila
    for j in range(1, m):
        valor, prob = matriz_prob[0][j]
        dp[0][j] = dp[0][j-1] + (valor * prob)
    
    # Primera columna
    for i in range(1, n):
        valor, prob = matriz_prob[i][0]
        dp[i][0] = dp[i-1][0] + (valor * prob)
    
    # Llenar el resto de la tabla
    for i in range(1, n):
        for j in range(1, m):
            valor, prob = matriz_prob[i][j]
            # Tomamos el máximo valor esperado entre venir de arriba o de la izquierda
            dp[i][j] = max(dp[i-1][j], dp[i][j-1]) + (valor * prob)
    
    return dp[n-1][m-1]


def juego_monedas_pd(monedas: List[int]) -> int:
    """
    Juego de monedas con estrategia óptima usando PD
    Dos jugadores toman monedas de los extremos alternadamente
    Retorna el valor máximo que puede obtener el primer jugador
    """
    n = len(monedas)
    if n == 0:
        return 0
    
    # dp[i][j] = máximo valor que puede obtener el jugador actual
    # considerando monedas desde i hasta j
    dp = [[0] * n for _ in range(n)]
    
    # Caso base: una sola moneda
    for i in range(n):
        dp[i][i] = monedas[i]
    
    # Llenar la tabla
    for longitud in range(2, n + 1):
        for i in range(n - longitud + 1):
            j = i + longitud - 1
            
            # Tomar moneda izquierda
            izq = monedas[i] + min(dp[i+2][j] if i+2 <= j else 0,
                                   dp[i+1][j-1] if i+1 <= j-1 else 0)
            
            # Tomar moneda derecha
            der = monedas[j] + min(dp[i+1][j-1] if i+1 <= j-1 else 0,
                                   dp[i][j-2] if i <= j-2 else 0)
            
            dp[i][j] = max(izq, der)
    
    return dp[0][n-1]


# ============================================================================
# 3. CAMINO DE EULER
# ============================================================================

def tiene_camino_euler(grafo: Grafo) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Verifica si un grafo tiene un camino de Euler
    Un camino de Euler visita cada ARISTA exactamente una vez
    
    Condiciones:
    - Grafo no dirigido: exactamente 0 o 2 vértices con grado impar
    - Grafo dirigido: a lo más un vértice con (grado_salida - grado_entrada = 1)
                      y a lo más uno con (grado_entrada - grado_salida = 1)
    
    Returns:
        (tiene_camino, vertice_inicio_letra, vertice_fin_letra)
    """
    if not grafo.dirigido:
        # Grafo no dirigido
        grados = grafo.obtener_grados()
        vertices_grado_impar = [v for v in grados if grados[v] % 2 == 1]
        
        if len(vertices_grado_impar) == 0:
            # Es un circuito de Euler
            return True, grafo.indice_a_letra[0], grafo.indice_a_letra[0]
        elif len(vertices_grado_impar) == 2:
            # Es un camino de Euler (no circuito)
            return True, grafo.indice_a_letra[vertices_grado_impar[0]], grafo.indice_a_letra[vertices_grado_impar[1]]
        else:
            return False, None, None
    else:
        # Grafo dirigido
        grado_entrada = defaultdict(int)
        grado_salida = defaultdict(int)
        
        for u in grafo.adyacencia:
            for v, _ in grafo.adyacencia[u]:
                grado_salida[u] += 1
                grado_entrada[v] += 1
        
        inicio = fin = -1
        for v in range(grafo.V):
            diff = grado_salida[v] - grado_entrada[v]
            if diff > 1 or diff < -1:
                return False, None, None
            elif diff == 1:
                if inicio != -1:
                    return False, None, None
                inicio = v
            elif diff == -1:
                if fin != -1:
                    return False, None, None
                fin = v
        
        if inicio == -1 and fin == -1:
            return True, grafo.indice_a_letra[0], grafo.indice_a_letra[0]  # Circuito
        elif inicio != -1 and fin != -1:
            return True, grafo.indice_a_letra[inicio], grafo.indice_a_letra[fin]
        else:
            return False, None, None


def encontrar_camino_euler(grafo: Grafo) -> List[str]:
    """
    Encuentra un camino de Euler usando el algoritmo de Hierholzer
    Retorna el camino como lista de letras
    """
    tiene_camino, inicio_letra, _ = tiene_camino_euler(grafo)
    if not tiene_camino:
        return []
    
    inicio = grafo.letra_a_indice[inicio_letra]
    
    # Crear copia de la lista de adyacencia
    adyacencia_copia = defaultdict(list)
    for u in grafo.adyacencia:
        adyacencia_copia[u] = list(grafo.adyacencia[u])
    
    camino = []
    pila = [inicio]
    
    while pila:
        v = pila[-1]
        
        if adyacencia_copia[v]:
            # Si hay aristas disponibles
            siguiente, _ = adyacencia_copia[v].pop()
            pila.append(siguiente)
            
            # Si no es dirigido, eliminar arista inversa
            if not grafo.dirigido:
                for i, (destino, peso) in enumerate(adyacencia_copia[siguiente]):
                    if destino == v:
                        adyacencia_copia[siguiente].pop(i)
                        break
        else:
            # No hay más aristas, agregar al camino
            camino.append(pila.pop())
    
    # Convertir índices a letras
    return [grafo.indice_a_letra[v] for v in camino[::-1]]


# ============================================================================
# 4. CIRCUITO DE EULER
# ============================================================================

def tiene_circuito_euler(grafo: Grafo) -> bool:
    """
    Verifica si un grafo tiene un circuito de Euler
    Un circuito de Euler visita cada ARISTA exactamente una vez y vuelve al inicio
    
    Condiciones:
    - Grafo no dirigido: todos los vértices tienen grado par
    - Grafo dirigido: todos los vértices tienen grado_entrada = grado_salida
    """
    if not grafo.dirigido:
        grados = grafo.obtener_grados()
        return all(grado % 2 == 0 for grado in grados.values())
    else:
        grado_entrada = defaultdict(int)
        grado_salida = defaultdict(int)
        
        for u in grafo.adyacencia:
            for v, _ in grafo.adyacencia[u]:
                grado_salida[u] += 1
                grado_entrada[v] += 1
        
        for v in range(grafo.V):
            if grado_entrada[v] != grado_salida[v]:
                return False
        
        return True


# ============================================================================
# 5. CAMINO DE HAMILTON
# ============================================================================

def tiene_camino_hamilton(grafo: Grafo) -> Tuple[bool, List[str]]:
    """
    Verifica si existe un camino Hamiltoniano (visita cada VÉRTICE una vez)
    Usa backtracking para explorar todos los caminos posibles
    
    Returns:
        (existe_camino, camino_encontrado_en_letras)
    """
    camino = [0]  # Empezamos desde el vértice 0
    visitados = {0}
    
    if _backtrack_hamilton(grafo, 0, camino, visitados, grafo.V):
        # Convertir índices a letras
        camino_letras = [grafo.indice_a_letra[v] for v in camino]
        return True, camino_letras
    else:
        return False, []


def _backtrack_hamilton(grafo: Grafo, v_actual: int, camino: List[int], 
                        visitados: set, objetivo: int) -> bool:
    """
    Función auxiliar recursiva para encontrar camino Hamiltoniano
    """
    # Si hemos visitado todos los vértices
    if len(camino) == objetivo:
        return True
    
    # Explorar vecinos
    if v_actual in grafo.adyacencia:
        for vecino, _ in grafo.adyacencia[v_actual]:
            if vecino not in visitados:
                # Hacer el movimiento
                camino.append(vecino)
                visitados.add(vecino)
                
                # Recursión
                if _backtrack_hamilton(grafo, vecino, camino, visitados, objetivo):
                    return True
                
                # Deshacer el movimiento (backtrack)
                camino.pop()
                visitados.remove(vecino)
    
    return False


def tiene_circuito_hamilton(grafo: Grafo) -> Tuple[bool, List[str]]:
    """
    Verifica si existe un circuito Hamiltoniano
    (camino que visita todos los vértices y regresa al inicio)
    Retorna el circuito como lista de letras
    """
    tiene_camino, camino_letras = tiene_camino_hamilton(grafo)
    
    if not tiene_camino:
        return False, []
    
    # Convertir letras a índices para verificar
    camino_indices = [grafo.letra_a_indice[letra] for letra in camino_letras]
    ultimo = camino_indices[-1]
    primero = camino_indices[0]
    
    if ultimo in grafo.adyacencia:
        for vecino, _ in grafo.adyacencia[ultimo]:
            if vecino == primero:
                return True, camino_letras + [camino_letras[0]]
    
    return False, []


# ============================================================================
# 6. VERIFICACIÓN DE GRAFOS PLANOS
# ============================================================================

def es_grafo_plano(grafo: Grafo) -> Tuple[bool, str]:
    """
    Verifica si un grafo es plano usando el Teorema de Kuratowski
    
    Un grafo es plano si puede dibujarse en un plano sin que las aristas se crucen
    
    Condiciones necesarias:
    1. Fórmula de Euler: V - E + F = 2 (para grafos conexos planos)
    2. Si V ≥ 3 y el grafo es plano, entonces E ≤ 3V - 6
    3. No contiene subdivisiones de K5 o K3,3 (Teorema de Kuratowski)
    
    Esta implementación usa las condiciones necesarias (no suficientes)
    """
    V = grafo.V
    E = len(grafo.aristas)
    
    # Verificar condición necesaria básica
    if V >= 3 and E > 3 * V - 6:
        return False, f"No cumple condición necesaria: E={E} > 3V-6={3*V-6}"
    
    # Para grafos pequeños, verificar casos específicos
    if V <= 4:
        return True, "Grafo pequeño (V ≤ 4), siempre es plano"
    
    # Verificación adicional: si no hay ciclos de longitud 3, E ≤ 2V - 4
    if not _tiene_triangulo(grafo) and E > 2 * V - 4:
        return False, f"Grafo sin triángulos pero E={E} > 2V-4={2*V-4}"
    
    # Si pasa las pruebas necesarias (no garantiza planaridad completa)
    return True, "Pasa las condiciones necesarias de planaridad"


def _tiene_triangulo(grafo: Grafo) -> bool:
    """Verifica si el grafo tiene al menos un triángulo (ciclo de 3 vértices)"""
    for u in grafo.adyacencia:
        vecinos_u = set(v for v, _ in grafo.adyacencia[u])
        for v, _ in grafo.adyacencia[u]:
            if v in grafo.adyacencia:
                vecinos_v = set(w for w, _ in grafo.adyacencia[v])
                if vecinos_u & vecinos_v:  # Intersección no vacía
                    return True
    return False


# ============================================================================
# 7. COLORACIÓN DE GRAFOS
# ============================================================================

def colorear_grafo(grafo: Grafo, num_colores: int = None) -> Tuple[bool, Dict[str, int], int]:
    """
    Intenta colorear el grafo usando el número mínimo de colores
    Usa algoritmo greedy con backtracking
    
    Args:
        grafo: Grafo a colorear
        num_colores: Número máximo de colores a usar (None = sin límite)
    
    Returns:
        (exito, coloracion_con_letras, num_colores_usados)
    """
    # Si no se especifica, intentar con número cromático máximo (V colores)
    if num_colores is None:
        # Intentar con diferentes números de colores
        for k in range(1, grafo.V + 1):
            exito, coloracion = _colorear_backtracking(grafo, k)
            if exito:
                # Convertir índices a letras
                coloracion_letras = {grafo.indice_a_letra[v]: color for v, color in coloracion.items()}
                return True, coloracion_letras, k
        return False, {}, 0
    else:
        exito, coloracion = _colorear_backtracking(grafo, num_colores)
        if exito:
            # Convertir índices a letras
            coloracion_letras = {grafo.indice_a_letra[v]: color for v, color in coloracion.items()}
            colores_usados = len(set(coloracion.values()))
            return True, coloracion_letras, colores_usados
        return False, {}, 0


def _colorear_backtracking(grafo: Grafo, num_colores: int) -> Tuple[bool, Dict[int, int]]:
    """
    Intenta colorear el grafo con un número específico de colores usando backtracking
    """
    coloracion = {}
    
    if _backtrack_colorear(grafo, 0, coloracion, num_colores):
        return True, coloracion
    return False, {}


def _backtrack_colorear(grafo: Grafo, vertice: int, coloracion: Dict[int, int], 
                        num_colores: int) -> bool:
    """
    Función recursiva para colorear el grafo con backtracking
    """
    # Si hemos coloreado todos los vértices
    if vertice == grafo.V:
        return True
    
    # Intentar cada color
    for color in range(num_colores):
        if _es_color_seguro(grafo, vertice, color, coloracion):
            # Asignar color
            coloracion[vertice] = color
            
            # Recursión
            if _backtrack_colorear(grafo, vertice + 1, coloracion, num_colores):
                return True
            
            # Backtrack
            del coloracion[vertice]
    
    return False


def _es_color_seguro(grafo: Grafo, vertice: int, color: int, 
                     coloracion: Dict[int, int]) -> bool:
    """
    Verifica si es seguro asignar un color a un vértice
    (ningún vecino tiene ese color)
    """
    if vertice in grafo.adyacencia:
        for vecino, _ in grafo.adyacencia[vertice]:
            if vecino in coloracion and coloracion[vecino] == color:
                return False
    return True


def colorear_grafo_greedy(grafo: Grafo) -> Tuple[Dict[str, int], int]:
    """
    Algoritmo greedy para colorear grafos (más rápido pero no óptimo)
    Retorna coloración con letras como claves
    """
    coloracion = {}
    
    for vertice in range(grafo.V):
        # Colores usados por vecinos
        colores_vecinos = set()
        if vertice in grafo.adyacencia:
            for vecino, _ in grafo.adyacencia[vertice]:
                if vecino in coloracion:
                    colores_vecinos.add(coloracion[vecino])
        
        # Asignar el primer color disponible
        color = 0
        while color in colores_vecinos:
            color += 1
        
        coloracion[vertice] = color
    
    # Convertir índices a letras
    coloracion_letras = {grafo.indice_a_letra[v]: color for v, color in coloracion.items()}
    num_colores = len(set(coloracion.values()))
    return coloracion_letras, num_colores


# ============================================================================
# FUNCIONES DE MENÚ E INTERFAZ
# ============================================================================

def mostrar_menu_principal():
    """Muestra el menú principal del programa"""
    print("\n" + "="*60)
    print("  SISTEMA DE ANÁLISIS DE ALGORITMOS - GRAFOS Y MATRICES")
    print("="*60)
    print("\n1.  Programación Dinámica - Fibonacci")
    print("2.  Programación Dinámica - Problema de la Mochila")
    print("3.  Programación Dinámica - Floyd-Warshall (Caminos Mínimos)")
    print("4.  Programación Dinámica Probabilística - Camino Esperado")
    print("5.  Programación Dinámica Probabilística - Juego de Monedas")
    print("6.  Camino de Euler")
    print("7.  Circuito de Euler")
    print("8.  Camino de Hamilton")
    print("9.  Circuito de Hamilton")
    print("10. Grafo Plano")
    print("11. Coloración de Grafos (Óptima)")
    print("12. Coloración de Grafos (Greedy)")
    print("13. Generar Grafo para Pruebas")
    print("0.  Salir")
    print("-"*60)


def ejecutar_fibonacci():
    """Ejecuta el algoritmo de Fibonacci con PD"""
    print("\n--- FIBONACCI CON PROGRAMACIÓN DINÁMICA ---")
    try:
        n = int(input("Ingrese n (posición en la secuencia): "))
        if n < 0:
            print("Error: n debe ser no negativo")
            return
        
        resultado = fibonacci_pd(n)
        print(f"\nResultado: Fibonacci({n}) = {resultado}")
        
        # Mostrar los primeros números para contexto
        if n <= 20:
            secuencia = [fibonacci_pd(i) for i in range(n + 1)]
            print(f"Secuencia: {secuencia}")
    except ValueError:
        print("Error: Ingrese un número válido")


def ejecutar_mochila():
    """Ejecuta el problema de la mochila"""
    print("\n--- PROBLEMA DE LA MOCHILA (0/1) ---")
    try:
        n = int(input("¿Cuántos objetos hay? "))
        pesos = []
        valores = []
        
        for i in range(n):
            peso = int(input(f"Peso del objeto {i+1}: "))
            valor = int(input(f"Valor del objeto {i+1}: "))
            pesos.append(peso)
            valores.append(valor)
        
        capacidad = int(input("Capacidad de la mochila: "))
        
        valor_max, objetos = problema_mochila(pesos, valores, capacidad)
        
        print(f"\n--- RESULTADO ---")
        print(f"Valor máximo obtenido: {valor_max}")
        print(f"Objetos seleccionados (índices): {objetos}")
        
        peso_total = sum(pesos[i] for i in objetos)
        print(f"Peso total: {peso_total}/{capacidad}")
        
    except ValueError:
        print("Error: Ingrese valores numéricos válidos")


def ejecutar_floyd_warshall(grafo: Optional[Grafo] = None):
    """Ejecuta el algoritmo de Floyd-Warshall"""
    print("\n--- FLOYD-WARSHALL: CAMINOS MÍNIMOS ---")
    
    if grafo is None:
        print("No hay grafo cargado. Creando uno de ejemplo...")
        grafo = Grafo(4, dirigido=False)
        grafo.agregar_arista(0, 1, 5)
        grafo.agregar_arista(0, 2, 10)
        grafo.agregar_arista(1, 2, 3)
        grafo.agregar_arista(1, 3, 1)
        grafo.agregar_arista(2, 3, 7)
    
    grafo.mostrar()
    
    distancias = floyd_warshall(grafo)
    
    print("\nMatriz de Distancias Mínimas:")
    print("-" * 40)
    print("     ", end="")
    for j in range(grafo.V):
        print(f"{j:6}", end="")
    print()
    
    for i in range(grafo.V):
        print(f"{i:3}: ", end="")
        for j in range(grafo.V):
            if distancias[i][j] == float('inf'):
                print("   INF", end="")
            else:
                print(f"{distancias[i][j]:6.1f}", end="")
        print()


def ejecutar_camino_esperado():
    """Ejecuta el algoritmo de camino esperado probabilístico"""
    print("\n--- CAMINO ESPERADO CON PROBABILIDADES ---")
    print("Matriz de (valor, probabilidad) para un problema de decisión")
    
    # Ejemplo predefinido
    print("\nUsando ejemplo predefinido 3x3:")
    matriz = [
        [(10, 0.9), (5, 0.5), (8, 0.7)],
        [(3, 0.8), (7, 0.6), (4, 0.9)],
        [(6, 0.7), (9, 0.8), (12, 0.95)]
    ]
    
    print("Matriz:")
    for fila in matriz:
        print(fila)
    
    resultado = camino_esperado_probabilistico(matriz)
    print(f"\nValor esperado del camino óptimo: {resultado:.2f}")


def ejecutar_juego_monedas():
    """Ejecuta el juego de monedas con PD"""
    print("\n--- JUEGO DE MONEDAS (Estrategia Óptima) ---")
    print("Dos jugadores alternan tomando monedas de los extremos")
    
    try:
        entrada = input("Ingrese valores de monedas separados por espacios: ")
        monedas = [int(x) for x in entrada.split()]
        
        if len(monedas) == 0:
            print("Error: Debe ingresar al menos una moneda")
            return
        
        valor_max = juego_monedas_pd(monedas)
        valor_total = sum(monedas)
        
        print(f"\nMonedas: {monedas}")
        print(f"Valor total: {valor_total}")
        print(f"Máximo valor para el primer jugador: {valor_max}")
        print(f"Valor para el segundo jugador: {valor_total - valor_max}")
        
    except ValueError:
        print("Error: Ingrese números válidos separados por espacios")


def ejecutar_camino_euler(grafo: Optional[Grafo] = None):
    """Analiza y encuentra caminos de Euler en el grafo"""
    print("\n--- CAMINO DE EULER ---")
    
    if grafo is None:
        print("No hay grafo cargado. Use la opción 13 para generar uno.")
        return
    
    grafo.mostrar()
    
    # Verificar si existe
    tiene_camino, inicio, fin = tiene_camino_euler(grafo)
    
    if tiene_camino:
        if inicio == fin:
            print(f"\n✓ El grafo TIENE un CIRCUITO de Euler")
            print(f"  (Empieza y termina en el mismo vértice)")
            print(f"  Puede empezar en cualquier vértice")
        else:
            print(f"\n✓ El grafo TIENE un CAMINO de Euler")
            print(f"  Debe empezar en el vértice {inicio} y terminar en {fin}")
        
        # Encontrar y mostrar el camino
        camino = encontrar_camino_euler(grafo)
        if camino:
            print(f"\n  Camino: {' → '.join(camino)}")
            print(f"  Longitud: {len(camino)} vértices, {len(camino)-1} aristas")
    else:
        print("\n✗ El grafo NO tiene un camino de Euler")
        grados = grafo.obtener_grados()
        grados_letras = {grafo.indice_a_letra[v]: g for v, g in grados.items()}
        print(f"  Grados de los vértices: {dict(grados_letras)}")


def ejecutar_circuito_euler(grafo: Optional[Grafo] = None):
    """Analiza si existe un circuito de Euler"""
    print("\n--- CIRCUITO DE EULER ---")
    
    if grafo is None:
        print("No hay grafo cargado. Use la opción 13 para generar uno.")
        return
    
    grafo.mostrar()
    
    if tiene_circuito_euler(grafo):
        print("\n✓ El grafo TIENE un CIRCUITO de Euler")
        print("  (Visita cada arista exactamente una vez y regresa al inicio)")
        
        # Encontrar y mostrar el circuito
        camino = encontrar_camino_euler(grafo)
        if camino:
            print(f"\n  Circuito: {' → '.join(camino)}")
    else:
        print("\n✗ El grafo NO tiene un circuito de Euler")
        grados = grafo.obtener_grados()
        grados_letras = {grafo.indice_a_letra[v]: g for v, g in grados.items()}
        print(f"  Grados de los vértices: {dict(grados_letras)}")


def ejecutar_camino_hamilton(grafo: Optional[Grafo] = None):
    """Analiza si existe un camino Hamiltoniano"""
    print("\n--- CAMINO DE HAMILTON ---")
    print("(Este algoritmo puede ser lento para grafos grandes)")
    
    if grafo is None:
        print("No hay grafo cargado. Use la opción 13 para generar uno.")
        return
    
    if grafo.V > 15:
        respuesta = input(f"El grafo tiene {grafo.V} vértices. Esto puede tardar. ¿Continuar? (s/n): ")
        if respuesta.lower() != 's':
            return
    
    grafo.mostrar()
    
    tiene_camino, camino = tiene_camino_hamilton(grafo)
    
    if tiene_camino:
        print(f"\n✓ El grafo TIENE un camino de Hamilton:")
        print(f"  {' → '.join(camino)}")
    else:
        print("\n✗ El grafo NO tiene un camino de Hamilton")


def ejecutar_circuito_hamilton(grafo: Optional[Grafo] = None):
    """Analiza si existe un circuito Hamiltoniano"""
    print("\n--- CIRCUITO DE HAMILTON ---")
    print("(Este algoritmo puede ser lento para grafos grandes)")
    
    if grafo is None:
        print("No hay grafo cargado. Use la opción 13 para generar uno.")
        return
    
    if grafo.V > 15:
        respuesta = input(f"El grafo tiene {grafo.V} vértices. Esto puede tardar. ¿Continuar? (s/n): ")
        if respuesta.lower() != 's':
            return
    
    grafo.mostrar()
    
    tiene_circuito, camino = tiene_circuito_hamilton(grafo)
    
    if tiene_circuito:
        print(f"\n✓ El grafo TIENE un circuito de Hamilton:")
        print(f"  {' → '.join(camino)}")
    else:
        print("\n✗ El grafo NO tiene un circuito de Hamilton")


def ejecutar_grafo_plano(grafo: Optional[Grafo] = None):
    """Analiza si el grafo es plano"""
    print("\n--- GRAFO PLANO ---")
    
    if grafo is None:
        print("No hay grafo cargado. Use la opción 13 para generar uno.")
        return
    
    grafo.mostrar()
    
    es_plano, razon = es_grafo_plano(grafo)
    
    print(f"\nVértices: {grafo.V}, Aristas: {len(grafo.aristas)}")
    
    if es_plano:
        print(f"✓ El grafo POSIBLEMENTE es plano")
        print(f"  Razón: {razon}")
    else:
        print(f"✗ El grafo NO es plano")
        print(f"  Razón: {razon}")


def ejecutar_colorear_optimo(grafo: Optional[Grafo] = None):
    """Colorea el grafo usando algoritmo óptimo (backtracking)"""
    print("\n--- COLORACIÓN ÓPTIMA DE GRAFOS ---")
    print("(Puede ser lento para grafos grandes)")
    
    if grafo is None:
        print("No hay grafo cargado. Use la opción 13 para generar uno.")
        return
    
    if grafo.V > 12:
        respuesta = input(f"El grafo tiene {grafo.V} vértices. Esto puede tardar. ¿Continuar? (s/n): ")
        if respuesta.lower() != 's':
            return
    
    grafo.mostrar()
    
    print("\nBuscando número cromático mínimo...")
    exito, coloracion, num_colores = colorear_grafo(grafo)
    
    if exito:
        print(f"\n✓ Coloración exitosa con {num_colores} colores")
        print(f"  (Número cromático: χ(G) = {num_colores})")
        print("\nAsignación de colores:")
        for vertice in sorted(coloracion.keys()):
            print(f"  Vértice {vertice}: Color {coloracion[vertice]}")
    else:
        print("\n✗ No se pudo colorear el grafo")


def ejecutar_colorear_greedy(grafo: Optional[Grafo] = None):
    """Colorea el grafo usando algoritmo greedy"""
    print("\n--- COLORACIÓN GREEDY DE GRAFOS ---")
    print("(Rápido pero no garantiza el mínimo)")
    
    if grafo is None:
        print("No hay grafo cargado. Use la opción 13 para generar uno.")
        return
    
    grafo.mostrar()
    
    coloracion, num_colores = colorear_grafo_greedy(grafo)
    
    print(f"\n✓ Coloración completada con {num_colores} colores")
    print("\nAsignación de colores:")
    for vertice in sorted(coloracion.keys()):
        print(f"  Vértice {vertice}: Color {coloracion[vertice]}")


def ejecutar_generar_grafo():
    """Permite al usuario generar un grafo personalizado"""
    print("\n--- GENERAR GRAFO ---")
    print("1. Grafo aleatorio")
    print("2. Grafo manual")
    print("3. Grafo de ejemplo (Camino de Euler)")
    print("4. Grafo de ejemplo (Circuito de Euler)")
    print("5. Grafo completo K_n")
    
    opcion = input("\nSeleccione opción: ")
    
    try:
        if opcion == "1":
            vertices = int(input("Número de vértices: "))
            aristas = int(input("Número de aristas: "))
            dirigido = input("¿Dirigido? (s/n): ").lower() == 's'
            
            grafo = generar_grafo_aleatorio(vertices, aristas, dirigido)
            grafo.mostrar()
            return grafo
            
        elif opcion == "2":
            vertices = int(input("Número de vértices: "))
            dirigido = input("¿Dirigido? (s/n): ").lower() == 's'
            
            grafo = Grafo(vertices, dirigido)
            
            print(f"\nIngrese aristas usando letras A, B, C... (formato: A B peso)")
            print(f"Vértices disponibles: A hasta {grafo.indice_a_letra[grafo.V-1]}")
            print("Ejemplo: A B 5  (conecta A con B con peso 5)")
            print("Ingrese 'fin' para terminar")
            
            while True:
                entrada = input("Arista: ")
                if entrada.lower() == 'fin':
                    break
                
                partes = entrada.split()
                if len(partes) >= 2:
                    u = partes[0].upper()
                    v = partes[1].upper()
                    peso = int(partes[2]) if len(partes) > 2 else 1
                    
                    # Validar que las letras existan
                    if u in grafo.letra_a_indice and v in grafo.letra_a_indice:
                        grafo.agregar_arista(u, v, peso)
                    else:
                        print(f"Error: Use letras válidas (A-{grafo.indice_a_letra[grafo.V-1]})")
            
            grafo.mostrar()
            return grafo
            
        elif opcion == "3":
            # Grafo con camino de Euler
            print("\nCreando grafo con camino de Euler...")
            grafo = Grafo(5, dirigido=False)
            grafo.agregar_arista('A', 'B')
            grafo.agregar_arista('B', 'C')
            grafo.agregar_arista('C', 'D')
            grafo.agregar_arista('D', 'E')
            grafo.agregar_arista('B', 'D')
            grafo.mostrar()
            return grafo
            
        elif opcion == "4":
            # Grafo con circuito de Euler
            print("\nCreando grafo con circuito de Euler...")
            grafo = Grafo(4, dirigido=False)
            grafo.agregar_arista('A', 'B')
            grafo.agregar_arista('B', 'C')
            grafo.agregar_arista('C', 'D')
            grafo.agregar_arista('D', 'A')
            grafo.agregar_arista('A', 'C')
            grafo.mostrar()
            return grafo
            
        elif opcion == "5":
            n = int(input("Valor de n para grafo completo K_n: "))
            print(f"\nCreando grafo completo K_{n}...")
            grafo = Grafo(n, dirigido=False)
            
            for i in range(n):
                for j in range(i + 1, n):
                    grafo.agregar_arista(i, j)
            
            grafo.mostrar()
            return grafo
            
    except ValueError:
        print("Error: Valores inválidos")
    
    return None


# ============================================================================
# FUNCIÓN PRINCIPAL
# ============================================================================

def main():
    """Función principal del programa"""
    print("\n¡Bienvenido al Sistema de Análisis de Algoritmos!")
    print("Este programa implementa diversas técnicas para grafos y matrices")
    
    grafo_actual = None
    
    while True:
        mostrar_menu_principal()
        
        try:
            opcion = input("\nSeleccione una opción: ")
            
            if opcion == "0":
                print("\n¡Gracias por usar el sistema! Hasta pronto.")
                break
            
            elif opcion == "1":
                ejecutar_fibonacci()
            
            elif opcion == "2":
                ejecutar_mochila()
            
            elif opcion == "3":
                ejecutar_floyd_warshall(grafo_actual)
            
            elif opcion == "4":
                ejecutar_camino_esperado()
            
            elif opcion == "5":
                ejecutar_juego_monedas()
            
            elif opcion == "6":
                ejecutar_camino_euler(grafo_actual)
            
            elif opcion == "7":
                ejecutar_circuito_euler(grafo_actual)
            
            elif opcion == "8":
                ejecutar_camino_hamilton(grafo_actual)
            
            elif opcion == "9":
                ejecutar_circuito_hamilton(grafo_actual)
            
            elif opcion == "10":
                ejecutar_grafo_plano(grafo_actual)
            
            elif opcion == "11":
                ejecutar_colorear_optimo(grafo_actual)
            
            elif opcion == "12":
                ejecutar_colorear_greedy(grafo_actual)
            
            elif opcion == "13":
                nuevo_grafo = ejecutar_generar_grafo()
                if nuevo_grafo:
                    grafo_actual = nuevo_grafo
                    print("\n✓ Grafo cargado y listo para usar")
            
            else:
                print("\nOpción no válida. Intente nuevamente.")
            
            input("\nPresione Enter para continuar...")
            
        except KeyboardInterrupt:
            print("\n\nInterrupción detectada. Saliendo...")
            break
        except Exception as e:
            print(f"\nError: {str(e)}")
            input("\nPresione Enter para continuar...")


if __name__ == "__main__":
    main()
