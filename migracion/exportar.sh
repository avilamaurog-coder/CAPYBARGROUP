source "$(dirname "$0")/consultas.sh"
B=$1; rm -rf $B; mkdir -p $B/public $B/auth
for t in $(qc "select string_agg(tablename,' ' order by tablename) s from pg_tables where schemaname='public'" | jq -r '.[0].s'); do
  qc "select coalesce(json_agg(x),'[]'::json) j from public.\"$t\" x" | jq '.[0].j' > $B/public/$t.json
  [ "$(jq -r 'type' $B/public/$t.json)" = array ] || { echo "FALLO $t"; exit 1; }
done
for t in users identities; do qc "select coalesce(json_agg(x),'[]'::json) j from auth.$t x" | jq '.[0].j' > $B/auth/$t.json; done
