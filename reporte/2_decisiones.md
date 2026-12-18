| Decisión | Opción elegida | Alternativa | Razón |
|---|---|---|---|
| Framework | LangGraph | LangChain create_agent | Necesito pausar para la aprobación y conservar el estado. |
| Quién calcula el total | Código (calcular_cotizacion) | Que lo sume el modelo | El modelo predice texto, no hace cuentas; un total equivocado cuesta dinero. |
| Precio al registrar | Se recalcula con el catálogo | Recibirlo como argumento | Si la herramienta no acepta precios, nadie puede convencer al modelo de cambiarlos. |
| Memoria de corto plazo | Checkpointer SQLite por thread_id | MemorySaver en RAM | Un pedido pausado no puede perderse si se cierra el programa. |
| Memoria de largo plazo | Store SQLite por usuario | Un archivo JSON suelto | Se consulta por usuario y vive en el mismo archivo que la conversación. |
| Si falla el catálogo | Avisar y no cotizar | Usar una copia guardada | Prefiero no cotizar a cotizar con precios viejos. |
| Permisos en Supabase | Tabla nueva donde el agente solo agrega | Usar la tabla de la app de Bolt | Si el agente se equivoca, no puede leer, cambiar ni borrar pre-órdenes. |
| Modelo | Gemini Flash-Lite (nivel gratuito) | Un modelo de pago | Costo cero para el curso; los clientes son sintéticos. |