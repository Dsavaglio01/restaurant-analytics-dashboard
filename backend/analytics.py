import sqlite3

con = sqlite3.connect("data.db")

cur = con.cursor()

def build_filters(location_id=None, start_date=None, end_date=None):
    conditions = []
    params = []

    if location_id is not None:
        conditions.append("location_id = ?")
        params.append(location_id)
    if start_date is not None:
        conditions.append("DATE(created_at) >= ?")
        params.append(start_date)
    if end_date is not None:
        conditions.append("DATE(created_at) <= ?")
        params.append(end_date)

    return (conditions, params)
    
def get_summary(location_id=None, start_date=None, end_date=None):
    query = """
    SELECT 
    COUNT(*) AS total_orders,
    COALESCE(SUM(total_cents - sales_tax), 0) AS net_revenue,
    COALESCE(AVG(total_cents - sales_tax), 0) AS average_order_value
    FROM orders
    """

    conditions, params = build_filters(
        location_id,
        start_date,
        end_date,
    )

    if conditions:
        query += " WHERE "
        query += " AND ".join(conditions)
    
    summary = cur.execute(query, params).fetchone()

    top_locations = get_location_breakdown(location_id, start_date, end_date)
    top_location = None

    if len(top_locations) > 0:
        top_location = get_location_breakdown(location_id, start_date, end_date)[0]['location_name']

    summary_dict = {
        "total_orders": summary[0],
        "net_revenue_cents": summary[1],
        "average_order_value_cents": round(summary[2]), 
        "top_location": top_location,
    }
    return summary_dict

def get_revenue_trends(location_id=None, start_date=None, end_date=None):
    query = """
    SELECT 
    DATE(created_at) AS date,
    SUM(total_cents - sales_tax) AS net_revenue
    FROM orders
    """

    conditions, params = build_filters(
        location_id,
        start_date,
        end_date,
    )

    if conditions:
        query += " WHERE "
        query += " AND ".join(conditions)
    query += """ GROUP BY
        DATE(created_at)
        ORDER BY
        DATE(created_at); """

    revenue_trends_queries = cur.execute(query, params).fetchall()
    revenue_trends = []
    for revenue_trend_query in revenue_trends_queries:
        revenue_trend = {"date": revenue_trend_query[0], "net_revenue_cents": revenue_trend_query[1]}
        revenue_trends.append(revenue_trend)
    return revenue_trends

def get_location_breakdown(location_id=None, start_date=None, end_date=None):
    query = """
    SELECT
    location_id,
    name,
    COUNT(*) AS total_orders,
    SUM(total_cents - sales_tax) AS net_revenue
    FROM orders
    INNER JOIN locations ON locations.id = orders.location_id
    """
    conditions, params = build_filters(
        location_id,
        start_date,
        end_date,
    )

    if conditions:
        query += " WHERE "
        query += " AND ".join(conditions)

    query += """ GROUP BY
        location_id
        ORDER BY 
        SUM(total_cents - sales_tax) DESC; """

    location_breakdown_queries = cur.execute(query, params).fetchall()
    location_breakdowns = []
    for location_breakdown_query in location_breakdown_queries:
        location_breakdown = {
            "location_id": location_breakdown_query[0],
            "location_name": location_breakdown_query[1],
            "total_orders": location_breakdown_query[2],
            "net_revenue_cents": location_breakdown_query[3],
        }
        location_breakdowns.append(location_breakdown)
    return location_breakdowns

def get_locations():
    query = cur.execute("""
    SELECT 
    id,
    name,
    city,
    state
    FROM locations
    ORDER BY name ASC
    """)
    get_locations_query = query.fetchall()
    locations = []
    for locations_query in get_locations_query:
        location = {
            "id": locations_query[0],
            "name": locations_query[1],
            "city": locations_query[2],
            "state": locations_query[3],        
        }
        locations.append(location)
    return locations

print(get_summary(location_id=999))

con.close()