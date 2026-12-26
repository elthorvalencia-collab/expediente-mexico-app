-- Expediente México v1.6 — tablas expediente_* en el servidor Supabase
-- COMPARTIDO ya existente de Héctor Valencia (el mismo de consentidogs y
-- las demás apps). No crea servidor nuevo y no toca ninguna tabla de las
-- otras apps. Idempotente: se puede correr de nuevo sin borrar datos.
-- © 2026 Héctor Valencia. Pegar completo en Supabase > SQL Editor > Run.
--
-- 👑 Panel de dueño: el PIN vive cifrado (bcrypt vía pgcrypto) en
-- expediente_dueno, SIN acceso anon/authenticated directo. El reclamo es
-- atómico y de una sola vez: al crear el PIN el registro se cierra.
-- 👥 expediente_presencia: un renglón por dispositivo (id aleatorio del
-- celular), nombre que la persona puso (opcional), método de entrada y
-- última visita. Sin PIN, sin contraseñas, sin ubicación. Nadie puede
-- leerla desde la app: solo el dueño, vía expediente_estadisticas(pin),
-- ve TOTALES. El latido se registra con expediente_latido (security definer).
-- Nota: en Supabase pgcrypto vive en el esquema extensions.

create extension if not exists pgcrypto;

create table if not exists public.expediente_dueno (
  id integer primary key check (id = 1),
  pin_hash text not null,
  creado timestamptz not null default now()
);
create table if not exists public.expediente_presencia (
  dispositivo text primary key check (char_length(dispositivo) between 8 and 64),
  nombre text check (nombre is null or char_length(nombre) <= 40),
  metodo text not null default 'invitado'
    check (metodo in ('invitado','pin','whatsapp','google','facebook')),
  primera_visita timestamptz not null default now(),
  ultima_visita timestamptz not null default now(),
  visitas integer not null default 1 check (visitas >= 1)
);

alter table public.expediente_dueno enable row level security;
alter table public.expediente_presencia enable row level security;
revoke all on public.expediente_dueno from anon, authenticated;
revoke all on public.expediente_presencia from anon, authenticated;

create or replace function public.expediente_reclamar_dueno(p_pin text)
returns boolean language plpgsql security definer
set search_path = public, extensions as $$
declare v_insertadas integer;
begin
  if p_pin is null or p_pin !~ '^[0-9]{4,8}$' then return false; end if;
  insert into public.expediente_dueno (id, pin_hash)
  values (1, crypt(p_pin, gen_salt('bf')))
  on conflict (id) do nothing;
  get diagnostics v_insertadas = row_count;
  return v_insertadas = 1;
end;
$$;

create or replace function public.expediente_latido(
  p_dispositivo text, p_nombre text default null, p_metodo text default 'invitado')
returns void language plpgsql security definer
set search_path = public, extensions as $$
begin
  if p_dispositivo is null or char_length(p_dispositivo) not between 8 and 64 then return; end if;
  if p_metodo not in ('invitado','pin','whatsapp','google','facebook') then p_metodo := 'invitado'; end if;
  insert into public.expediente_presencia (dispositivo, nombre, metodo)
  values (p_dispositivo, nullif(left(coalesce(p_nombre,''),40),''), p_metodo)
  on conflict (dispositivo) do update
    set nombre = coalesce(excluded.nombre, public.expediente_presencia.nombre),
        metodo = excluded.metodo,
        ultima_visita = now(),
        visitas = public.expediente_presencia.visitas
          + case when public.expediente_presencia.ultima_visita < now() - interval '30 minutes' then 1 else 0 end;
end;
$$;

create or replace function public.expediente_estadisticas(p_pin text)
returns jsonb language plpgsql security definer
set search_path = public, extensions as $$
declare v_ok boolean;
begin
  select exists (
    select 1 from public.expediente_dueno
    where id = 1 and pin_hash = crypt(p_pin, pin_hash)
  ) into v_ok;
  if not v_ok then return null; end if;
  return jsonb_build_object(
    'usuarios', (select count(*) from public.expediente_presencia where metodo <> 'invitado'),
    'conectados', (select count(*) from public.expediente_presencia
                   where ultima_visita > now() - interval '5 minutes'),
    'visitas_hoy', (select count(*) from public.expediente_presencia
                    where ultima_visita::date = current_date),
    'visitas_total', (select coalesce(sum(visitas),0) from public.expediente_presencia)
  );
end;
$$;

revoke all on function public.expediente_reclamar_dueno(text) from public;
revoke all on function public.expediente_latido(text,text,text) from public;
revoke all on function public.expediente_estadisticas(text) from public;
grant execute on function public.expediente_reclamar_dueno(text) to anon, authenticated;
grant execute on function public.expediente_latido(text,text,text) to anon, authenticated;
grant execute on function public.expediente_estadisticas(text) to anon, authenticated;
