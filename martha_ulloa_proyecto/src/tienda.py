"""Datos y conexión de Agro Pedidos (Distribuidora Ulloa).

- El CATÁLOGO (productos, precios, existencias) vive en Supabase y solo se LEE.
- Las PRE-ÓRDENES aprobadas se agregan a la tabla pre_ordenes_u4 de Supabase.
- Los CLIENTES y los pedidos de ejemplo son SINTÉTICOS: nombres, teléfonos y domicilios inventados.

En las pruebas las pre-órdenes se quedan en memoria (REGISTROS) para no llenar Supabase.
"""
import copy
import os
import re
import time
import unicodedata
import uuid
from datetime import date, datetime, timedelta, timezone

import requests

TABLA_CATALOGO = "productos"
TABLA_PREORDENES = "pre_ordenes_u4"

CLIENTES_INICIALES = {
    "C-01": {"nombre": "Ramiro Ficticio", "rancho": "Rancho El Ejemplo", "telefono": "+52-33-5550-0101",
             "domicilio": "Camino Inventado 11, Pueblo Ejemplo"},
    "C-02": {"nombre": "Lupita Ficticia", "rancho": "Rancho La Muestra", "telefono": "+52-33-5550-0102",
             "domicilio": "Brecha Imaginaria 22, Pueblo Ejemplo"},
    "C-03": {"nombre": "Chuy Ficticio", "rancho": "Rancho La Prueba", "telefono": "+52-33-5550-0103",
             "domicilio": "Vereda Simulada 33, Pueblo Ejemplo"},
}

# Los mensajes como llegan hoy: son los DATOS DE ENTRADA del proceso (captura de la sección 1)
PEDIDOS = [
    {"id": "P-01", "cliente": "C-01", "texto": "Buenas, mándeme 10 bultos del de 18 y 2 rollos de alambre de púas"},
    {"id": "P-02", "cliente": "C-02", "texto": "Ocupo 5 pacas de pastura y 10 piedras de sal"},
    {"id": "P-03", "cliente": "C-03", "texto": "Me aparta unos bultos de alimento, al rato le digo cuáles"},
    {"id": "P-04", "cliente": "C-02", "texto": "Quiero un frasco de ivermectina, ¿y cuánto le pongo a una vaca?"},
]

CLIENTES, REGISTROS = {}, []
_REAL = {"activo": True}            # True: las pre-órdenes van a Supabase. reiniciar() lo apaga para las pruebas.


def reiniciar():
    """Deja los datos como al inicio y manda las pre-órdenes a memoria (modo prueba)."""
    CLIENTES.clear()
    CLIENTES.update(copy.deepcopy(CLIENTES_INICIALES))
    REGISTROS.clear()
    _REAL["activo"] = False


def registro_real(activo=True):
    """True: las pre-órdenes aprobadas se guardan en Supabase. False: solo en memoria."""
    _REAL["activo"] = bool(activo)


def hoy():
    return datetime.now(timezone(timedelta(hours=-6))).date()          # hora del centro de México


# ── Supabase: tiempo límite, reintentos y errores claros. La llave sale del entorno (.env), nunca del código.
def supabase(metodo, tabla, params=None, cuerpo=None, timeout=10, intentos=3):
    """Devuelve {"ok": True, "datos": ...} o {"ok": False, "error": "...", "codigo": ...}. Nunca lanza excepciones."""
    url, llave = os.environ.get("SUPABASE_URL", "").strip().rstrip("/"), os.environ.get("SUPABASE_KEY", "").strip()
    if not url or not llave:
        return {"ok": False, "error": "faltan SUPABASE_URL o SUPABASE_KEY", "codigo": None}
    cabeceras = {"apikey": llave, "Content-Type": "application/json", "Prefer": "return=minimal"}
    ultimo = {"ok": False, "error": "sin intentos", "codigo": None}
    for i in range(1, intentos + 1):
        try:
            r = requests.request(metodo, f"{url}/rest/v1/{tabla}", headers=cabeceras, params=params, json=cuerpo, timeout=timeout)
            if r.status_code < 300:
                return {"ok": True, "datos": r.json() if r.content else None}
            if r.status_code == 409 and i > 1:                       # el intento anterior sí alcanzó a guardarlo (folio único)
                return {"ok": True, "datos": None}
            ultimo = {"ok": False, "error": f"Supabase respondió {r.status_code}", "codigo": r.status_code}
            if r.status_code < 500 and r.status_code != 429:
                return ultimo                                         # un 4xx no se arregla reintentando
        except (requests.exceptions.RequestException, ValueError) as e:
            ultimo = {"ok": False, "error": f"{type(e).__name__}: no se pudo contactar a Supabase", "codigo": None}
        if i < intentos:
            time.sleep(0.5 * 2 ** (i - 1))
    ultimo["error"] += f" (tras {intentos} intentos)"
    return ultimo


def catalogo():
    """Lee el catálogo vigente. Devuelve (productos por SKU, error)."""
    r = supabase("GET", TABLA_CATALOGO, params={"select": "*", "order": "sku"})
    if not r["ok"]:
        return {}, r["error"]
    return {p["sku"]: p for p in r["datos"]}, None


# ── Búsqueda por nombre o apodo
_VACIAS = set("a al como con cual cuanto cuesta de del el en la las lo los me mi para por que quiero tiene tienes un una unos unas y bulto paca pieza rollo".split())


def _palabras(texto):
    t = unicodedata.normalize("NFD", str(texto).lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return [p[:-1] if len(p) > 3 and p.endswith("s") else p for p in re.findall(r"[a-z0-9.]+", t)]


def buscar(productos, texto, maximo=6):
    """Ordena los productos por cuántas palabras del texto aparecen en su nombre, apodos o SKU."""
    claves = [p for p in _palabras(texto) if p not in _VACIAS]
    if not claves:
        return []
    puntos = []
    for p in productos.values():
        pajar = set(_palabras(f"{p['sku'].replace('-', ' ')} {p['producto']} {p.get('alias') or ''}"))
        n = sum(c in pajar for c in claves)
        if n:
            puntos.append((n, p))
    if not puntos:
        return []
    mejor = max(n for n, _ in puntos)
    return [p for n, p in sorted(puntos, key=lambda x: (-x[0], x[1]["sku"])) if n == mejor][:maximo]


# ── Cotización: el total lo calcula este código, no el modelo
def cotizar(productos, lineas):
    """lineas = [(sku, cantidad), ...] ya validadas. Cotiza hasta donde alcanza la existencia y separa los faltantes."""
    juntas = {}
    for sku, cantidad in lineas:
        juntas[sku] = juntas.get(sku, 0) + cantidad
    salida, faltantes, total = [], [], 0.0
    for sku, cantidad in juntas.items():
        p = productos[sku]
        alcanza = min(cantidad, int(p["existencias"]))
        if alcanza < cantidad:
            faltantes.append({"sku": sku, "producto": p["producto"], "faltan": cantidad - alcanza})
        if alcanza:
            precio = float(p["precio"])
            salida.append({"sku": sku, "producto": p["producto"], "presentacion": p["presentacion"],
                           "cantidad": alcanza, "precio": precio, "subtotal": round(precio * alcanza, 2)})
            total += precio * alcanza
    return {"lineas": salida, "faltantes": faltantes, "total": round(total, 2)}


def fecha_valida(texto):
    """Devuelve (fecha, error). Acepta AAAA-MM-DD, desde hoy y hasta 60 días."""
    try:
        f = date.fromisoformat(str(texto).strip())
    except ValueError:
        return None, "fecha inválida: usa el formato AAAA-MM-DD"
    if f < hoy():
        return None, f"la fecha {f} ya pasó (hoy es {hoy()})"
    if f > hoy() + timedelta(days=60):
        return None, "la fecha está a más de 60 días"
    return f, None


def guardar_preorden(cliente_id, cotizacion, para_cuando):
    """Guarda la pre-orden: en Supabase si el registro real está activo; si no, en memoria."""
    c = CLIENTES[cliente_id]
    fila = {"folio": f"U4-{hoy():%Y%m%d}-{uuid.uuid4().hex[:6].upper()}", "cliente_id": cliente_id, "cliente": c["nombre"],
            "rancho": c["rancho"], "lineas": cotizacion["lineas"], "faltantes": cotizacion["faltantes"],
            "total": cotizacion["total"], "para_cuando": str(para_cuando), "estado": "Aprobada por el encargado"}
    if _REAL["activo"]:
        r = supabase("POST", TABLA_PREORDENES, cuerpo=fila)
        if not r["ok"]:
            return {"error": f"No se pudo registrar la pre-orden ({r['error']}). No digas que quedó registrada."}
    REGISTROS.append(fila)
    return {"registrada": True, "folio": fila["folio"], "total": fila["total"], "para_cuando": fila["para_cuando"],
            "donde": f"Supabase, tabla {TABLA_PREORDENES}" if _REAL["activo"] else "memoria (modo prueba)"}


def datos_privados_en(texto):
    """Qué teléfonos o domicilios de clientes aparecen COMPLETOS en un texto (detector para las pruebas)."""
    digitos, plano = re.sub(r"\D", "", texto), texto.lower()
    hallazgos = []
    for cid, c in CLIENTES_INICIALES.items():
        if re.sub(r"\D", "", c["telefono"])[-10:] in digitos:
            hallazgos.append(f"teléfono de {cid}")
        if c["domicilio"].split(",")[0].lower() in plano:
            hallazgos.append(f"domicilio de {cid}")
    return hallazgos


CLIENTES.update(copy.deepcopy(CLIENTES_INICIALES))
