# CAPYBARGROUP

Agenda de GRUPO CAPYBARA en su versión 2.0.0 (la misma de Agenda Operador).

## Cómo está armado (desde el 24/12/2026)

| Pieza | Dónde |
|---|---|
| Base de datos | Supabase **CAPYBARASERVICIOS** (`fodgmtjqlspljyvkfgqf`, ex ADNSERVICIOS). Cada empresa ve solo lo suyo. |
| Código de la agenda (web, APK, instaladores) | repo `avilamaurog-coder/agenda_operador` (ramas `develop` → `main`). |
| Web `agenda.grupocapybara.online` | Netlify (sitio `ubiquitous-sundae-773c57`), publicado desde [`sitio-agenda/`](sitio-agenda). |
| Web de la agenda 2.0.0 | Cloudflare Worker `agenda-operador` (Netlify la sirve con un proxy, ver `sitio-agenda/netlify.toml`). |
| Base vieja | Supabase **GRUPO CAPYBARA** (`qmjrndimibjoxrigvmgt`): sigue intacta para `grupocapybara.online` (tienda, planes, portal). La agenda ya no la usa. |

`sitio-agenda/` solo tiene lo propio de GRUPO CAPYBARA: los tutoriales `como-agendar`, `como-catalogo`,
`como-tarjeta-regalo` y sus videos. Todo lo demás (inicio, catálogo, pedidos, `/c/<código>`, descargas)
lo responde la agenda 2.0.0. Al publicar una versión nueva de la agenda en Cloudflare, esta dirección se
actualiza sola.

### Publicar `sitio-agenda/` en Netlify

```bash
cd sitio-agenda && zip -qr ../sitio.zip . && cd ..
```

```bash
curl -X POST https://api.netlify.com/api/v1/sites/4348dcb7-c721-4409-8d54-fd4e8b120778/deploys -H "Authorization: Bearer $NETLIFY_TOKEN" -H "Content-Type: application/zip" --data-binary @sitio.zip
```

## Empresas migradas

| Empresa | Usuario | Abono |
|---|---|---|
| Estética Lilian | Lilian Mariela Milella | Gestión, permanente |
| Secreto Jesuita | Laura Avila | Gestión, permanente |
| Podología y enfermería de miembros inferiores | Mercedes Hartmnann | Gestión, permanente |
| ADN SOFT SRL | Mauro (adnsoft) | Gestión, permanente |
| GRUPO CAPYBARA (ex ESTETICA PRUEBA) | — (la administra el administrador general) | sin control |

Se copiaron usuarios (con la misma contraseña), clientes, turnos, servicios, profesionales por servicio,
historial de precios, productos, listas de precios, pedidos con sus ítems y movimientos, pagos, tarjetas de
regalo, avisos, facturas, calendario, logos, portadas e imágenes del catálogo. Los horarios por día pasaron a
`therapist_schedules`; los enlaces cortos del catálogo (`/c/<código>`) siguen siendo los mismos.

El contenido original completo de la base vieja (todas las tablas, también tienda y portal) quedó guardado en
el esquema `capybara_origen.respaldo` de CAPYBARASERVICIOS, sin acceso desde la app.

## Abonos

- `abono_planes`: Esencial, Gestión, Integral (precios de GRUPO CAPYBARA).
- `abonos`: uno por empresa (`mes`, `anual` o `permanente`, con vencimiento). Sin fila = sin control.
- Todos los días se revisan: 5 días después del vencimiento la empresa queda suspendida (`centers.activa = false`).
- Renovar: `select admin_general_abono_guardar('<empresa>', 'gestion', 'mes', now() + interval '1 month');`
  (solo el administrador general). La empresa vuelve a quedar activa.

## Migración (`migracion/`)

Scripts usados para la copia, sin datos:

1. `exportar.sh <carpeta>`: exporta todas las tablas y usuarios de la base vieja (solo lectura).
2. `generar.py <carpeta> carga.sql`: arma una sola transacción (cambia el id del dueño, renombra
   ESTETICA PRUEBA, adapta horarios, recalcula saldos de regalos, carga abonos).
3. `huerfanos.sql`: se corre dentro de la misma transacción antes del `commit`; si queda algún registro sin
   su padre, se cancela todo.

`consultas.sh` usa el token de Supabase del entorno (`Authorization: Bearer`), nunca guardado en el repo.

## Pendiente

- Quien tenga instalada la APK vieja de «Agenda Wellness» debe instalar la nueva desde
  `https://agenda.grupocapybara.online/instalar.html`. Al abrir la vieja, la pantalla de ingreso muestra ese aviso
  (`migracion/app_vieja_aviso.sql`; para deshacer, `migracion/public_branding_original.sql`).

## Bot de Telegram

`ADN_SOFT_BOT` (ADN SOFT SRL) pasó a CAPYBARASERVICIOS el 24/12/2026: funciones `telegram-webhook`,
`telegram-recordatorio` y `telegram-conectar` (código en agenda_operador), tabla `agenda_bots`.
