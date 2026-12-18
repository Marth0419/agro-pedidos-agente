# ✏️ SECCIÓN 1 · PROBLEMA Y ALCANCE (15 pts)  ·  archivo: p1_alcance.py

PROYECTO = {
    "nombre": "Agro Pedidos en código",

    # ── Situación, brecha, impacto y necesidad. Los tiempos son ESTIMACIONES, no mediciones.
    "situacion": "En la forrajera Distribuidora Ulloa los ganaderos piden como hablan («10 del de 18») y el encargado interpreta cada pedido, busca precios y existencias y arma la cotización a mano. Se estiman unos 20 pedidos al día y 6 minutos por pedido.",
    "brecha":    "Nada conecta el lenguaje del cliente con el catálogo: cada cotización depende de que el encargado esté libre y recuerde apodos, precios y existencias.",
    "impacto":   "Son cerca de 2 horas diarias del encargado (estimación), el cliente espera su cotización y se puede prometer mercancía agotada o un precio equivocado.",
    "necesidad": "Un agente que entienda el pedido, cotice con los precios del catálogo y deje la pre-orden lista, sin registrar nada hasta que una persona lo apruebe.",

    # ── 2 o 3 tareas: (tarea verificable, ¿requiere aprobación humana?, razón de la aprobación)
    "tareas": [
        ("Busca en el catálogo de Supabase los productos que pide el cliente y, si lo pide, información pública en internet (MCP)", False, ""),
        ("Calcula la cotización con los precios y existencias del catálogo, y avisa lo que falta", False, ""),
        ("Registra la pre-orden del cliente en Supabase", True,
         "Compromete precio, mercancía y fecha de entrega con el cliente; un registro equivocado aparta producto que otro necesita."),
    ],

    "no_hace": [
        "No da dosis ni tratamientos de medicamentos veterinarios: eso lo atiende el encargado o un veterinario.",
        "No cambia precios ni aplica descuentos: el precio siempre sale del catálogo.",
        "No registra pre-órdenes sin aprobación humana, ni de clientes que no estén dados de alta.",
        "No cobra, no factura y no descuenta existencias.",
    ],

    "requisitos_funcionales": [
        "Encontrar productos por nombre o por apodo.",
        "Cotizar una o varias líneas y separar lo que no alcanza en existencias.",
        "Consultar información pública de un producto mediante un servidor MCP en línea.",
        "Registrar la pre-orden en Supabase solo con aprobación humana.",
    ],
    "requisitos_no_funcionales": [
        "Latencia: responder cada solicitud en menos de 30 s con el modelo gratuito.",
        "Costo: cero, con el nivel gratuito de Gemini, Supabase, Exa y LangSmith.",
        "Persistencia: conservar la conversación y las preferencias aunque el programa se reinicie.",
        "Seguridad: ninguna llave en el código y ningún teléfono o domicilio de clientes en las respuestas.",
    ],
}

ENLACE_REPO = "https://github.com/Marth0419/agro-pedidos-agente"
