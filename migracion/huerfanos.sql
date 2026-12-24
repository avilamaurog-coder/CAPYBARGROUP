do $$ declare r record; n bigint; malos text := ''; begin
  for r in select c.conrelid::regclass tabla, c.confrelid::regclass ref,
      (select string_agg(format('%I', a.attname), ',') from unnest(c.conkey) k join pg_attribute a on a.attrelid=c.conrelid and a.attnum=k) hijos,
      (select string_agg(format('%I', a.attname), ',') from unnest(c.confkey) k join pg_attribute a on a.attrelid=c.confrelid and a.attnum=k) padres
    from pg_constraint c join pg_namespace s on s.oid = (select relnamespace from pg_class where oid=c.conrelid)
    where c.contype='f' and s.nspname in ('public','auth') and array_length(c.conkey,1)=1 loop
    execute format('select count(*) from %s h where h.%s is not null and not exists (select 1 from %s p where p.%s = h.%s)', r.tabla, r.hijos, r.ref, r.padres, r.hijos) into n;
    if n > 0 then malos := malos || format('%s.%s->%s: %s; ', r.tabla, r.hijos, r.ref, n); end if;
  end loop;
  if malos <> '' then raise exception 'HUERFANOS %', malos; end if;
end $$;
