load_user = """
select
    roles.role_name
    
    from users
    join roles on roles.role_id = users.role_id
    
    where login = %s and password = %s
"""

load_products = """
select
    products.*,
    categories.name as cat,
    manufactures.name as man,
    suppliers.name as sup
    
    from products
    join categories on categories.category_id = products.category_id
    join manufactures on manufactures.manufacture_id = products.manufacture_id
    join suppliers on suppliers.supplier_id = products.supplier_id
"""

load_filter_prod = """
select
    products.*,
    categories.name as cat,
    manufactures.name as man,
    suppliers.name as sup
    
    from products
    join categories on categories.category_id = products.category_id
    join manufactures on manufactures.manufacture_id = products.manufacture_id
    join suppliers on suppliers.supplier_id = products.supplier_id
    
    where suppliers.name = %s
"""

load_orders = """
select
    orders.*,
    pickup_points.city as city,
    pickup_points.street as street,
    pickup_points.home as home
    
    from orders
    join pickup_points on pickup_points.pickup_id = orders.pickup_id
"""

load_orders_filter = """
select
    orders.*,
    pickup_points.city as city,
    pickup_points.street as street,
    pickup_points.home as home
    
    from orders
    join pickup_points on pickup_points.pickup_id = orders.pickup_id
    
    where status = %s
"""

add_prod_q = """
insert into products
(articul, name, unit, price, supplier_id, manufacture_id, category_id, discount, stock_quantity, description, photo)
values (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

add_order_q = """
insert into orders(order_date, delivery_date, pickup_id, client_id, code, status) values (%s, %s, %s, %s, %s, %s)
"""

load_prod_data = """
select * from products where product_id = %s
"""

update_prod = """
update products set articul = %s, name = %s, unit = %s, price = %s, supplier_id = %s, manufacture_id = %s, category_id = %s, discount = %s, stock_quantity = %s, description = %s, photo = %s where product_id = %s
"""

update_order = """
update orders set order_date = %s, delivery_date = %s, pickup_id = %s, client_id = %s, code = %s, status = %s where order_id = %s
"""