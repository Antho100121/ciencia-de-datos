select trip_id from {{ ref('silver_viajes') }}
where trip_distance <= 0 or trip_distance > 300
   or duration_minutes <= 0 or duration_minutes > 360
   or fare_cents <= 0 or total_cents <= 0
   or pickup_location_id not between 1 and 265
   or dropoff_location_id not between 1 and 265
