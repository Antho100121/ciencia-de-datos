{{ config(materialized='view') }}

with source_data as (

    select
        raw_record,
        source_file,
        source_period,
        source_row_number,
        loaded_at

    from {{ source('bronze', 'yellow_taxi_raw') }}

),

typed as (

    select

        -- Identificación del proveedor
        raw_record:"VendorID"::number
            as vendor_id,

        -- Fechas del viaje
        raw_record:"tpep_pickup_datetime"::timestamp_ntz
            as pickup_datetime,

        raw_record:"tpep_dropoff_datetime"::timestamp_ntz
            as dropoff_datetime,

        -- Características del viaje
        raw_record:"passenger_count"::number
            as passenger_count,

        raw_record:"trip_distance"::float
            as trip_distance,

        raw_record:"RatecodeID"::number
            as rate_code_id,

        raw_record:"store_and_fwd_flag"::varchar
            as store_and_fwd_flag,

        -- Ubicaciones
        raw_record:"PULocationID"::number
            as pickup_location_id,

        raw_record:"DOLocationID"::number
            as dropoff_location_id,

        -- Pago
        raw_record:"payment_type"::number
            as payment_type,

        raw_record:"fare_amount"::number(12, 2)
            as fare_amount,

        raw_record:"extra"::number(12, 2)
            as extra,

        raw_record:"mta_tax"::number(12, 2)
            as mta_tax,

        raw_record:"tip_amount"::number(12, 2)
            as tip_amount,

        raw_record:"tolls_amount"::number(12, 2)
            as tolls_amount,

        raw_record:"improvement_surcharge"::number(12, 2)
            as improvement_surcharge,

        raw_record:"total_amount"::number(12, 2)
            as total_amount,

        raw_record:"congestion_surcharge"::number(12, 2)
            as congestion_surcharge,

        raw_record:"Airport_fee"::number(12, 2)
            as airport_fee,

        raw_record:"cbd_congestion_fee"::number(12, 2)
            as cbd_congestion_fee,

        -- Metadata Bronze
        source_file,
        source_period,
        source_row_number,
        loaded_at

    from source_data

)

select *
from typed