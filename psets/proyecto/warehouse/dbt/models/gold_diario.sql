select pickup_date, count(*) as viajes,
       sum(fare_cents)::bigint as tarifa_centavos,
       sum(total_cents)::bigint as total_centavos
from {{ ref('silver_viajes') }}
group by pickup_date
