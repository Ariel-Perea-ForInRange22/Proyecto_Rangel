# Guía de Uso - Sistema de Análisis de Algoritmos

## ¡CAMBIO IMPORTANTE! 🎉

**Ahora los vértices se representan con LETRAS** en lugar de números:
- A, B, C, D, E... en lugar de 0, 1, 2, 3, 4...

Esto hace que sea **mucho más fácil y cómodo** visualizar los grafos y sus resultados.

---

## Ejemplos de Uso

### 1. Crear un Grafo Manualmente (Opción 14 → 2)

Cuando creas un grafo manual, ahora usas letras:

```
Número de vértices: 5
¿Dirigido? (s/n): n

Ingrese aristas usando letras A, B, C... (formato: A B peso)
Vértices disponibles: A hasta E
Ejemplo: A B 5  (conecta A con B con peso 5)

Arista: A B 3
Arista: B C 2
Arista: A C 5
Arista: C D 1
Arista: fin
```

**Resultado:**
```
Grafo (No Dirigido) con 5 vértices:
--------------------------------------------------
Vértice A: B(peso:3) → C(peso:5)
Vértice B: A(peso:3) → C(peso:2)
Vértice C: B(peso:2) → A(peso:5) → D(peso:1)
Vértice D: C(peso:1)
Vértice E: (sin conexiones)
--------------------------------------------------
```

### 2. Camino de Euler (Opción 7)

Ahora los caminos se muestran con letras:

```
✓ Camino de Euler encontrado:
  A → B → C → D → E
  Longitud: 5 vértices, 4 aristas
```

### 3. Camino de Hamilton (Opción 9)

```
✓ El grafo TIENE un camino de Hamilton:
  A → B → C → D → E
```

### 4. Coloración de Grafos (Opción 12 o 13)

```
✓ Coloración exitosa con 3 colores
  (Número cromático: χ(G) = 3)

Asignación de colores:
  Vértice A: Color 0
  Vértice B: Color 1
  Vértice C: Color 2
  Vértice D: Color 0
  Vértice E: Color 1
```

### 5. Grafos de Ejemplo Predefinidos

#### Opción 14 → 3: Grafo con Camino de Euler
```
Vértice A: B(peso:1)
Vértice B: A(peso:1) → C(peso:1) → D(peso:1)
Vértice C: B(peso:1) → D(peso:1)
Vértice D: C(peso:1) → B(peso:1) → E(peso:1)
Vértice E: D(peso:1)
```

#### Opción 14 → 4: Grafo con Circuito de Euler
```
Vértice A: B(peso:1) → D(peso:1) → C(peso:1)
Vértice B: A(peso:1) → C(peso:1)
Vértice C: B(peso:1) → D(peso:1) → A(peso:1)
Vértice D: A(peso:1) → C(peso:1)
```

---

## Ventajas del Uso de Letras

✅ **Más visual**: Es más fácil recordar "A conecta con B" que "0 conecta con 1"

✅ **Más intuitivo**: Los ejemplos en libros usan letras

✅ **Menos errores**: Es más difícil confundir letras

✅ **Mejor legibilidad**: Los caminos como "A → B → C → D" son más claros

---

## Flujo de Trabajo Recomendado

1. **Generar un grafo** (Opción 14)
   - Aleatorio para pruebas rápidas
   - Manual para casos específicos
   - Ejemplos predefinidos para aprender

2. **Analizar el grafo** con las diferentes técnicas:
   - Verificar propiedades (Euler, Hamilton, planaridad)
   - Encontrar caminos óptimos
   - Colorear el grafo

3. **Interpretar resultados** mostrados con letras claras

---

## Notas Técnicas

- Internamente el programa usa índices numéricos para eficiencia
- La conversión entre letras e índices es automática
- Soporta hasta 26 vértices (A-Z)
- Las flechas Unicode (→) mejoran la legibilidad
