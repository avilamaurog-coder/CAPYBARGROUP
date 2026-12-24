import json, os, sys
B = sys.argv[1]; OUT = sys.argv[2]
VIEJO_ID = 'c4216b62-8d44-462b-9983-69a2951305c3'   # Mauro en GRUPO CAPYBARA
NUEVO_ID = '964689b5-5651-4042-8c56-35830237b0cc'   # Mauro en CAPYBARASERVICIOS
CAPY_CENTRO = 'f254d837-fbe4-44a8-931c-eae6d3b4ba31'
def leer(rel):
    t = open(os.path.join(B, rel)).read()
    t = t.replace(VIEJO_ID, NUEVO_ID).replace('qmjrndimibjoxrigvmgt', 'fodgmtjqlspljyvkfgqf')
    return json.loads(t)
COLS = {r['t']: r['cols'] for r in json.load(open(os.path.join(os.path.dirname(OUT), 'cols_destino.json')))}
def ins(t, filas):
    grupos = {}
    for f in filas:
        g = {k: v for k, v in f.items() if v is not None and k in COLS[t]}
        grupos.setdefault(tuple(sorted(g)), []).append(g)
    out = []
    for cs, fs in grupos.items():
        l = ', '.join('"%s"' % c for c in cs)
        out.append(f"insert into {t} ({l}) select {l} from json_populate_recordset(null::{t}, {lit(fs)});")
    return "\n".join(out)
def lit(x): return "'" + json.dumps(x, ensure_ascii=False).replace("'", "''") + "'::json"
TABLAS = ['centers','profiles','clients','services','service_categories','service_therapists','service_price_history',
  'products','price_lists','price_list_items','combos','combo_items','appointments','payments','clinical_records',
  'clinical_photos','gift_cards','orders','order_items','order_events','internal_notifications','agenda_facturas',
  'agenda_calendarios','agenda_whatsapp','promo_posts']
s = ["begin;", "set local session_replication_role = replica;",
     "create schema if not exists capybara_origen;",
     "revoke all on schema capybara_origen from public, anon, authenticated;",
     "create table if not exists capybara_origen.respaldo (tabla text primary key, filas jsonb not null, copiado timestamptz not null default now());"]
# Respaldo completo (sin transformar) de TODAS las tablas originales, también tienda y portal.
for d in ['public','auth']:
    for f in sorted(os.listdir(os.path.join(B, d))):
        crudo = json.load(open(os.path.join(B, d, f)))
        s.append(f"insert into capybara_origen.respaldo(tabla, filas) values ('{d}.{f[:-5]}', {lit(crudo)}::jsonb) on conflict (tabla) do update set filas = excluded.filas, copiado = now();")
usuarios = [u for u in leer('auth/users.json') if u['id'] != NUEVO_ID]
ident = [i for i in leer('auth/identities.json') if i['user_id'] != NUEVO_ID]
s.append(ins("auth.users", usuarios))
s.append(ins("auth.identities", ident))
centros = leer('public/centers.json')
for c in centros:
    if c['id'] == CAPY_CENTRO: c['name'] = 'GRUPO CAPYBARA'
    c['opening_time'] = c.get('open_time'); c['closing_time'] = c.get('close_time')
for t in TABLAS:
    filas = centros if t == 'centers' else leer(f'public/{t}.json')
    if t == 'profiles': filas = [p for p in filas if p['id'] != NUEVO_ID]
    if not filas: continue
    cols = sorted(set().union(*[f.keys() for f in filas]))
    s.append(ins("public."+t, filas))
ids = "', '".join(c['id'] for c in centros)
s += [
 # Horarios: sin horario por profesional, la agenda 2.0.0 usa therapist_schedules (0=domingo).
 f"""insert into public.therapist_schedules (therapist_id, weekday, start_time, end_time)
     select p.id, h.weekday % 7, h.start_time, h.end_time from public.profiles p
     join json_populate_recordset(null::record, {lit(leer('public/agenda_horarios.json'))})
          as h(center_id uuid, therapist_id uuid, weekday int, start_time time, end_time time)
       on h.center_id = p.center_id and (h.therapist_id is null or h.therapist_id = p.id)
     where p.center_id in ('{ids}');""",
 f"""insert into public.therapist_schedules (therapist_id, weekday, start_time, end_time)
     select p.id, d % 7, c.opening_time, c.closing_time from public.profiles p join public.centers c on c.id = p.center_id,
       unnest('{{1,2,3,4,5,6}}'::int[]) d
     where c.id in ('{ids}') and p.role in ('admin','therapist')
       and not exists (select 1 from public.therapist_schedules x where x.therapist_id = p.id);""",
 f"update public.gift_cards set tipo = case when amount > 0 and coalesce(trim(description), '') = '' then 'monto' else 'producto' end where center_id in ('{ids}') and saldo is null;",
 f"update public.gift_cards set saldo = case when status = 'activa' then amount else 0 end, pagado = amount where center_id in ('{ids}') and tipo = 'monto' and saldo is null;",
 f"insert into public.abono_planes (id, nombre, descripcion, precio, moneda, periodo, activo, orden, link_pago) select id, nombre, coalesce(descripcion,''), precio, moneda, periodo, activo, orden, coalesce(link_pago,'') from json_to_recordset({lit(leer('public/planes.json'))}) as x(id text, nombre text, descripcion text, precio numeric, moneda text, periodo text, activo boolean, orden int, link_pago text) on conflict (id) do nothing;",
]
for c in centros:
    per = next((p for p in leer('public/perfiles.json') if p['id'] == c.get('perfil_id')), None)
    if per and per.get('rol') != 'admin' and per.get('plan'):
        s.append(f"insert into public.abonos (center_id, plan, periodo, vence) values ('{c['id']}', '{per['plan']}', '{per.get('abono_periodo') or 'mes'}', {('%r' % per['abono_vence']) if per.get('abono_vence') else 'null'}) on conflict do nothing;")
s.append("commit;")
open(OUT, 'w').write("\n".join(s))
print(len(s), "sentencias,", os.path.getsize(OUT)//1024, "KB")
