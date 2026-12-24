CREATE OR REPLACE FUNCTION public.public_branding()
 RETURNS jsonb
 LANGUAGE sql
 STABLE SECURITY DEFINER
 SET search_path TO 'public'
AS $function$
  select jsonb_build_object('id', id, 'name', name, 'description', description, 'logo_url', logo_url,
    'phone', phone, 'email', email, 'address', address, 'whatsapp_contact', whatsapp_contact,
    'instagram', instagram, 'website', website, 'public_catalog_enabled', public_catalog_enabled)
  from centers where id = agenda_centro_publico()
$function$

