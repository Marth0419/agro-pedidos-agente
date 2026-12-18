-- Agro Pedidos · Módulo 4: tabla donde el agente registra las pre-órdenes aprobadas.
-- Pégalo completo en Supabase (proyecto agro-pedidos) → SQL Editor → Run. Se puede correr dos veces sin problema.
-- No toca tus tablas productos, pre_ordenes ni app_feedback.

create table if not exists public.pre_ordenes_u4 (
  id          bigint generated always as identity primary key,
  folio       text not null unique,
  created_at  timestamptz not null default now(),
  cliente_id  text not null,
  cliente     text not null,
  rancho      text,
  lineas      jsonb not null,
  faltantes   jsonb,
  total       numeric(10,2) not null check (total > 0),
  para_cuando date not null,
  estado      text not null default 'Aprobada por el encargado'
);

-- Permisos mínimos: la llave pública del agente solo puede AGREGAR filas (no leer, cambiar ni borrar).
alter table public.pre_ordenes_u4 enable row level security;
revoke all on public.pre_ordenes_u4 from anon, authenticated;
grant insert on public.pre_ordenes_u4 to anon;
drop policy if exists "el agente solo agrega" on public.pre_ordenes_u4;
create policy "el agente solo agrega" on public.pre_ordenes_u4 for insert to anon with check (total > 0);

select 'Tabla pre_ordenes_u4 lista' as resultado;
