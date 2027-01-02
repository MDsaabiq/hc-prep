select setseed(0.42);

drop table if exists orders;
drop table if exists customers;

create table customers (
  id int primary key,
  name text not null,
  city text not null
);

insert into customers
select g, 'Customer ' || g,
  (array['Hyderabad', 'Chennai', 'Pune', 'Delhi', 'Mumbai'])[1 + g % 5]
from generate_series(1, 1000) g;

create table orders (
  id bigint primary key,
  customer_id int not null references customers,
  created_at timestamptz not null,
  status text not null,
  amount numeric(10,2) not null
);

insert into orders
select g,
  case when random() < 0.3 then 1 else 2 + floor(random() * 989)::int end,
  timestamptz '2026-12-01 00:00+05:30' - random() * interval '365 days',
  case when random() < 0.02 then 'open'
       when random() < 0.10 then 'cancelled' else 'paid' end,
  round((10 + random() * 990)::numeric, 2)
from generate_series(1, 200000) g;

create extension if not exists pg_stat_statements;
vacuum analyze;
