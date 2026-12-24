-- Base vieja GRUPO CAPYBARA (qmjrndimibjoxrigvmgt): aviso en la app vieja «Agenda Wellness».
-- La pantalla de ingreso de la app vieja muestra el nombre que devuelve public_branding(): ahí va el aviso.
-- Las 4 cuentas de las empresas quedan inactivas en ESTA base, así la app vieja siempre vuelve a esa pantalla.
-- Solo toca la parte de la agenda (public_branding y profiles); la tienda y el portal no la usan.
-- Para deshacer: correr public_branding_original.sql y volver is_active = true en esos 4 perfiles.
create or replace function public.public_branding()
returns jsonb language sql stable security definer set search_path to 'public' as $function$
  select jsonb_build_object('id', id,
    'name', '⚠️ Esta app ya no funciona. Instalá la Agenda nueva desde agenda.grupocapybara.online/instalar.html — entrás con el mismo correo y contraseña, y están todos tus datos.',
    'description', 'Instalá la Agenda nueva desde agenda.grupocapybara.online/instalar.html',
    'logo_url', null,
    'phone', phone, 'email', email, 'address', address, 'whatsapp_contact', whatsapp_contact,
    'instagram', instagram, 'website', 'https://agenda.grupocapybara.online/instalar.html', 'public_catalog_enabled', false)
  from centers where id = agenda_centro_publico()
$function$;
update public.profiles set is_active = false
where id in ('6a7b73c0-e109-4c30-9e5d-9ff3c66e8696','395c24f7-b89a-4060-a0f1-f89363e34df7',
             '15bc33e9-fb71-42fc-8275-7eb53561e675','5e91ecbe-fac0-43a3-b2d1-5a43cc0e01cc');
select public_branding()->>'name' aviso, (select count(*) from profiles where not is_active) inactivos;
