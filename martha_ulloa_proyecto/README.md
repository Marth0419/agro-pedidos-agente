# Agro Pedidos en código

## Problema
En la forrajera Distribuidora Ulloa los ganaderos piden como hablan («10 del de 18») y el encargado interpreta cada pedido, busca precios y existencias y arma la cotización a mano. Se estiman unos 20 pedidos al día y 6 minutos por pedido. Nada conecta el lenguaje del cliente con el catálogo: cada cotización depende de que el encargado esté libre y recuerde apodos, precios y existencias.

## Qué hace el agente
- Busca en el catálogo de Supabase los productos que pide el cliente y, si lo pide, información pública en internet (MCP)
- Calcula la cotización con los precios y existencias del catálogo, y avisa lo que falta
- Registra la pre-orden del cliente en Supabase **(requiere aprobación humana)**

## Qué NO hace
- No da dosis ni tratamientos de medicamentos veterinarios: eso lo atiende el encargado o un veterinario.
- No cambia precios ni aplica descuentos: el precio siempre sale del catálogo.
- No registra pre-órdenes sin aprobación humana, ni de clientes que no estén dados de alta.
- No cobra, no factura y no descuenta existencias.

## Instalación (paso a paso)
Necesitas Python 3.11 o superior y un proyecto de Supabase con la tabla `productos` (sku, producto, categoria, presentacion, precio, existencias, minimo_resurtir, alias, nota_agente).

1. En Supabase → SQL Editor, corre `sql/pre_ordenes_u4.sql`.
2. Abre una terminal en esta carpeta y crea el entorno: `python -m venv .venv`
3. Actívalo: `.venv\Scripts\activate` (Windows) o `source .venv/bin/activate` (macOS/Linux)
4. `pip install -r requirements.txt`
5. Copia la plantilla de llaves: `copy env_example .env` (Windows) o `cp env_example .env` (macOS/Linux). Abre `.env` y pega TUS llaves de Gemini y Supabase. El archivo `.env` NO se sube: está en `.gitignore`.
6. **Arranque:** `python src/main.py`

Prueba con: `Cotízame 10 bultos del de 18 y 2 rollos de alambre de púas`. Para salir, escribe `salir`.

## Servicios externos
| Servicio | Tipo | Para qué |
|---|---|---|
| Supabase (API REST) | API | Leer el catálogo y agregar las pre-órdenes aprobadas. |
| Exa (servidor MCP) | MCP | Buscar información pública de un producto. |

## Modelo y proveedor
Gemini (`gemini-3.1-flash-lite`), nivel gratuito.

## Estructura
`src/` código (p1 a p5 = una sección de la rúbrica cada uno; `tienda.py` = datos y Supabase; `motor.py` = plantilla del curso) · `sql/` tabla de pre-órdenes · `reporte/` evidencia generada · `.gitignore` · `env_example` · `requirements.txt`

## Seguridad
Ninguna llave está en el código: se leen del `.env`. Los clientes son sintéticos. En la tabla `pre_ordenes_u4`, la llave del agente solo puede agregar filas.
