select 'conteos' as fallo
where (select count(*) from {{ ref('silver_viajes') }})
   != (select coalesce(sum(viajes), 0) from {{ ref('gold_diario') }})
union all
select 'montos' as fallo
where (select coalesce(sum(total_cents), 0) from {{ ref('silver_viajes') }})
   != (select coalesce(sum(total_centavos), 0) from {{ ref('gold_diario') }})
