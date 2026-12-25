select
    h.shipment_no,
    l.hk_account,
    c.carrier_code,
    s.status,
    s.freight_cost,
    s.shipped_at
from {{ ref("hub_shipment") }} as h
join {{ ref("lnk_shipment_account_carrier") }} as l using (hk_shipment)
join {{ ref("hub_carrier") }} as c using (hk_carrier)
join {{ ref("sat_shipment__tms") }} as s using (hk_shipment)
qualify row_number() over (partition by h.shipment_no order by s.load_dts desc) = 1
