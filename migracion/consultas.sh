# qc: consulta a GRUPO CAPYBARA (solo lectura) · qa: consulta a CAPYBARASERVICIOS (destino)
qc(){ curl -s -X POST https://api.supabase.com/v1/projects/qmjrndimibjoxrigvmgt/database/query -H "Authorization: Bearer ${SUPABASE_TOKEN:-proxy-injected}" -H "Content-Type: application/json" -d "$(jq -n --arg q "$1" '{query:$q, read_only:true}')"; echo; }
qa(){ curl -s -X POST https://api.supabase.com/v1/projects/fodgmtjqlspljyvkfgqf/database/query -H "Authorization: Bearer ${SUPABASE_TOKEN:-proxy-injected}" -H "Content-Type: application/json" -d "$(jq -n --arg q "$1" '{query:$q}')"; echo; }
