import json
import os
import pymysql

conn = None


def get_connection():
    global conn
    if conn is None or not conn.open:
        conn = pymysql.connect(
            host=os.environ["DB_HOST"],
            port=int(os.environ.get("DB_PORT", 3306)),
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            database=os.environ["DB_NAME"],
            cursorclass=pymysql.cursors.DictCursor,
            connect_timeout=5,
        )
    return conn


def respond(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body, default=str),
    }


def lambda_handler(event, context):
    route_key = event.get("routeKey", "")
    path_params = event.get("pathParameters") or {}

    try:
        db = get_connection()
        with db.cursor() as cursor:
            if route_key == "GET /canvases":
                cursor.execute(
                    """
                    SELECT c.canvas_id, c.sku, c.title, d.name AS designer,
                           m.size_number AS mesh_size, c.price,
                           COALESCE(i.quantity_in_stock, 0) AS in_stock
                    FROM canvases c
                    JOIN designers d ON c.designer_id = d.designer_id
                    JOIN mesh_sizes m ON c.mesh_size_id = m.mesh_size_id
                    LEFT JOIN inventory i ON i.canvas_id = c.canvas_id AND i.item_type = 'CANVAS'
                    ORDER BY c.canvas_id
                    """
                )
                return respond(200, {"canvases": cursor.fetchall()})

            if route_key == "GET /canvases/{canvas_id}/threads":
                canvas_id = int(path_params["canvas_id"])
                cursor.execute(
                    """
                    SELECT t.thread_id, t.sku, tb.brand_name, ft.type_name AS fiber_type,
                           t.color_code, t.color_name, t.dye_lot,
                           crt.quantity_recommended,
                           COALESCE(i.quantity_in_stock, 0) AS thread_stock
                    FROM canvas_recommended_threads crt
                    JOIN threads t ON crt.thread_id = t.thread_id
                    JOIN thread_brands tb ON t.brand_id = tb.brand_id
                    JOIN fiber_types ft ON t.fiber_type_id = ft.fiber_type_id
                    LEFT JOIN inventory i ON i.thread_id = t.thread_id AND i.item_type = 'THREAD'
                    WHERE crt.canvas_id = %s
                    """,
                    (canvas_id,),
                )
                return respond(200, {"canvas_id": canvas_id, "threads": cursor.fetchall()})

            if route_key == "PATCH /inventory/{inventory_id}":
                inventory_id = int(path_params["inventory_id"])
                payload = json.loads(event.get("body") or "{}")
                new_qty = int(payload["quantity_in_stock"])
                cursor.execute(
                    """
                    UPDATE inventory
                    SET quantity_in_stock = %s, last_restocked_at = NOW()
                    WHERE inventory_id = %s
                    """,
                    (new_qty, inventory_id),
                )
                db.commit()
                return respond(200, {"updated": cursor.rowcount, "inventory_id": inventory_id, "quantity_in_stock": new_qty})

        return respond(404, {"error": f"Route not found: {route_key}"})
    except Exception as exc:
        return respond(500, {"error": str(exc)})
