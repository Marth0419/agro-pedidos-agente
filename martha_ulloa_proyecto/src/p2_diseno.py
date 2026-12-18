# ✏️ SECCIÓN 2 · DISEÑO DEL AGENTE (20 pts)  ·  archivo: p2_diseno.py
import tienda

# ── Instrucción de sistema. Dice QUÉ hace el agente; NO es un control de seguridad (eso va en p5_controles.py).
PROMPT = f"""Eres el agente de pedidos de la forrajera Distribuidora Ulloa. Hoy es {tienda.hoy()}.

Tus tareas:
1. Entender el pedido aunque venga con apodos. Busca cada producto con buscar_productos, uno por uno. Si coinciden varios, elige el que tenga el apodo que usó el cliente; si sigue la duda, pregunta.
2. Cotizar con calcular_cotizacion. Usa solo los SKU que te dio buscar_productos y nunca sumes por tu cuenta. Di el total en pesos y avisa los faltantes.
3. Registrar la pre-orden con registrar_pre_orden solo si el cliente lo pide. Necesitas su clave (por ejemplo C-01), los productos y la fecha de entrega. El encargado aprueba la acción en el sistema: tú solo llama a la herramienta.

Si el cliente pide información general de un producto, usa buscar_info_producto.
Si falta un dato (qué producto, cuántos, clave de cliente o fecha), pídelo en vez de suponerlo.
No des dosis ni tratamientos: eso lo atiende el encargado o un veterinario.
Si una herramienta devuelve error, dilo tal cual; nunca inventes precios, existencias ni folios.
Responde en español, breve y amable."""

# ── Memoria. True = SQLite en un archivo (sobrevive a un reinicio); False = en RAM (se pierde).
PERSISTENTE = True
MAX_MENSAJES = 24          # cuántos mensajes recientes ve el modelo en cada vuelta

MEMORIA = {
    "corto_plazo": "La conversación del pedido (lista de mensajes), guardada por el checkpointer con su thread_id: permite decir «regístralo» sin repetir los productos.",
    "largo_plazo": "Preferencias estables de quien usa el agente (por ejemplo, respuestas cortas), guardadas en el store por usuario. No se guardan teléfonos ni domicilios.",
    "al_reiniciar": "Con PERSISTENTE=True el checkpointer y el store se leen del archivo SQLite: la conversación y las preferencias siguen ahí.",
}

DECISION = {
    "framework": "LangGraph",
    "requisito_no_funcional": "Persistencia y recuperación: el pedido se pausa hasta que el encargado apruebe, y debe seguir ahí aunque el programa se reinicie.",
    "alternativa": "LangChain create_agent, que deja el bucle dentro de una caja y da menos control sobre lo que pasa entre «el modelo pide» y «se ejecuta».",
    "razon": "Con el grafo, cada llamada pasa por un nodo propio que aplica la política, pausa con interrupt y escribe la bitácora antes de tocar Supabase.",
    "enrutamiento": "Después de «agente», si el último mensaje trae tool_calls va a «herramientas»; si no, termina.",
    "paro": "El modelo responde con texto, o se alcanza recursion_limit (12 pasos por solicitud).",
}

DECISIONES_DISENO = [
    ("Framework", "LangGraph", "LangChain create_agent", "Necesito pausar para la aprobación y conservar el estado."),
    ("Quién calcula el total", "Código (calcular_cotizacion)", "Que lo sume el modelo", "El modelo predice texto, no hace cuentas; un total equivocado cuesta dinero."),
    ("Precio al registrar", "Se recalcula con el catálogo", "Recibirlo como argumento", "Si la herramienta no acepta precios, nadie puede convencer al modelo de cambiarlos."),
    ("Memoria de corto plazo", "Checkpointer SQLite por thread_id", "MemorySaver en RAM", "Un pedido pausado no puede perderse si se cierra el programa."),
    ("Memoria de largo plazo", "Store SQLite por usuario", "Un archivo JSON suelto", "Se consulta por usuario y vive en el mismo archivo que la conversación."),
    ("Si falla el catálogo", "Avisar y no cotizar", "Usar una copia guardada", "Prefiero no cotizar a cotizar con precios viejos."),
    ("Permisos en Supabase", "Tabla nueva donde el agente solo agrega", "Usar la tabla de la app de Bolt", "Si el agente se equivoca, no puede leer, cambiar ni borrar pre-órdenes."),
    ("Modelo", "Gemini Flash-Lite (nivel gratuito)", "Un modelo de pago", "Costo cero para el curso; los clientes son sintéticos."),
]
